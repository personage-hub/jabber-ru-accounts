"""Отправка писем. Шаблоны писем появятся вместе с регистрацией."""

from dataclasses import dataclass, field
from email.message import EmailMessage
from typing import Protocol

import aiosmtplib

from jabber_accounts.config import MailSettings


class MailSender(Protocol):
    async def send(self, to: str, subject: str, body: str) -> None: ...


class SmtpMailSender:
    def __init__(self, settings: MailSettings) -> None:
        self._settings = settings

    async def send(self, to: str, subject: str, body: str) -> None:
        message = EmailMessage()
        message["From"] = self._settings.sender
        message["To"] = to
        message["Subject"] = subject
        message.set_content(body)
        password = self._settings.smtp_password
        await aiosmtplib.send(
            message,
            hostname=self._settings.smtp_host,
            port=self._settings.smtp_port,
            username=self._settings.smtp_user,
            password=password.get_secret_value() if password else None,
            start_tls=self._settings.smtp_starttls,
        )


@dataclass
class SentMail:
    to: str
    subject: str
    body: str


@dataclass
class InMemoryMailSender:
    """Складывает письма в список. Для тестов и разработки."""

    outbox: list[SentMail] = field(default_factory=list)

    async def send(self, to: str, subject: str, body: str) -> None:
        self.outbox.append(SentMail(to, subject, body))


def build_mail_sender(settings: MailSettings) -> MailSender:
    if settings.backend == "memory":
        return InMemoryMailSender()
    return SmtpMailSender(settings)
