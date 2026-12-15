"""Categories with real entries linked (RF-04.2, RF-04.3; spec S3)."""

from fastapi.testclient import TestClient

from tests.integration.entries.helpers import API, category_id, create, signed_in

CATEGORIES = "/api/v1/categories"


def test_rf_04_2_delete_category_with_entries_refused(client: TestClient) -> None:
    signed_in(client)
    create(client, "expense", "Food")
    food = category_id(client, "Food")
    response = client.delete(f"{CATEGORIES}/{food}")
    assert response.status_code == 409
    assert response.json()["code"] == "categories.in_use"
    assert client.delete(f"{CATEGORIES}/{category_id(client, 'Health')}").status_code == 204


def test_rf_04_3_move_entries_reassigns_all(client: TestClient) -> None:
    signed_in(client)
    for _ in range(3):
        create(client, "expense", "Food")
    food, health = category_id(client, "Food"), category_id(client, "Health")
    response = client.post(f"{CATEGORIES}/{food}/move-records", json={"targetId": health})
    assert response.json() == {"moved": 3}
    items = client.get(API).json()["items"]
    assert {e["categoryId"] for e in items} == {health}
    assert client.delete(f"{CATEGORIES}/{food}").status_code == 204
