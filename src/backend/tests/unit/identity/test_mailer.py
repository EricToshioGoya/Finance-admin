import smtplib
from email.message import EmailMessage
from typing import Any, ClassVar

import pytest

from app.identity.domain.email import Email
from app.identity.infrastructure.mailer import SmtpMailer
from app.shared.domain.language import Language


class FakeSmtp:
    instances: ClassVar[list["FakeSmtp"]] = []

    def __init__(self, host: str, port: int, timeout: float) -> None:
        self.calls: list[str] = []
        self.sent: list[EmailMessage] = []
        FakeSmtp.instances.append(self)

    def __enter__(self) -> "FakeSmtp":
        return self

    def __exit__(self, *args: Any) -> None:
        return None

    def starttls(self) -> None:
        self.calls.append("starttls")

    def login(self, user: str, password: str) -> None:
        self.calls.append("login")

    def send_message(self, message: EmailMessage) -> None:
        self.sent.append(message)


@pytest.fixture(autouse=True)
def fake_smtp(monkeypatch: pytest.MonkeyPatch) -> None:
    FakeSmtp.instances.clear()
    monkeypatch.setattr(smtplib, "SMTP", FakeSmtp)


@pytest.mark.parametrize(
    ("language", "subject_word"), [(Language.PT_BR, "redefina"), (Language.EN_US, "reset")]
)
def test_rf_20_1_reset_email_in_user_language(language: Language, subject_word: str) -> None:
    SmtpMailer("smtp", 25, "no-reply@x.test").send_password_reset(
        Email.parse("ana@example.com"), "https://app.test/reset-password?token=t", language
    )
    message = FakeSmtp.instances[0].sent[0]
    assert subject_word in message["Subject"]
    assert message["To"] == "ana@example.com"
    assert "https://app.test/reset-password?token=t" in message.get_content()


def test_smtp_uses_starttls_and_login_when_configured() -> None:
    SmtpMailer(
        "smtp", 587, "s@x.test", starttls=True, username="u", password="p"
    ).send_password_reset(Email.parse("ana@example.com"), "link", Language.EN_US)
    assert FakeSmtp.instances[0].calls == ["starttls", "login"]
