"""RFC 9457 problem details for every error; the frontend translates `code`."""

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.shared.domain.errors import DomainError

PROBLEM_JSON = "application/problem+json"


def problem(status: int, code: str, errors: dict[str, str] | None = None) -> JSONResponse:
    body: dict[str, object] = {"type": "about:blank", "status": status, "code": code}
    if errors:
        body["errors"] = errors
    return JSONResponse(body, status_code=status, media_type=PROBLEM_JSON)


async def _domain_error(_: Request, exc: Exception) -> JSONResponse:
    if not isinstance(exc, DomainError):  # handlers are registered per type
        raise exc
    return problem(exc.status, exc.code, exc.field_errors)


async def _validation_error(_: Request, exc: Exception) -> JSONResponse:
    if not isinstance(exc, RequestValidationError):  # handlers are registered per type
        raise exc
    # Field path without the "body"/"query" prefix; the value is a generic code, never input.
    errors = {
        ".".join(str(p) for p in err["loc"][1:]) or "request": f"validation.{err['type']}"
        for err in exc.errors()
    }
    return problem(422, "request.invalid", errors)


async def _http_error(_: Request, exc: Exception) -> JSONResponse:
    if not isinstance(exc, StarletteHTTPException):  # handlers are registered per type
        raise exc
    return problem(exc.status_code, f"http.{exc.status_code}")


def register_problem_handlers(app: FastAPI) -> None:
    app.add_exception_handler(DomainError, _domain_error)
    app.add_exception_handler(RequestValidationError, _validation_error)
    app.add_exception_handler(StarletteHTTPException, _http_error)
