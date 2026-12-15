"""SQLAlchemy implementations of the identity repository ports."""

from datetime import datetime
from decimal import Decimal
from uuid import UUID, uuid4

from sqlalchemy import delete, func, or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session as DbSession

from app.identity.domain.email import Email
from app.identity.domain.errors import EmailTakenError
from app.identity.domain.password_reset import PasswordResetToken
from app.identity.domain.session import ABSOLUTE_LIFETIME, IDLE_TIMEOUT, Session
from app.identity.domain.tokens import hash_token
from app.identity.domain.user import User
from app.identity.domain.workspace import Workspace, WorkspaceType
from app.identity.infrastructure.models import (
    LoginFailureRow,
    PasswordResetTokenRow,
    SessionRow,
    UserRow,
    WorkspaceRow,
)
from app.shared.domain.language import Language
from app.shared.domain.money import Currency, Money
from app.shared.domain.theme import Theme


def _user(row: UserRow) -> User:
    return User(
        id=row.id,
        email=Email(row.email),
        password_hash=row.password_hash,
        language=Language(row.language),
        created_at=row.created_at,
        theme=Theme(row.theme) if row.theme else None,
    )


class SqlUserRepository:
    def __init__(self, db: DbSession) -> None:
        self._db = db

    def add(self, user: User) -> None:
        self._db.add(
            UserRow(
                id=user.id,
                email=user.email.value,
                password_hash=user.password_hash,
                language=user.language.value,
                theme=user.theme.value if user.theme else None,
                created_at=user.created_at,
            )
        )
        try:
            self._db.flush()
        except IntegrityError as exc:  # concurrent sign-up with the same e-mail (RF-01.2)
            raise EmailTakenError from exc

    def get(self, user_id: UUID) -> User | None:
        row = self._db.get(UserRow, user_id)
        return _user(row) if row else None

    def get_by_email(self, email: Email) -> User | None:
        row = self._db.scalar(select(UserRow).where(UserRow.email == email.value))
        return _user(row) if row else None

    def update(self, user: User) -> None:
        row = self._db.get_one(UserRow, user.id)
        row.password_hash = user.password_hash
        row.language = user.language.value
        row.theme = user.theme.value if user.theme else None
        self._db.flush()


class SqlWorkspaceRepository:
    def __init__(self, db: DbSession) -> None:
        self._db = db

    def add(self, workspace: Workspace) -> None:
        self._db.add(
            WorkspaceRow(
                id=workspace.id,
                owner_id=workspace.owner_id,
                type=workspace.type.value,
                base_currency=workspace.base_currency.value,
                opening_cash_balance=workspace.opening_cash_balance.rounded().amount,
                opening_date=workspace.opening_date,
                created_at=workspace.created_at,
            )
        )
        self._db.flush()

    def get_owned_by(self, user_id: UUID) -> Workspace | None:
        row = self._db.scalar(select(WorkspaceRow).where(WorkspaceRow.owner_id == user_id))
        if row is None:
            return None
        currency = Currency(row.base_currency)
        return Workspace(
            id=row.id,
            owner_id=row.owner_id,
            type=WorkspaceType(row.type),
            base_currency=currency,
            opening_cash_balance=Money(Decimal(row.opening_cash_balance), currency),
            opening_date=row.opening_date,
            created_at=row.created_at,
        )


def _session(row: SessionRow) -> Session:
    return Session(
        id=row.id,
        token_hash=row.token_hash,
        user_id=row.user_id,
        workspace_id=row.workspace_id,
        csrf_token=row.csrf_token,
        created_at=row.created_at,
        last_seen_at=row.last_seen_at,
    )


class SqlSessionRepository:
    def __init__(self, db: DbSession) -> None:
        self._db = db

    def add(self, session: Session) -> None:
        self._db.add(
            SessionRow(
                id=session.id,
                token_hash=session.token_hash,
                user_id=session.user_id,
                workspace_id=session.workspace_id,
                csrf_token=session.csrf_token,
                created_at=session.created_at,
                last_seen_at=session.last_seen_at,
            )
        )
        self._db.flush()

    def get_by_token_hash(self, token_hash: str) -> Session | None:
        row = self._db.scalar(select(SessionRow).where(SessionRow.token_hash == token_hash))
        return _session(row) if row else None

    def update(self, session: Session) -> None:
        row = self._db.get_one(SessionRow, session.id)
        row.last_seen_at = session.last_seen_at
        self._db.flush()

    def delete(self, session_id: UUID) -> None:
        self._db.execute(delete(SessionRow).where(SessionRow.id == session_id))

    def delete_all_of_user(self, user_id: UUID) -> None:
        self._db.execute(delete(SessionRow).where(SessionRow.user_id == user_id))

    def delete_expired(self, now: datetime) -> int:
        result = self._db.execute(
            delete(SessionRow).where(
                or_(
                    SessionRow.last_seen_at <= now - IDLE_TIMEOUT,
                    SessionRow.created_at <= now - ABSOLUTE_LIFETIME,
                )
            )
        )
        return int(getattr(result, "rowcount", 0) or 0)


class SqlPasswordResetTokenRepository:
    def __init__(self, db: DbSession) -> None:
        self._db = db

    def add(self, token: PasswordResetToken) -> None:
        self._db.add(
            PasswordResetTokenRow(
                id=token.id,
                token_hash=token.token_hash,
                user_id=token.user_id,
                created_at=token.created_at,
                expires_at=token.expires_at,
                used_at=token.used_at,
            )
        )
        self._db.flush()

    def get_by_token_hash(self, token_hash: str) -> PasswordResetToken | None:
        row = self._db.scalar(
            select(PasswordResetTokenRow)
            .where(PasswordResetTokenRow.token_hash == token_hash)
            .with_for_update()  # two concurrent confirms cannot both use the link
        )
        if row is None:
            return None
        return PasswordResetToken(
            id=row.id,
            token_hash=row.token_hash,
            user_id=row.user_id,
            created_at=row.created_at,
            expires_at=row.expires_at,
            used_at=row.used_at,
        )

    def update(self, token: PasswordResetToken) -> None:
        row = self._db.get_one(PasswordResetTokenRow, token.id)
        row.used_at = token.used_at
        self._db.flush()

    def requested_since(self, user_id: UUID, since: datetime) -> list[datetime]:
        return list(
            self._db.scalars(
                select(PasswordResetTokenRow.created_at).where(
                    PasswordResetTokenRow.user_id == user_id,
                    PasswordResetTokenRow.created_at > since,
                )
            )
        )

    def delete_older_than(self, cutoff: datetime) -> None:
        self._db.execute(
            delete(PasswordResetTokenRow).where(PasswordResetTokenRow.created_at < cutoff)
        )


def _email_hash(email: Email) -> str:
    return hash_token(email.value)


class SqlLoginFailureRepository:
    def __init__(self, db: DbSession) -> None:
        self._db = db

    def add(self, email: Email, at: datetime) -> None:
        self._db.add(LoginFailureRow(id=uuid4(), email_hash=_email_hash(email), occurred_at=at))
        self._db.flush()

    def since(self, email: Email, since: datetime) -> list[datetime]:
        return list(
            self._db.scalars(
                select(LoginFailureRow.occurred_at).where(
                    LoginFailureRow.email_hash == _email_hash(email),
                    LoginFailureRow.occurred_at > since,
                )
            )
        )

    def clear(self, email: Email) -> None:
        self._db.execute(
            delete(LoginFailureRow).where(LoginFailureRow.email_hash == _email_hash(email))
        )

    def delete_older_than(self, cutoff: datetime) -> None:
        self._db.execute(delete(LoginFailureRow).where(LoginFailureRow.occurred_at < cutoff))


def count_users(db: DbSession) -> int:
    """Test and diagnostics helper."""
    return int(db.scalar(select(func.count()).select_from(UserRow)) or 0)
