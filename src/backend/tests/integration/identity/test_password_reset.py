from urllib.parse import parse_qs, urlparse

from fastapi import FastAPI
from fastapi.testclient import TestClient
from httpx import Response

from app.shared.domain.clock import FixedClock
from tests.integration.conftest import RecordingMailer, new_client
from tests.integration.identity.helpers import login, sign_up

NEW_PASSWORD = "another long passphrase"


def _request(client: TestClient, email: str = "ana@example.com") -> dict[str, str]:
    response = client.post("/api/v1/auth/password-reset", json={"email": email})
    assert response.status_code == 202
    body: dict[str, str] = response.json()
    return body


def _token(mailer: RecordingMailer) -> str:
    link = urlparse(mailer.sent[-1].link)
    assert link.netloc == "app.test" and link.path == "/reset-password"
    return parse_qs(link.query)["token"][0]


def _confirm(client: TestClient, token: str, password: str = NEW_PASSWORD) -> Response:
    response: Response = client.post(
        "/api/v1/auth/password-reset/confirm", json={"token": token, "newPassword": password}
    )
    return response


def test_rf_20_1_same_response_for_unknown_email(
    client: TestClient, app: FastAPI, mailer: RecordingMailer
) -> None:
    sign_up(client, language="en-US")
    known = _request(new_client(client.app), "ana@example.com")  # type: ignore[arg-type]
    unknown = _request(new_client(client.app), "nobody@example.com")  # type: ignore[arg-type]
    malformed = _request(new_client(client.app), "nobody")  # type: ignore[arg-type]
    assert known == unknown == malformed
    assert [(m.to, m.language) for m in mailer.sent] == [("ana@example.com", "en-US")]


def test_rf_20_1_smtp_failure_keeps_same_response(
    client: TestClient, mailer: RecordingMailer
) -> None:
    sign_up(client)
    mailer.fail = True
    assert _request(client) == {"status": "accepted"}


def test_rf_20_2_reset_updates_password_and_ends_other_sessions(
    client: TestClient, app: FastAPI, mailer: RecordingMailer
) -> None:
    sign_up(client)
    other_device = new_client(app)
    login(other_device)
    _request(new_client(app))
    browser = new_client(app)
    response = _confirm(browser, _token(mailer))
    assert response.status_code == 200
    assert browser.get("/api/v1/auth/me").status_code == 200  # new session for this browser
    assert client.get("/api/v1/auth/me").status_code == 401
    assert other_device.get("/api/v1/auth/me").status_code == 401
    assert login(new_client(app)).status_code == 401  # old password
    assert login(new_client(app), password=NEW_PASSWORD).status_code == 200


def test_rf_20_3_expired_or_used_link_refused(
    client: TestClient,
    app: FastAPI,
    mailer: RecordingMailer,
    clock: FixedClock,
) -> None:
    sign_up(client)
    _request(client)
    used = _token(mailer)
    assert _confirm(new_client(app), used).status_code == 200
    second_use = _confirm(new_client(app), used)
    assert second_use.status_code == 410
    assert second_use.json()["code"] == "identity.reset_link_invalid"

    _request(client)
    clock.advance(minutes=30)
    assert _confirm(new_client(app), _token(mailer)).status_code == 410
    assert _confirm(new_client(app), "made-up-token").status_code == 410


def test_rf_20_2_weak_new_password_keeps_link_usable(
    client: TestClient, app: FastAPI, mailer: RecordingMailer
) -> None:
    sign_up(client)
    _request(client)
    token = _token(mailer)
    weak = _confirm(new_client(app), token, password="ana@example.com")
    assert weak.status_code == 422
    assert weak.json()["errors"] == {"newPassword": "identity.password_equals_email"}
    assert _confirm(new_client(app), token).status_code == 200


def test_rb_19_at_most_3_reset_requests_per_hour(
    client: TestClient,
    mailer: RecordingMailer,
    clock: FixedClock,
) -> None:
    sign_up(client)
    for _ in range(4):
        _request(client)
    assert len(mailer.sent) == 3
    clock.advance(minutes=61)
    _request(client)
    assert len(mailer.sent) == 4
