"""Request and response bodies of /api/v1/auth (camelCase JSON)."""

from datetime import date
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field
from pydantic.alias_generators import to_camel

from app.shared.domain.language import Language
from app.shared.domain.money import Currency


class ApiModel(BaseModel):
    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True)


class SignUpRequest(ApiModel):
    email: str = Field(max_length=320)
    password: str = Field(max_length=1024)
    base_currency: Currency
    language: Language


class LoginRequest(ApiModel):
    email: str = Field(max_length=320)
    password: str = Field(max_length=1024)


class PasswordResetRequest(ApiModel):
    email: str = Field(max_length=320)


class PasswordResetConfirm(ApiModel):
    token: str = Field(max_length=256)
    new_password: str = Field(max_length=1024)


class MoneyOut(ApiModel):
    amount: str  # decimal string, never a JSON number (ADR-0004)
    currency: Currency


class UserOut(ApiModel):
    id: UUID
    email: str
    language: Language


class WorkspaceOut(ApiModel):
    id: UUID
    type: str
    base_currency: Currency
    opening_cash_balance: MoneyOut
    opening_date: date


class SessionOut(ApiModel):
    user: UserOut
    workspace: WorkspaceOut
    csrf_token: str


class PasswordResetAccepted(ApiModel):
    status: str = "accepted"


class JobResult(ApiModel):
    job: str
    removed: int
