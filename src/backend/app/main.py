"""FastAPI app factory."""

from fastapi import FastAPI

from app.config import Settings, get_settings
from app.shared.api.frontend import mount_frontend
from app.shared.api.problems import register_problem_handlers
from app.shared.api.security_headers import add_security_headers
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

    register_problem_handlers(app)
    add_security_headers(app, hsts=settings.is_production)
    # Module routers are included here by later tasks (e.g. identity in #59).
    if settings.frontend_dist is not None:
        mount_frontend(app, settings.frontend_dist)  # must stay last: catch-all route
    return app
