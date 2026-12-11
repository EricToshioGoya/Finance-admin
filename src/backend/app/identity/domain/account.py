"""Opening an account: one user and exactly one personal workspace (RF-01.1, RB-03, RB-20)."""

from dataclasses import dataclass
from decimal import Decimal
from uuid import uuid4

from app.identity.domain.email import Email
from app.identity.domain.password import validate_password
from app.identity.domain.ports import PasswordHasher
from app.identity.domain.user import User
from app.identity.domain.workspace import Workspace, WorkspaceType
from app.shared.domain.clock import Clock
from app.shared.domain.language import Language
from app.shared.domain.money import Currency, Money


@dataclass(frozen=True, slots=True)
class NewAccount:
    user: User
    workspace: Workspace


def open_account(
    *,
    email: Email,
    password: str,
    base_currency: Currency,
    language: Language,
    hasher: PasswordHasher,
    clock: Clock,
) -> NewAccount:
    """Build the user and the personal workspace; persistence is the caller's job.

    E-mail uniqueness (RF-01.2) is checked by the application layer against the repository.
    """
    validate_password(password, email)
    now = clock.now()
    user = User(
        id=uuid4(),
        email=email,
        password_hash=hasher.hash(password),
        language=language,
        created_at=now,
    )
    workspace = Workspace(
        id=uuid4(),
        owner_id=user.id,
        type=WorkspaceType.PERSONAL,
        base_currency=base_currency,
        # RF-21.2 / RB-20: opening cash balance zero at the creation date.
        opening_cash_balance=Money(Decimal("0.00"), base_currency),
        opening_date=clock.today(),
        created_at=now,
    )
    return NewAccount(user=user, workspace=workspace)
