"""Integration fixtures: real PostgreSQL (FA_DATABASE_URL), migrated once, truncated per test."""

from collections.abc import Iterator
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import text

from app.config import Settings
from app.identity.application.service import IdentityConfig
from app.identity.domain.email import Email
from app.identity.infrastructure.security import Argon2PasswordHasher, SecretsTokenGenerator
from app.main import create_app
from app.shared.domain.clock import FixedClock
from app.shared.domain.language import Language

BACKEND = Path(__file__).resolve().parents[2]
TABLES = "entries, login_failures, password_reset_tokens, sessions, categories, workspaces, users"


@dataclass
class SentMail:
    to: str
    link: str
    language: Language


@dataclass
class RecordingMailer:
    sent: list[SentMail] = field(default_factory=list)
    fail: bool = False

    def send_password_reset(self, to: Email, link: str, language: Language) -> None:
        if self.fail:
            raise OSError("SMTP down")
        self.sent.append(SentMail(to.value, link, language))


@pytest.fixture(scope="session")
def migrated(request: pytest.FixtureRequest) -> None:
    import os

    os.environ.setdefault(
        "FA_DATABASE_URL", "postgresql+psycopg://finance:finance@localhost:5432/finance_test"
    )
    os.environ.setdefault("FA_JOBS_TOKEN", "test-jobs-token")
    config = Config(str(BACKEND / "alembic.ini"))
    command.upgrade(config, "head")


@pytest.fixture
def clock() -> FixedClock:
    return FixedClock(datetime(2026, 12, 11, 12, 0, tzinfo=UTC))


@pytest.fixture
def mailer() -> RecordingMailer:
    return RecordingMailer()


@pytest.fixture
def app(
    settings: Settings, migrated: None, clock: FixedClock, mailer: RecordingMailer
) -> Iterator[FastAPI]:
    application = create_app(settings)
    application.state.identity_config = IdentityConfig(
        hasher=Argon2PasswordHasher(),
        tokens=SecretsTokenGenerator(),
        mailer=mailer,
        clock=clock,
        public_url="https://app.test",
    )
    yield application
    with application.state.session_factory() as db:
        db.execute(text(f"TRUNCATE {TABLES} CASCADE"))
        db.commit()


@pytest.fixture
def client(app: FastAPI) -> TestClient:
    # https so the Secure session cookie is sent back.
    return TestClient(app, base_url="https://testserver")


def new_client(app: FastAPI) -> TestClient:
    return TestClient(app, base_url="https://testserver")
