"""Use cases of the identity module; one database transaction per call (ADR-0001)."""

import logging
from dataclasses import dataclass
from datetime import timedelta
from urllib.parse import quote
from uuid import UUID

from sqlalchemy.orm import Session as DbSession

from app.categories.application.service import create_default_categories
from app.identity.domain.account import open_account
from app.identity.domain.email import Email
from app.identity.domain.errors import (
    EmailTakenError,
    InvalidCredentialsError,
    InvalidEmailError,
    LoginBlockedError,
    NotAuthenticatedError,
    ResetLinkInvalidError,
)
from app.identity.domain.login_throttle import RETENTION, is_blocked
from app.identity.domain.password import validate_password
from app.identity.domain.password_reset import (
    LINK_LIFETIME,
    can_request_reset,
    issue_reset_link,
)
from app.identity.domain.ports import Mailer, PasswordHasher, TokenGenerator
from app.identity.domain.session import Session, StartedSession, start_session
from app.identity.domain.tokens import hash_token
from app.identity.domain.user import User
from app.identity.domain.workspace import Workspace
from app.identity.infrastructure.repositories import (
    SqlLoginFailureRepository,
    SqlPasswordResetTokenRepository,
    SqlSessionRepository,
    SqlUserRepository,
    SqlWorkspaceRepository,
)
from app.shared.domain.clock import Clock
from app.shared.domain.language import Language
from app.shared.domain.money import Currency
from app.shared.domain.theme import Theme

logger = logging.getLogger(__name__)


@dataclass(frozen=True, slots=True)
class IdentityConfig:
    hasher: PasswordHasher
    tokens: TokenGenerator
    mailer: Mailer
    clock: Clock
    public_url: str


@dataclass(frozen=True, slots=True)
class CurrentUser:
    user: User
    workspace: Workspace
    session: Session


@dataclass(frozen=True, slots=True)
class AuthResult:
    current: CurrentUser
    token: str  # goes into the session cookie


class IdentityService:
    def __init__(self, db: DbSession, config: IdentityConfig) -> None:
        self._db = db
        self._cfg = config
        self._users = SqlUserRepository(db)
        self._workspaces = SqlWorkspaceRepository(db)
        self._sessions = SqlSessionRepository(db)
        self._reset_tokens = SqlPasswordResetTokenRepository(db)
        self._failures = SqlLoginFailureRepository(db)

    # RF-01.1, RF-01.2, RF-03.1, RF-17.5, RF-21.2
    def sign_up(
        self, *, email: str, password: str, base_currency: Currency, language: Language
    ) -> AuthResult:
        parsed = Email.parse(email)
        if self._users.get_by_email(parsed) is not None:
            raise EmailTakenError
        account = open_account(
            email=parsed,
            password=password,
            base_currency=base_currency,
            language=language,
            hasher=self._cfg.hasher,
            clock=self._cfg.clock,
        )
        self._users.add(account.user)
        self._workspaces.add(account.workspace)
        create_default_categories(
            self._db, account.workspace.id, account.user.language, self._cfg.clock.now()
        )
        return self._start(account.user, account.workspace)

    # RF-01.3, RF-01.4, RNF-03 (throttling and rotation)
    def log_in(self, *, email: str, password: str, previous_token: str | None) -> AuthResult:
        now = self._cfg.clock.now()
        try:
            parsed = Email.parse(email)
        except InvalidEmailError:
            self._cfg.hasher.verify_dummy(password)
            raise InvalidCredentialsError from None
        if is_blocked(self._failures.since(parsed, now - RETENTION), now):
            raise LoginBlockedError
        user = self._users.get_by_email(parsed)
        if user is None:
            self._cfg.hasher.verify_dummy(password)  # same cost as a real check
        if user is None or not self._cfg.hasher.verify(user.password_hash, password):
            self._failures.add(parsed, now)
            # The failure must survive the error response, so it is committed on its own.
            self._db.commit()
            raise InvalidCredentialsError
        self._failures.clear(parsed)
        if previous_token:  # rotation: the identifier presented before login is discarded
            self._delete_session(previous_token)
        workspace = self._workspaces.get_owned_by(user.id)
        if workspace is None:  # pragma: no cover - guarded by RB-03 at sign-up
            raise InvalidCredentialsError
        return self._start(user, workspace)

    # RF-01.5
    def log_out(self, token: str) -> None:
        self._delete_session(token)

    # Every authenticated request; RNF-03 idle and absolute timeouts.
    def authenticate(self, token: str | None) -> CurrentUser:
        if not token:
            raise NotAuthenticatedError
        now = self._cfg.clock.now()
        session = self._sessions.get_by_token_hash(hash_token(token))
        if session is None:
            raise NotAuthenticatedError
        if session.is_expired(now):
            self._sessions.delete(session.id)
            self._db.commit()
            raise NotAuthenticatedError
        user = self._users.get(session.user_id)
        workspace = self._workspaces.get_owned_by(session.user_id)
        if user is None or workspace is None or workspace.id != session.workspace_id:
            raise NotAuthenticatedError
        session.touch(now)
        self._sessions.update(session)
        return CurrentUser(user=user, workspace=workspace, session=session)

    # RF-17.3, RF-19.2: only the user of the session is changed.
    def update_preferences(
        self, current: CurrentUser, *, language: Language | None, theme: Theme | None
    ) -> CurrentUser:
        user = current.user
        user.change_preferences(language=language, theme=theme)
        self._users.update(user)
        return current

    # RF-20.1, RB-19
    def request_password_reset(self, email: str) -> None:
        """Same outcome for any e-mail; nothing tells the caller whether it exists."""
        try:
            parsed = Email.parse(email)
        except InvalidEmailError:
            return
        user = self._users.get_by_email(parsed)
        if user is None:
            return
        now = self._cfg.clock.now()
        if not can_request_reset(
            self._reset_tokens.requested_since(user.id, now - timedelta(hours=1)), now
        ):
            return
        issued = issue_reset_link(user_id=user.id, tokens=self._cfg.tokens, now=now)
        self._reset_tokens.add(issued.record)
        link = f"{self._cfg.public_url}/reset-password?token={quote(issued.token)}"
        try:
            self._cfg.mailer.send_password_reset(user.email, link, user.language)
        except OSError:
            # Request stays accepted (03-architecture, SMTP failure behavior); no e-mail logged.
            logger.exception("password reset e-mail could not be sent")

    # RF-20.2, RF-20.3, RB-19
    def reset_password(self, *, token: str, new_password: str) -> AuthResult:
        now = self._cfg.clock.now()
        record = self._reset_tokens.get_by_token_hash(hash_token(token))
        if record is None or not record.is_usable(now):
            raise ResetLinkInvalidError
        user = self._users.get(record.user_id)
        workspace = self._workspaces.get_owned_by(record.user_id)
        if user is None or workspace is None:
            raise ResetLinkInvalidError
        # Policy first, so a weak password does not burn the link.
        validate_password(new_password, user.email, field="newPassword")
        record.consume(now)
        self._reset_tokens.update(record)
        user.change_password_hash(self._cfg.hasher.hash(new_password))
        self._users.update(user)
        self._sessions.delete_all_of_user(user.id)  # ends every other session
        self._failures.clear(user.email)
        return self._start(user, workspace)

    # Internal job (ADR-0009): expired sessions and stale throttling/reset records.
    def clean_up(self) -> int:
        now = self._cfg.clock.now()
        removed = self._sessions.delete_expired(now)
        self._failures.delete_older_than(now - RETENTION)
        self._reset_tokens.delete_older_than(now - max(LINK_LIFETIME, timedelta(hours=1)))
        return removed

    def _start(self, user: User, workspace: Workspace) -> AuthResult:
        started: StartedSession = start_session(
            user_id=user.id,
            workspace_id=workspace.id,
            tokens=self._cfg.tokens,
            now=self._cfg.clock.now(),
        )
        self._sessions.add(started.session)
        current = CurrentUser(user=user, workspace=workspace, session=started.session)
        return AuthResult(current=current, token=started.token)

    def _delete_session(self, token: str) -> None:
        session = self._sessions.get_by_token_hash(hash_token(token))
        if session is not None:
            self._sessions.delete(session.id)


def workspace_of(current: CurrentUser) -> UUID:
    """The only workspace a request may touch (RB-03)."""
    return current.workspace.id
