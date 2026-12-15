"""Typed errors of the entries module; codes are translated by the frontend."""

from app.shared.domain.errors import DomainError


class EntryNotFoundError(DomainError):
    """Unknown entry or entry of another workspace (RB-03)."""

    code = "entries.not_found"
    status = 404


class EntryAmountInvalidError(DomainError):
    """RB-01: the amount is greater than zero and has at most 2 decimal places."""

    code = "entries.amount_invalid"
    status = 422

    def __init__(self) -> None:
        super().__init__(field_errors={"amount": self.code})


class EntryDescriptionInvalidError(DomainError):
    """The description has at most 200 characters after trimming."""

    code = "entries.description_invalid"
    status = 422

    def __init__(self) -> None:
        super().__init__(field_errors={"description": self.code})


class PeriodInvalidError(DomainError):
    """A period runs from a month to the same or a later month, at most 24 months."""

    code = "entries.period_invalid"
    status = 422


class CursorInvalidError(DomainError):
    """The pagination cursor was not issued by this API."""

    code = "entries.cursor_invalid"
    status = 422

    def __init__(self) -> None:
        super().__init__(field_errors={"cursor": self.code})
