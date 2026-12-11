"""Internal jobs called by the scheduled GitHub Actions workflow (ADR-0009)."""

import hmac
from typing import Annotated

from fastapi import APIRouter, Header, Request
from sqlalchemy import text

from app.identity.api.dependencies import Identity
from app.identity.api.schemas import JobResult
from app.shared.api.deps import Db
from app.shared.domain.errors import DomainError

router = APIRouter(prefix="/api/internal/jobs", include_in_schema=False)

_LOCK_SESSION_CLEANUP = 4_201_001  # PostgreSQL advisory lock key of this job


class JobUnauthorizedError(DomainError):
    code = "jobs.unauthorized"
    status = 401


class JobRunningError(DomainError):
    code = "jobs.already_running"
    status = 409


def _check_token(request: Request, authorization: str | None) -> None:
    expected = request.app.state.settings.jobs_token.get_secret_value()
    sent = (authorization or "").removeprefix("Bearer ")
    if not hmac.compare_digest(sent.encode(), f"{expected}".encode()):
        raise JobUnauthorizedError


@router.post("/session-cleanup")
def session_cleanup(
    request: Request,
    db: Db,
    identity: Identity,
    authorization: Annotated[str | None, Header()] = None,
) -> JobResult:
    _check_token(request, authorization)
    locked = db.scalar(text("select pg_try_advisory_xact_lock(:k)"), {"k": _LOCK_SESSION_CLEANUP})
    if not locked:
        raise JobRunningError
    return JobResult(job="session-cleanup", removed=identity.clean_up())
