"""E-mail adapter. E-mail addresses and links are never logged (SEC-13)."""

import smtplib
from email.message import EmailMessage

from app.identity.domain.email import Email
from app.shared.domain.language import Language

_TEMPLATES = {
    Language.EN_US: (
        "Finance Admin: reset your password",
        "Use this link within 30 minutes to choose a new password:\n\n{link}\n\n"
        "If you did not ask for it, ignore this e-mail.",
    ),
    Language.PT_BR: (
        "Finance Admin: redefina sua senha",
        "Use este link em até 30 minutos para escolher uma nova senha:\n\n{link}\n\n"
        "Se você não pediu, ignore este e-mail.",
    ),
}


class SmtpMailer:
    def __init__(
        self,
        host: str,
        port: int,
        sender: str,
        *,
        starttls: bool = False,
        username: str | None = None,
        password: str | None = None,
    ) -> None:
        self._host, self._port, self._sender = host, port, sender
        self._starttls, self._username, self._password = starttls, username, password

    def send_password_reset(self, to: Email, link: str, language: Language) -> None:
        subject, body = _TEMPLATES[language]
        message = EmailMessage()
        message["From"] = self._sender
        message["To"] = to.value
        message["Subject"] = subject
        message.set_content(body.format(link=link))
        with smtplib.SMTP(self._host, self._port, timeout=5) as smtp:
            if self._starttls:
                smtp.starttls()
            if self._username and self._password:
                smtp.login(self._username, self._password)
            smtp.send_message(message)
