"""Integration tests of /api/v1/categories against PostgreSQL (spec S2, acceptance tests)."""

from dataclasses import dataclass, field
from typing import Any
from uuid import UUID

from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.categories.application.service import CategoriesConfig
from tests.integration.conftest import new_client
from tests.integration.identity.helpers import sign_up

API = "/api/v1/categories"


@dataclass
class FakeUsage:
    """Stands in for the record modules of S3 onwards (CategoryUsage port)."""

    linked: dict[UUID, int] = field(default_factory=dict)
    moves: list[tuple[UUID, UUID]] = field(default_factory=list)

    def count_linked(self, workspace_id: UUID, category_id: UUID) -> int:
        return self.linked.get(category_id, 0)

    def reassign(self, workspace_id: UUID, source_id: UUID, target_id: UUID) -> int:
        self.moves.append((source_id, target_id))
        return self.linked.pop(source_id, 0)


def signed_in(client: TestClient, email: str = "ana@example.com", language: str = "en-US") -> str:
    response = sign_up(client, email=email, language=language)
    assert response.status_code == 201
    token: str = response.json()["csrfToken"]
    client.headers["X-CSRF-Token"] = token
    return token


def items(client: TestClient, kind: str | None = None) -> list[dict[str, Any]]:
    data: list[dict[str, Any]] = client.get(API).json()["items"]
    return [c for c in data if kind is None or c["kind"] == kind]


def by_name(client: TestClient, name: str) -> dict[str, Any]:
    return next(c for c in items(client) if c["name"] == name)


def create(client: TestClient, name: str, kind: str = "expense_category", **extra: str) -> Any:
    return client.post(API, json={"name": name, "kind": kind, **extra})


def test_rf_02_1_create_category_persists_it(client: TestClient) -> None:
    signed_in(client)
    response = create(client, "  Pets  ")
    assert response.status_code == 201
    body = response.json()
    assert body["name"] == "Pets"
    assert body["kind"] == "expense_category"
    assert (body["icon"], body["color"]) == ("tag", "slate")
    assert body["archived"] is False
    assert by_name(client, "Pets")["id"] == body["id"]


def test_rb_24_new_category_goes_to_end_of_kind(client: TestClient) -> None:
    signed_in(client)
    create(client, "Pets")
    expenses = items(client, "expense_category")
    assert expenses[-1]["name"] == "Pets"
    assert expenses[-1]["position"] == max(c["position"] for c in expenses)


def test_rf_02_2_rename_keeps_identifier(client: TestClient) -> None:
    signed_in(client)
    food = by_name(client, "Food")
    response = client.patch(f"{API}/{food['id']}", json={"name": "Groceries"})
    assert response.status_code == 200
    assert response.json()["id"] == food["id"]
    assert by_name(client, "Groceries")["id"] == food["id"]


def test_rf_02_3_archive_category(client: TestClient) -> None:
    signed_in(client)
    food = by_name(client, "Food")
    response = client.patch(f"{API}/{food['id']}", json={"archived": True})
    assert response.json()["archived"] is True
    listed = by_name(client, "Food")
    assert listed["archived"] is True
    assert listed["position"] == food["position"]  # archived ones keep their position


def test_rf_02_4_unarchive_category(client: TestClient) -> None:
    signed_in(client)
    food = by_name(client, "Food")
    client.patch(f"{API}/{food['id']}", json={"archived": True})
    response = client.patch(f"{API}/{food['id']}", json={"archived": False})
    assert response.json()["archived"] is False


def test_rf_02_5_list_grouped_by_kind_in_user_order(client: TestClient) -> None:
    signed_in(client)
    data = items(client)
    kinds = [c["kind"] for c in data]
    order = ["income_source", "expense_category", "investment_type", "liability_type"]
    assert kinds == sorted(kinds, key=order.index)  # display order, not alphabetical
    for kind in order:
        positions = [c["position"] for c in data if c["kind"] == kind]
        assert positions == sorted(positions)
    assert next(c["name"] for c in data if c["kind"] == "income_source") == "Salary"


def test_rf_02_6_reorder_kind_keeps_order(client: TestClient) -> None:
    signed_in(client)
    income = items(client, "income_source")
    ids = [c["id"] for c in reversed(income)]
    response = client.put(f"{API}/order", json={"kind": "income_source", "ids": ids})
    assert response.status_code == 200
    assert [c["id"] for c in response.json()["items"]] == ids
    assert [c["id"] for c in items(client, "income_source")] == ids


def test_rf_02_6_reorder_requires_every_category_of_the_kind(client: TestClient) -> None:
    signed_in(client)
    ids = [c["id"] for c in items(client, "income_source")][1:]
    response = client.put(f"{API}/order", json={"kind": "income_source", "ids": ids})
    assert response.status_code == 422
    assert response.json()["code"] == "categories.order_mismatch"
    assert response.json()["errors"] == {"ids": "categories.order_mismatch"}


def test_rf_02_7_icon_and_color_from_palette(client: TestClient) -> None:
    signed_in(client)
    created = create(client, "Pets", icon="gift", color="pink").json()
    assert (created["icon"], created["color"]) == ("gift", "pink")
    changed = client.patch(f"{API}/{created['id']}", json={"icon": "car", "color": "brown"})
    assert (changed.json()["icon"], changed.json()["color"]) == ("car", "brown")
    invalid = create(client, "Other pets", icon="unicorn")
    assert invalid.status_code == 422
    assert invalid.json()["code"] == "request.invalid"
    assert "icon" in invalid.json()["errors"]


def test_rf_03_1_default_categories_have_their_appearance(client: TestClient) -> None:
    signed_in(client, language="pt-BR")
    salary = by_name(client, "Salário")
    assert (salary["icon"], salary["color"]) == ("wallet", "green")
    assert len(items(client)) == 24


def test_rf_03_2_default_category_renamed_archived_deleted(client: TestClient) -> None:
    signed_in(client)
    leisure = by_name(client, "Leisure")
    assert client.patch(f"{API}/{leisure['id']}", json={"name": "Fun"}).status_code == 200
    assert client.patch(f"{API}/{leisure['id']}", json={"archived": True}).status_code == 200
    assert client.delete(f"{API}/{leisure['id']}").status_code == 204
    assert all(c["id"] != leisure["id"] for c in items(client))


def test_rf_04_1_delete_category_without_records(client: TestClient) -> None:
    signed_in(client)
    pets = create(client, "Pets").json()
    assert client.delete(f"{API}/{pets['id']}").status_code == 204
    assert client.delete(f"{API}/{pets['id']}").status_code == 404


def test_rf_04_2_delete_with_linked_records_refused(client: TestClient, app: FastAPI) -> None:
    signed_in(client)
    food = by_name(client, "Food")
    usage = FakeUsage(linked={UUID(food["id"]): 2})
    app.state.categories_config = CategoriesConfig(
        clock=app.state.categories_config.clock, usage_factories=[lambda _db: usage]
    )
    response = client.delete(f"{API}/{food['id']}")
    assert response.status_code == 409
    assert response.json()["code"] == "categories.in_use"
    assert by_name(client, "Food")["id"] == food["id"]


def test_rf_04_3_move_records_reassigns_all(client: TestClient, app: FastAPI) -> None:
    signed_in(client)
    food, housing = by_name(client, "Food"), by_name(client, "Housing")
    usage = FakeUsage(linked={UUID(food["id"]): 3})
    app.state.categories_config = CategoriesConfig(
        clock=app.state.categories_config.clock, usage_factories=[lambda _db: usage]
    )
    response = client.post(f"{API}/{food['id']}/move-records", json={"targetId": housing["id"]})
    assert response.status_code == 200
    assert response.json() == {"moved": 3}
    assert usage.moves == [(UUID(food["id"]), UUID(housing["id"]))]
    assert client.delete(f"{API}/{food['id']}").status_code == 204  # no records left


def test_rb_06_move_only_within_same_kind_to_active_other_category(client: TestClient) -> None:
    signed_in(client)
    food, salary, housing = (
        by_name(client, "Food"),
        by_name(client, "Salary"),
        by_name(client, "Housing"),
    )
    move = f"{API}/{food['id']}/move-records"
    assert (
        client.post(move, json={"targetId": salary["id"]}).json()["code"]
        == "categories.kind_mismatch"
    )
    assert (
        client.post(move, json={"targetId": food["id"]}).json()["code"]
        == "categories.same_category"
    )
    client.patch(f"{API}/{housing['id']}", json={"archived": True})
    archived = client.post(move, json={"targetId": housing["id"]})
    assert archived.status_code == 422
    assert archived.json()["errors"] == {"targetId": "categories.archived"}


def test_rb_04_duplicate_name_in_kind_rejected(client: TestClient) -> None:
    signed_in(client)
    response = create(client, "  food ")
    assert response.status_code == 409
    assert response.json()["errors"] == {"name": "categories.name_taken"}
    assert create(client, "Food", kind="income_source").status_code == 201  # other kind is fine
    housing = by_name(client, "Housing")
    renamed = client.patch(f"{API}/{housing['id']}", json={"name": "FOOD"})
    assert renamed.json()["code"] == "categories.name_taken"


def test_rb_04_name_has_1_to_40_characters(client: TestClient) -> None:
    signed_in(client)
    for name in ["   ", "x" * 41]:
        response = create(client, name)
        assert response.status_code == 422
        assert response.json()["errors"] == {"name": "categories.name_invalid"}


def test_rb_03_other_workspace_category_not_found(client: TestClient, app: FastAPI) -> None:
    signed_in(client)
    food = by_name(client, "Food")
    other = new_client(app)
    signed_in(other, email="bia@example.com")
    for response in [
        other.patch(f"{API}/{food['id']}", json={"name": "Mine"}),
        other.delete(f"{API}/{food['id']}"),
        other.post(f"{API}/{food['id']}/move-records", json={"targetId": food["id"]}),
    ]:
        assert response.status_code == 404
        assert response.json()["code"] == "categories.not_found"
    assert all(c["id"] != food["id"] for c in items(other))
    assert by_name(client, "Food")["name"] == "Food"


def test_rnf_03_categories_require_session_and_csrf(client: TestClient, app: FastAPI) -> None:
    assert new_client(app).get(API).status_code == 401
    signed_in(client)
    del client.headers["X-CSRF-Token"]
    assert create(client, "Pets").status_code == 403


def test_patch_refuses_null_and_accepts_empty_body(client: TestClient) -> None:
    signed_in(client)
    food = by_name(client, "Food")
    nulled = client.patch(f"{API}/{food['id']}", json={"name": None})
    assert nulled.status_code == 422
    assert nulled.json()["code"] == "request.invalid"
    unchanged = client.patch(f"{API}/{food['id']}", json={})
    assert unchanged.status_code == 200
    assert unchanged.json() == food
