from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import func, select

from app.categories.application.service import list_categories
from app.identity.infrastructure.models import UserRow, WorkspaceRow
from app.identity.infrastructure.repositories import count_users
from tests.integration.identity.helpers import sign_up


def test_rf_01_1_sign_up_creates_user_and_workspace(client: TestClient, app: FastAPI) -> None:
    response = sign_up(client, email="  Ana@Example.com ", currency="USD")
    assert response.status_code == 201
    body = response.json()
    assert body["user"]["email"] == "ana@example.com"
    assert body["workspace"]["baseCurrency"] == "USD"
    assert body["workspace"]["type"] == "personal"
    assert body["csrfToken"]
    cookie = response.headers["set-cookie"].lower()
    assert "httponly" in cookie and "secure" in cookie and "samesite=lax" in cookie
    assert client.get("/api/v1/auth/me").status_code == 200  # signed in right away
    with app.state.session_factory() as db:
        assert db.scalar(select(func.count()).select_from(WorkspaceRow)) == 1


def test_rf_21_2_sign_up_sets_opening_cash_balance_zero_today(client: TestClient) -> None:
    workspace = sign_up(client, currency="EUR").json()["workspace"]
    assert workspace["openingCashBalance"] == {"amount": "0.00", "currency": "EUR"}
    assert workspace["openingDate"] == "2026-12-11"


def test_rf_01_2_duplicate_email_rejected_without_partial_data(
    client: TestClient, app: FastAPI
) -> None:
    assert sign_up(client).status_code == 201
    response = sign_up(client, email="ANA@example.com", currency="USD")
    assert response.status_code == 409
    assert response.json()["code"] == "identity.email_taken"
    with app.state.session_factory() as db:
        assert count_users(db) == 1
        assert db.scalar(select(func.count()).select_from(WorkspaceRow)) == 1


def test_rf_01_1_invalid_input_is_rejected_next_to_the_field(client: TestClient) -> None:
    weak = sign_up(client, password="short")
    assert weak.status_code == 422
    assert weak.json()["errors"] == {"password": "identity.password_too_short"}
    bad_email = sign_up(client, email="not-an-email")
    assert bad_email.json()["errors"] == {"email": "identity.email_invalid"}
    bad_currency = sign_up(client, currency="GBP")
    assert bad_currency.status_code == 422
    assert "baseCurrency" in bad_currency.json()["errors"]


def test_rf_03_1_sign_up_creates_default_categories(client: TestClient, app: FastAPI) -> None:
    workspace_id = sign_up(client, language="en-US").json()["workspace"]["id"]
    with app.state.session_factory() as db:
        names = {c.name for c in list_categories(db, workspace_id)}
    assert len(names) == 24
    assert {"Salary", "Food", "Stocks", "Mortgage"} <= names


def test_rf_17_5_sign_up_saves_language(client: TestClient, app: FastAPI) -> None:
    assert sign_up(client, language="en-US").json()["user"]["language"] == "en-US"
    with app.state.session_factory() as db:
        assert db.scalar(select(UserRow.language)) == "en-US"


def test_rnf_03_password_stored_with_argon2id(client: TestClient, app: FastAPI) -> None:
    sign_up(client)
    with app.state.session_factory() as db:
        stored = db.scalar(select(UserRow.password_hash))
    assert stored is not None and stored.startswith("$argon2id$")
    assert "a long passphrase" not in stored
