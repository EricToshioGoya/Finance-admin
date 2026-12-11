import os

import pytest

from app.config import Settings


@pytest.fixture
def settings() -> Settings:
    """Settings for tests; integration tests need FA_DATABASE_URL pointing to PostgreSQL."""
    return Settings(
        environment="test",
        database_url=os.environ.get(
            "FA_DATABASE_URL", "postgresql+psycopg://finance:finance@localhost:5432/finance_test"
        ),
        jobs_token="test-jobs-token",
    )
