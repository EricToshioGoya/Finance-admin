from typing import Any

import pytest
from fastapi.testclient import TestClient

from tests.integration.identity.helpers import login, sign_up

URL = "/api/v1/auth/me/preferences"


def _patch(client: TestClient, body: Any, csrf: str | None) -> Any:
    headers = {"X-CSRF-Token": csrf} if csrf is not None else {}
    return client.patch(URL, json=body, headers=headers)


def _relogin(client: TestClient) -> dict[str, Any]:
    client.cookies.clear()
    response = login(client)
    assert response.status_code == 200
    body: dict[str, Any] = response.json()
    return body


def test_rf_17_3_language_is_saved_and_restored(client: TestClient) -> None:
    csrf = sign_up(client, language="pt-BR").json()["csrfToken"]
    response = _patch(client, {"language": "en-US"}, csrf)
    assert response.status_code == 200
    assert response.json()["user"]["language"] == "en-US"
    assert client.get("/api/v1/auth/me").json()["user"]["language"] == "en-US"
    assert _relogin(client)["user"]["language"] == "en-US"  # another device


def test_rf_19_2_theme_is_saved_and_restored(client: TestClient) -> None:
    body = sign_up(client).json()
    assert body["user"]["theme"] is None  # RF-19.3: follows the system until toggled
    response = _patch(client, {"theme": "dark"}, body["csrfToken"])
    assert response.status_code == 200
    assert response.json()["user"]["theme"] == "dark"
    assert response.json()["user"]["language"] == "pt-BR"  # untouched
    assert _relogin(client)["user"]["theme"] == "dark"


def test_rf_17_3_preferences_require_csrf(client: TestClient) -> None:
    sign_up(client)
    response = _patch(client, {"theme": "dark"}, csrf="wrong")
    assert response.status_code == 403
    assert response.json()["code"] == "identity.csrf_invalid"
    assert client.get("/api/v1/auth/me").json()["user"]["theme"] is None


def test_rf_17_3_preferences_require_session(client: TestClient) -> None:
    response = _patch(client, {"theme": "dark"}, csrf=None)
    assert response.status_code == 401


@pytest.mark.parametrize(
    "body",
    [
        {},
        {"theme": None},
        {"language": None},
        {"theme": "blue"},
        {"language": "fr-FR"},
        {"theme": "dark", "userId": "x"},
    ],
)
def test_rf_19_2_invalid_preferences_rejected(client: TestClient, body: Any) -> None:
    csrf = sign_up(client).json()["csrfToken"]
    response = _patch(client, body, csrf)
    assert response.status_code == 422
    assert response.json()["code"] == "request.invalid"
    assert client.get("/api/v1/auth/me").json()["user"]["theme"] is None
