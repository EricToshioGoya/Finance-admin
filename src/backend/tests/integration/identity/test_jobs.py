from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.shared.domain.clock import FixedClock
from tests.integration.identity.helpers import sign_up

URL = "/api/internal/jobs/session-cleanup"


def test_rnf_03_cleanup_job_removes_expired_sessions(
    client: TestClient, app: FastAPI, clock: FixedClock
) -> None:
    sign_up(client)
    clock.advance(minutes=61)
    response = client.post(URL, headers={"Authorization": "Bearer test-jobs-token"})
    assert response.status_code == 200
    assert response.json() == {"job": "session-cleanup", "removed": 1}


def test_cleanup_job_requires_token(client: TestClient) -> None:
    assert client.post(URL).status_code == 401
    assert client.post(URL, headers={"Authorization": "Bearer wrong"}).status_code == 401
