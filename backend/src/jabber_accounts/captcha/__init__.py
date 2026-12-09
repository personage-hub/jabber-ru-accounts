"""Капча как подменяемый сервис.

Код сайта знает только про протокол CaptchaVerifier. Какой провайдер реально
используется, решает конфиг (JA_CAPTCHA__PROVIDER) и фабрика build_captcha().
Новый провайдер = новый класс + строка в _PROVIDERS.
"""

from collections.abc import Callable
from typing import Protocol

import httpx

from jabber_accounts.config import CaptchaSettings


class CaptchaVerifier(Protocol):
    """Проверяет токен, который фронтенд получил от виджета капчи."""

    async def verify(self, token: str, remote_ip: str | None = None) -> bool: ...


class DummyCaptcha:
    """Для разработки и тестов: принимает любой непустой токен, кроме "fail"."""

    async def verify(self, token: str, remote_ip: str | None = None) -> bool:
        return bool(token) and token != "fail"  # noqa: S105


class SiteverifyCaptcha:
    """Общая реализация для провайдеров с API siteverify (hCaptcha, Cloudflare Turnstile)."""

    def __init__(self, verify_url: str, secret: str, http: httpx.AsyncClient) -> None:
        self._verify_url = verify_url
        self._secret = secret
        self._http = http

    async def verify(self, token: str, remote_ip: str | None = None) -> bool:
        if not token:
            return False
        data = {"secret": self._secret, "response": token}
        if remote_ip:
            data["remoteip"] = remote_ip
        response = await self._http.post(self._verify_url, data=data)
        response.raise_for_status()
        return bool(response.json().get("success"))


_PROVIDERS: dict[str, Callable[[CaptchaSettings, httpx.AsyncClient], CaptchaVerifier]] = {
    "dummy": lambda _settings, _http: DummyCaptcha(),
    "hcaptcha": lambda s, http: SiteverifyCaptcha(
        "https://api.hcaptcha.com/siteverify", s.secret_key.get_secret_value(), http
    ),
    "turnstile": lambda s, http: SiteverifyCaptcha(
        "https://challenges.cloudflare.com/turnstile/v0/siteverify",
        s.secret_key.get_secret_value(),
        http,
    ),
}


def build_captcha(settings: CaptchaSettings, http: httpx.AsyncClient) -> CaptchaVerifier:
    try:
        factory = _PROVIDERS[settings.provider]
    except KeyError as exc:
        raise ValueError(f"Unknown captcha provider: {settings.provider}") from exc
    return factory(settings, http)
