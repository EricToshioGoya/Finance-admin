"""Base class for domain errors with a stable code (`<module>.<reason>`)."""

from collections.abc import Mapping


class DomainError(Exception):
    """A business rule was violated.

    `code` is stable and translated by the frontend; `status` is the HTTP status the API uses;
    `field_errors` maps request fields to error codes (shown next to the field, RNF-05).
    """

    code: str = "domain.error"
    status: int = 422

    def __init__(
        self,
        code: str | None = None,
        *,
        status: int | None = None,
        field_errors: Mapping[str, str] | None = None,
    ) -> None:
        self.code = code or self.code
        self.status = status or self.status
        self.field_errors: dict[str, str] = dict(field_errors or {})
        super().__init__(self.code)
