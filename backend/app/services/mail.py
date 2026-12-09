import dataclasses
import typing
from email.message import EmailMessage

import aiosmtplib

from app.settings import Settings


class MailSender(typing.Protocol):
    async def send(self, to: str, subject: str, body: str) -> None: ...


class SmtpMailSender:
    def __init__(self, *, settings: Settings) -> None:
        self._settings = settings

    def build_message(self, to: str, subject: str, body: str) -> EmailMessage:
        message: typing.Final = EmailMessage()
        message["From"] = self._settings.mail_sender
        message["To"] = to
        message["Subject"] = subject
        message.set_content(body)
        return message

    async def send(self, to: str, subject: str, body: str) -> None:
        await aiosmtplib.send(
            self.build_message(to, subject, body),
            hostname=self._settings.smtp_host,
            port=self._settings.smtp_port,
            username=self._settings.smtp_user or None,
            password=self._settings.smtp_password.get_secret_value() or None,
            start_tls=self._settings.smtp_starttls,
        )


@dataclasses.dataclass(frozen=True, slots=True)
class SentMail:
    to: str
    subject: str
    body: str


@dataclasses.dataclass(slots=True)
class InMemoryMailSender:
    outbox: list[SentMail] = dataclasses.field(default_factory=list)

    async def send(self, to: str, subject: str, body: str) -> None:
        self.outbox.append(SentMail(to, subject, body))


def build_mail_sender(*, settings: Settings) -> MailSender:
    if settings.mail_backend == "memory":
        return InMemoryMailSender()
    return SmtpMailSender(settings=settings)
