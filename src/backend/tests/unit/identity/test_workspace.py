from datetime import UTC, date, datetime
from decimal import Decimal
from uuid import uuid4

import pytest

from app.identity.domain.account import NewAccount, open_account
from app.identity.domain.email import Email
from app.identity.domain.errors import WeakPasswordError, WorkspaceAccessDeniedError
from app.identity.domain.workspace import WorkspaceType, ensure_same_workspace
from app.shared.domain.clock import FixedClock
from app.shared.domain.language import Language
from app.shared.domain.money import Currency, Money
from tests.unit.identity.fakes import FakeHasher

CLOCK = FixedClock(datetime(2026, 12, 11, 23, 59, tzinfo=UTC))


PASSWORD = "a long passphrase"


def _open(currency: Currency = Currency.BRL, password: str = PASSWORD) -> NewAccount:
    return open_account(
        email=Email.parse("ana@example.com"),
        password=password,
        base_currency=currency,
        language=Language.PT_BR,
        hasher=FakeHasher(),
        clock=CLOCK,
    )


def test_rf_01_1_open_account_creates_user_and_personal_workspace() -> None:
    account = _open(Currency.USD)
    assert account.user.email.value == "ana@example.com"
    assert account.user.language is Language.PT_BR
    assert account.user.password_hash == "hashed:a long passphrase"  # never the plain password
    assert account.workspace.type is WorkspaceType.PERSONAL
    assert account.workspace.base_currency is Currency.USD


def test_rf_01_1_weak_password_creates_nothing() -> None:
    with pytest.raises(WeakPasswordError):
        _open(password="short")


def test_rb_03_user_owns_one_workspace() -> None:
    account = _open()
    assert account.workspace.owner_id == account.user.id


def test_rb_03_access_to_other_workspace_denied_as_not_found() -> None:
    account = _open()
    account.workspace.ensure_owns(account.workspace.id)
    with pytest.raises(WorkspaceAccessDeniedError) as exc:
        account.workspace.ensure_owns(uuid4())
    assert exc.value.status == 404
    with pytest.raises(WorkspaceAccessDeniedError):
        ensure_same_workspace(uuid4(), uuid4())


def test_rf_21_2_opening_cash_balance_zero_at_creation_date() -> None:
    workspace = _open(Currency.EUR).workspace
    assert workspace.opening_cash_balance == Money(Decimal("0.00"), Currency.EUR)
    assert workspace.opening_date == date(2026, 12, 11)


def test_rb_20_exactly_one_opening_cash_balance_in_base_currency() -> None:
    workspace = _open(Currency.BRL).workspace
    with pytest.raises(ValueError, match="base currency"):
        type(workspace)(
            id=workspace.id,
            owner_id=workspace.owner_id,
            type=workspace.type,
            base_currency=Currency.BRL,
            opening_cash_balance=Money(Decimal("0.00"), Currency.USD),
            opening_date=workspace.opening_date,
            created_at=workspace.created_at,
        )
