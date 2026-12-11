from fastapi.testclient import TestClient

from tests.integration.identity.helpers import sign_up


def test_rf_01_5_logout_ends_session(client: TestClient) -> None:
    csrf = sign_up(client).json()["csrfToken"]
    token = client.cookies["session"]
    response = client.post("/api/v1/auth/logout", headers={"X-CSRF-Token": csrf})
    assert response.status_code == 204
    assert client.get("/api/v1/auth/me").status_code == 401
    replay = TestClient(client.app, base_url="https://testserver", cookies={"session": token})
    assert replay.get("/api/v1/auth/me").status_code == 401  # ended on the server too


def test_rnf_03_state_change_without_csrf_token_rejected(client: TestClient) -> None:
    sign_up(client)
    missing = client.post("/api/v1/auth/logout")
    forged = client.post("/api/v1/auth/logout", headers={"X-CSRF-Token": "forged"})
    for response in (missing, forged):
        assert response.status_code == 403
        assert response.json()["code"] == "identity.csrf_invalid"
    assert client.get("/api/v1/auth/me").status_code == 200  # still signed in


def test_rf_01_5_logout_without_session_is_unauthenticated(client: TestClient) -> None:
    assert client.post("/api/v1/auth/logout").status_code == 401
