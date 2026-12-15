"""Routes of /api/v1/auth (plan: .specify/plans/s1-auth-workspace.md)."""

from fastapi import APIRouter, Request, Response, status

from app.identity.api.dependencies import SESSION_COOKIE, Current, Identity
from app.identity.api.schemas import (
    LoginRequest,
    MoneyOut,
    PasswordResetAccepted,
    PasswordResetConfirm,
    PasswordResetRequest,
    PreferencesPatch,
    SessionOut,
    SignUpRequest,
    UserOut,
    WorkspaceOut,
)
from app.identity.application.service import AuthResult, CurrentUser
from app.identity.domain.session import ABSOLUTE_LIFETIME

router = APIRouter(prefix="/api/v1/auth", tags=["auth"])


def _session_out(current: CurrentUser) -> SessionOut:
    ws = current.workspace
    return SessionOut(
        user=UserOut(
            id=current.user.id,
            email=current.user.email.value,
            language=current.user.language,
            theme=current.user.theme,
        ),
        workspace=WorkspaceOut(
            id=ws.id,
            type=ws.type.value,
            base_currency=ws.base_currency,
            opening_cash_balance=MoneyOut(
                amount=str(ws.opening_cash_balance.rounded().amount),
                currency=ws.opening_cash_balance.currency,
            ),
            opening_date=ws.opening_date,
        ),
        csrf_token=current.session.csrf_token,
    )


def _set_cookie(response: Response, result: AuthResult) -> SessionOut:
    response.set_cookie(
        SESSION_COOKIE,
        result.token,
        max_age=int(ABSOLUTE_LIFETIME.total_seconds()),
        httponly=True,
        secure=True,
        samesite="lax",
        path="/",
    )
    return _session_out(result.current)


def _clear_cookie(response: Response) -> None:
    response.delete_cookie(SESSION_COOKIE, path="/", secure=True, httponly=True, samesite="lax")


@router.post("/sign-up", status_code=status.HTTP_201_CREATED)
def sign_up(body: SignUpRequest, response: Response, identity: Identity) -> SessionOut:
    result = identity.sign_up(
        email=body.email,
        password=body.password,
        base_currency=body.base_currency,
        language=body.language,
    )
    return _set_cookie(response, result)


@router.post("/login")
def log_in(
    body: LoginRequest, request: Request, response: Response, identity: Identity
) -> SessionOut:
    result = identity.log_in(
        email=body.email, password=body.password, previous_token=request.cookies.get(SESSION_COOKIE)
    )
    return _set_cookie(response, result)


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def log_out(request: Request, current: Current, identity: Identity) -> Response:
    identity.log_out(request.cookies.get(SESSION_COOKIE, ""))
    response = Response(status_code=status.HTTP_204_NO_CONTENT)
    _clear_cookie(response)
    return response


@router.get("/me")
def me(current: Current) -> SessionOut:
    return _session_out(current)


@router.patch("/me/preferences")
def update_preferences(body: PreferencesPatch, current: Current, identity: Identity) -> SessionOut:
    return _session_out(
        identity.update_preferences(current, language=body.language, theme=body.theme)
    )


@router.post("/password-reset", status_code=status.HTTP_202_ACCEPTED)
def request_password_reset(body: PasswordResetRequest, identity: Identity) -> PasswordResetAccepted:
    identity.request_password_reset(body.email)
    return PasswordResetAccepted()


@router.post("/password-reset/confirm")
def confirm_password_reset(
    body: PasswordResetConfirm, response: Response, identity: Identity
) -> SessionOut:
    result = identity.reset_password(token=body.token, new_password=body.new_password)
    return _set_cookie(response, result)
