from typing import Any

from fastapi.testclient import TestClient

from tests.integration.identity.helpers import sign_up

API = "/api/v1/entries"


def signed_in(client: TestClient, email: str = "ana@example.com") -> None:
    response = sign_up(client, email=email, language="en-US")
    assert response.status_code == 201
    client.headers["X-CSRF-Token"] = response.json()["csrfToken"]


def category_id(client: TestClient, name: str) -> str:
    items: list[dict[str, Any]] = client.get("/api/v1/categories").json()["items"]
    found: str = next(c["id"] for c in items if c["name"] == name)
    return found


def money(amount: str, currency: str = "BRL") -> dict[str, str]:
    return {"amount": amount, "currency": currency}


def create(
    client: TestClient,
    kind: str,
    category: str,
    amount: str = "10",
    date: str = "2026-12-11",
    **extra: Any,
) -> Any:
    body = {
        "kind": kind,
        "amount": money(amount, extra.pop("currency", "BRL")),
        "date": date,
        "categoryId": category_id(client, category),
        **extra,
    }
    return client.post(API, json=body)
