from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.categories.application.service import list_categories
from tests.integration.conftest import new_client
from tests.integration.identity.helpers import sign_up


def test_rb_03_session_cannot_read_other_workspace(client: TestClient, app: FastAPI) -> None:
    ana = sign_up(client, email="ana@example.com").json()
    bob_client = new_client(app)
    bob = sign_up(bob_client, email="bob@example.com").json()
    assert ana["workspace"]["id"] != bob["workspace"]["id"]
    # Each session only ever resolves to its own user and workspace.
    assert client.get("/api/v1/auth/me").json()["workspace"]["id"] == ana["workspace"]["id"]
    assert bob_client.get("/api/v1/auth/me").json()["workspace"]["id"] == bob["workspace"]["id"]
    # Repositories filter by workspace: Ana's categories never include Bob's.
    with app.state.session_factory() as db:
        ana_ids = {c.id for c in list_categories(db, ana["workspace"]["id"])}
        bob_ids = {c.id for c in list_categories(db, bob["workspace"]["id"])}
    assert ana_ids and bob_ids and not ana_ids & bob_ids


def test_rb_03_request_without_valid_session_is_rejected(app: FastAPI) -> None:
    anonymous = new_client(app)
    assert anonymous.get("/api/v1/auth/me").status_code == 401
    forged = TestClient(app, base_url="https://testserver", cookies={"session": "forged"})
    assert forged.get("/api/v1/auth/me").status_code == 401
