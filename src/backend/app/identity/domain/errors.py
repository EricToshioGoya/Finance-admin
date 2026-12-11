"""Typed errors of the identity module; codes are translated by the frontend."""

from app.shared.domain.errors import DomainError


class InvalidEmailError(DomainError):
    code = "identity.email_invalid"
    status = 422

    def __init__(self) -> None:
        super().__init__(field_errors={"email": self.code})


class WeakPasswordError(DomainError):
    """Password violates the policy of RNF-03; `reason` is the field error code."""

    status = 422

    def __init__(self, reason: str, field: str = "password") -> None:
        super().__init__(reason, field_errors={field: reason})


class EmailTakenError(DomainError):
    code = "identity.email_taken"
    status = 409

    def __init__(self) -> None:
        super().__init__(field_errors={"email": self.code})


class InvalidCredentialsError(DomainError):
    """Same error whether the e-mail exists or not (RF-01.4)."""

    code = "identity.invalid_credentials"
    status = 401


class LoginBlockedError(DomainError):
    code = "identity.login_blocked"
    status = 429


class NotAuthenticatedError(DomainError):
    code = "identity.not_authenticated"
    status = 401


class ResetLinkInvalidError(DomainError):
    """Expired, used or unknown reset link (RF-20.3)."""

    code = "identity.reset_link_invalid"
    status = 410


class WorkspaceAccessDeniedError(DomainError):
    """Record of another workspace; reported as not found to avoid disclosing it (RB-03)."""

    code = "identity.not_found"
    status = 404
