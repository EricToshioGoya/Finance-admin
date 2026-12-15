"""Integration tests of /api/v1/entries against PostgreSQL (spec S3, acceptance tests)."""

from typing import Any

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.entries.application.service import EntriesConfig
from app.shared.domain.clock import FixedClock
from tests.integration.conftest import new_client
from tests.integration.entries.helpers import API, category_id, create, money, signed_in


@pytest.fixture(autouse=True)
def fixed_today(app: FastAPI, clock: FixedClock) -> None:
    """Today is 2026-12-11 for RB-17 and the default period (RF-16.1)."""
    app.state.entries_config = EntriesConfig(clock=clock)


def listed(client: TestClient, **params: str) -> dict[str, Any]:
    response = client.get(API, params=params)
    assert response.status_code == 200, response.text
    body: dict[str, Any] = response.json()
    return body


def test_rf_05_1_create_income_entry_persists_it(client: TestClient) -> None:
    signed_in(client)
    response = create(client, "income", "Salary", "5000.5", description="  December  ")
    assert response.status_code == 201
    body = response.json()
    assert body["amount"] == {"amount": "5000.50", "currency": "BRL"}
    assert (body["kind"], body["date"], body["description"]) == ("income", "2026-12-11", "December")
    assert body["scheduled"] is False
    assert client.get(f"{API}/{body['id']}").json() == body
    assert [e["id"] for e in listed(client)["items"]] == [body["id"]]


def test_rf_06_1_create_expense_entry_persists_it(client: TestClient) -> None:
    signed_in(client)
    body = create(client, "expense", "Food", "12.3", currency="USD").json()
    assert body["amount"] == {"amount": "12.30", "currency": "USD"}
    assert listed(client, kind="expense")["items"] == [body]


def test_rf_05_2_edit_income_entry_persists_change(client: TestClient) -> None:
    signed_in(client)
    entry = create(client, "income", "Salary", description="Old").json()
    response = client.patch(
        f"{API}/{entry['id']}",
        json={
            "amount": money("7000", "EUR"),
            "date": "2026-12-05",
            "categoryId": category_id(client, "Dividends"),
        },
    )
    assert response.status_code == 200
    stored = client.get(f"{API}/{entry['id']}").json()
    assert stored["amount"] == {"amount": "7000.00", "currency": "EUR"}
    assert (stored["date"], stored["categoryId"], stored["description"]) == (
        "2026-12-05",
        category_id(client, "Dividends"),
        "Old",
    )


def test_rf_06_2_edit_expense_entry_persists_change(client: TestClient) -> None:
    signed_in(client)
    entry = create(client, "expense", "Food", description="Lunch").json()
    assert client.patch(f"{API}/{entry['id']}", json={"description": None}).status_code == 200
    assert client.get(f"{API}/{entry['id']}").json()["description"] is None
    response = client.patch(f"{API}/{entry['id']}", json={"kind": "income"})
    assert response.status_code == 422  # the kind cannot change
    assert client.get(f"{API}/{entry['id']}").json()["kind"] == "expense"


def test_rf_05_3_delete_income_entry_removes_it(client: TestClient) -> None:
    signed_in(client)
    entry = create(client, "income", "Salary").json()
    assert client.delete(f"{API}/{entry['id']}").status_code == 204
    assert client.get(f"{API}/{entry['id']}").status_code == 404
    assert listed(client)["items"] == []


def test_rf_06_3_delete_expense_entry_removes_it(client: TestClient) -> None:
    signed_in(client)
    keep = create(client, "expense", "Food").json()
    gone = create(client, "expense", "Food").json()
    assert client.delete(f"{API}/{gone['id']}").status_code == 204
    assert [e["id"] for e in listed(client)["items"]] == [keep["id"]]


def test_rf_05_4_invalid_income_field_indicated(client: TestClient) -> None:
    signed_in(client)
    zero = create(client, "income", "Salary", "0")
    assert zero.status_code == 422
    assert zero.json()["errors"] == {"amount": "entries.amount_invalid"}
    three = create(client, "income", "Salary", "1.005")
    assert three.json()["errors"] == {"amount": "entries.amount_invalid"}
    wrong_kind = create(client, "income", "Food")
    assert wrong_kind.json()["errors"] == {"categoryId": "categories.kind_mismatch"}
    salary = category_id(client, "Salary")
    client.patch(f"/api/v1/categories/{salary}", json={"archived": True})
    archived = create(client, "income", "Salary")
    assert archived.status_code == 422
    assert archived.json()["errors"] == {"categoryId": "categories.archived"}
    assert listed(client)["items"] == []


def test_rf_06_4_invalid_expense_field_indicated(client: TestClient) -> None:
    signed_in(client)
    gbp = create(client, "expense", "Food", currency="GBP")
    assert gbp.status_code == 422
    assert gbp.json()["code"] == "request.invalid"
    assert "amount.currency" in gbp.json()["errors"]
    number = client.post(
        API,
        json={
            "kind": "expense",
            "amount": {"amount": 10.5, "currency": "BRL"},
            "date": "2026-12-11",
            "categoryId": category_id(client, "Food"),
        },
    )
    assert number.status_code == 422  # ADR-0004: never a JSON number
    long = create(client, "expense", "Food", description="x" * 201)
    assert long.json()["errors"] == {"description": "entries.description_invalid"}


def test_rf_05_5_list_income_of_period_newest_first(client: TestClient) -> None:
    signed_in(client)
    for day in ("2026-12-03", "2026-12-20", "2026-12-09", "2026-11-30", "2027-01-02"):
        create(client, "income", "Salary", date=day)
    create(client, "expense", "Food", date="2026-12-10")
    december = listed(client, kind="income")
    assert [e["date"] for e in december["items"]] == ["2026-12-20", "2026-12-09", "2026-12-03"]
    assert december["period"] == {"from": "2026-12", "to": "2026-12"}  # current month
    range_ = listed(client, kind="income", **{"from": "2026-11", "to": "2027-01"})
    assert range_["items"][0]["date"] == "2027-01-02"
    assert len(range_["items"]) == 5


def test_rf_06_5_list_expenses_of_period_newest_first(client: TestClient) -> None:
    signed_in(client)
    for day in ("2026-12-01", "2026-12-01", "2026-12-15", "2026-12-07"):
        create(client, "expense", "Food", "1.10", date=day)
    create(client, "expense", "Health", "5", currency="EUR")
    first = listed(client, kind="expense", limit="2")
    rest = listed(client, kind="expense", limit="2", cursor=first["nextCursor"])
    last = listed(client, kind="expense", limit="2", cursor=rest["nextCursor"])
    dates = [e["date"] for e in first["items"] + rest["items"] + last["items"]]
    assert dates == sorted(dates, reverse=True) and len(dates) == 5
    assert last["nextCursor"] is None
    totals = {t["amount"]["currency"]: t["amount"]["amount"] for t in first["totals"]}
    assert totals == {"BRL": "4.40", "EUR": "5.00"}  # whole period, per currency
    food = listed(client, categoryId=category_id(client, "Food"))
    assert len(food["items"]) == 4


def test_rf_05_6_future_income_shown_as_scheduled(client: TestClient) -> None:
    signed_in(client)
    future = create(client, "income", "Salary", date="2026-12-12").json()
    today = create(client, "income", "Salary", date="2026-12-11").json()
    assert (future["scheduled"], today["scheduled"]) == (True, False)


def test_list_rejects_bad_period_and_cursor(client: TestClient) -> None:
    signed_in(client)
    assert client.get(API, params={"from": "2026-13"}).status_code == 422
    reversed_ = client.get(API, params={"from": "2026-12", "to": "2026-01"})
    assert reversed_.json()["code"] == "entries.period_invalid"
    assert client.get(API, params={"from": "2024-01", "to": "2026-12"}).status_code == 422
    assert client.get(API, params={"cursor": "garbage"}).json()["code"] == "entries.cursor_invalid"


def test_rb_03_other_workspace_entry_not_found(app: FastAPI, client: TestClient) -> None:
    signed_in(client)
    entry = create(client, "expense", "Food").json()
    other = new_client(app)
    signed_in(other, email="bob@example.com")
    for response in (
        other.get(f"{API}/{entry['id']}"),
        other.patch(f"{API}/{entry['id']}", json={"amount": money("1")}),
        other.delete(f"{API}/{entry['id']}"),
    ):
        assert response.status_code == 404
        assert response.json()["code"] == "entries.not_found"
    assert listed(other)["items"] == []
    foreign = other.post(
        API,
        json={
            "kind": "expense",
            "amount": money("1"),
            "date": "2026-12-11",
            "categoryId": category_id(client, "Food"),
        },
    )
    assert foreign.json()["errors"] == {"categoryId": "categories.not_found"}
    assert client.get(f"{API}/{entry['id']}").json()["amount"]["amount"] == "10.00"


def test_entries_require_session_and_csrf(app: FastAPI, client: TestClient) -> None:
    assert new_client(app).get(API).status_code == 401
    signed_in(client)
    del client.headers["X-CSRF-Token"]
    response = create(client, "expense", "Food")
    assert response.status_code == 403
