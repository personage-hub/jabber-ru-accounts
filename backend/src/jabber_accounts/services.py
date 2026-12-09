"""Внешние сервисы приложения и их подключение через DI Litestar.

Обработчики получают сервисы как параметры (captcha, ejabberd, mail), а не создают
их сами. В тестах вместо реальных реализаций передаются фейки.
"""

from dataclasses import dataclass

import httpx
from litestar.di import Provide

from jabber_accounts.captcha import CaptchaVerifier, build_captcha
from jabber_accounts.config import Settings
from jabber_accounts.ejabberd import EjabberdClient, HttpEjabberdClient
from jabber_accounts.mail import MailSender, build_mail_sender


@dataclass
class Services:
    captcha: CaptchaVerifier
    ejabberd: EjabberdClient
    mail: MailSender


def build_services(settings: Settings, http: httpx.AsyncClient) -> Services:
    return Services(
        captcha=build_captcha(settings.captcha, http),
        ejabberd=HttpEjabberdClient(settings.ejabberd, http),
        mail=build_mail_sender(settings.mail),
    )


def dependencies(services: Services) -> dict[str, Provide]:
    return {
        "captcha": Provide(lambda: services.captcha, use_cache=True, sync_to_thread=False),
        "ejabberd": Provide(lambda: services.ejabberd, use_cache=True, sync_to_thread=False),
        "mail": Provide(lambda: services.mail, use_cache=True, sync_to_thread=False),
    }
