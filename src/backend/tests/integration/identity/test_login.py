from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.shared.domain.clock import FixedClock
from tests.integration.conftest import new_client
from tests.integration.identity.helpers import login, sign_up


def test_rf_01_3_correct_credentials_start_session(client: TestClient, app: FastAPI) -> None:
    sign_up(client)
    other = new_client(app)
    response = login(other, email="ANA@example.com")
    assert response.status_code == 200
    assert response.json()["user"]["email"] == "ana@example.com"
    assert other.get("/api/v1/auth/me").status_code == 200


def test_rf_01_4_invalid_credentials_same_error_for_unknown_email(
    client: TestClient, app: FastAPI
) -> None:
    sign_up(client)
    wrong_password = login(new_client(app), password="wrong passphrase")
    unknown_email = login(new_client(app), email="nobody@example.com")
    malformed = login(new_client(app), email="nobody")
    for response in (wrong_password, unknown_email, malformed):
        assert response.status_code == 401
        assert response.json() == wrong_password.json()
    assert wrong_password.json()["code"] == "identity.invalid_credentials"


def test_rnf_03_login_rotates_session_identifier(client: TestClient) -> None:
    first = sign_up(client).cookies["session"]
    second = login(client).cookies["session"]
    assert first != second
    stale = TestClient(client.app, base_url="https://testserver", cookies={"session": first})
    assert stale.get("/api/v1/auth/me").status_code == 401  # old identifier discarded


def test_rnf_03_five_failed_logins_block_email_for_15_minutes(
    client: TestClient, app: FastAPI, clock: FixedClock
) -> None:
    sign_up(client)
    for _ in range(5):
        assert login(new_client(app), password="wrong passphrase").status_code == 401
    blocked = login(new_client(app))  # even the right password
    assert blocked.status_code == 429
    assert blocked.json()["code"] == "identity.login_blocked"
    clock.advance(minutes=15)
    assert login(new_client(app)).status_code == 200


def test_rnf_03_session_idle_timeout(client: TestClient, clock: FixedClock) -> None:
    sign_up(client)
    clock.advance(minutes=59)
    assert client.get("/api/v1/auth/me").status_code == 200  # activity renews idle window
    clock.advance(minutes=59)
    assert client.get("/api/v1/auth/me").status_code == 200
    clock.advance(minutes=60)
    response = client.get("/api/v1/auth/me")
    assert response.status_code == 401
    assert response.json()["code"] == "identity.not_authenticated"


def test_rnf_03_session_absolute_lifetime(client: TestClient, clock: FixedClock) -> None:
    sign_up(client)
    for _ in range(14):  # active every 50 minutes for 11h40
        clock.advance(minutes=50)
        assert client.get("/api/v1/auth/me").status_code == 200
    clock.advance(minutes=20)  # 12 hours after login
    assert client.get("/api/v1/auth/me").status_code == 401
