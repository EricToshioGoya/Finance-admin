"""Authentication and CSRF dependencies used by every protected router."""

import hmac
from typing import Annotated

from fastapi import Depends, Request

from app.identity.application.service import CurrentUser, IdentityConfig, IdentityService
from app.shared.api.deps import Db
from app.shared.domain.errors import DomainError

SESSION_COOKIE = "session"
CSRF_HEADER = "X-CSRF-Token"
SAFE_METHODS = frozenset({"GET", "HEAD", "OPTIONS"})


class CsrfError(DomainError):
    code = "identity.csrf_invalid"
    status = 403


def identity_service(request: Request, db: Db) -> IdentityService:
    config: IdentityConfig = request.app.state.identity_config
    return IdentityService(db, config)


Identity = Annotated[IdentityService, Depends(identity_service)]


def current_user(request: Request, identity: Identity) -> CurrentUser:
    """Valid session required; state-changing methods also need the CSRF header (SEC-03)."""
    current = identity.authenticate(request.cookies.get(SESSION_COOKIE))
    if request.method not in SAFE_METHODS:
        sent = request.headers.get(CSRF_HEADER, "")
        if not hmac.compare_digest(sent.encode(), current.session.csrf_token.encode()):
            raise CsrfError
    return current


Current = Annotated[CurrentUser, Depends(current_user)]
