"""FastAPI app factory."""

from fastapi import FastAPI

from app.categories.api.router import router as categories_router
from app.categories.application.service import CategoriesConfig
from app.config import Settings, get_settings
from app.entries.api.router import router as entries_router
from app.entries.application.service import EntriesConfig, entry_category_usage
from app.identity.api.router import router as identity_router
from app.identity.application.service import IdentityConfig
from app.identity.infrastructure.mailer import SmtpMailer
from app.identity.infrastructure.security import Argon2PasswordHasher, SecretsTokenGenerator
from app.jobs.router import router as jobs_router
from app.shared.api.frontend import mount_frontend
from app.shared.api.problems import register_problem_handlers
from app.shared.api.security_headers import add_security_headers
from app.shared.domain.clock import SystemClock
from app.shared.infrastructure.db import make_engine, make_session_factory


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or get_settings()
    app = FastAPI(
        title="Finance Admin API",
        version="0.1.0",
        openapi_url="/api/v1/openapi.json",
        docs_url=None,  # Swagger UI needs a CDN blocked by the CSP; use the OpenAPI JSON
        redoc_url=None,
    )
    engine = make_engine(str(settings.database_url))
    app.state.settings = settings
    app.state.session_factory = make_session_factory(engine)
    app.state.identity_config = IdentityConfig(
        hasher=Argon2PasswordHasher(),
        tokens=SecretsTokenGenerator(),
        mailer=SmtpMailer(
            settings.smtp_host,
            settings.smtp_port,
            settings.smtp_sender,
            starttls=settings.smtp_starttls,
            username=settings.smtp_username,
            password=settings.smtp_password.get_secret_value() if settings.smtp_password else None,
        ),
        clock=SystemClock(),
        public_url=settings.public_url.rstrip("/"),
    )
    app.state.categories_config = CategoriesConfig(
        clock=SystemClock(), usage_factories=[entry_category_usage]
    )
    app.state.entries_config = EntriesConfig(clock=SystemClock())

    register_problem_handlers(app)
    add_security_headers(app, hsts=settings.is_production)
    app.include_router(identity_router)
    app.include_router(categories_router)
    app.include_router(entries_router)
    app.include_router(jobs_router)
    if settings.frontend_dist is not None:
        mount_frontend(app, settings.frontend_dist)  # must stay last: catch-all route
    return app
