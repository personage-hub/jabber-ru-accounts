import typing

import httpx

from app.settings import Settings


DUMMY_REJECTED_TOKEN: typing.Final = "fail"


class CaptchaVerifier(typing.Protocol):
    async def verify(self, token: str, remote_ip: str | None = None) -> bool: ...


class DummyCaptcha:
    async def verify(self, token: str, remote_ip: str | None = None) -> bool:  # noqa: ARG002
        return bool(token) and token != DUMMY_REJECTED_TOKEN


class SiteverifyCaptcha:
    def __init__(self, *, verify_url: str, secret: str, http_client: httpx.AsyncClient) -> None:
        self._verify_url = verify_url
        self._secret = secret
        self._http_client = http_client

    async def verify(self, token: str, remote_ip: str | None = None) -> bool:
        if not token:
            return False
        data: typing.Final = {"secret": self._secret, "response": token}
        if remote_ip:
            data["remoteip"] = remote_ip
        response: typing.Final = await self._http_client.post(self._verify_url, data=data)
        response.raise_for_status()
        return bool(response.json().get("success"))


VERIFY_URLS: typing.Final = {
    "hcaptcha": "https://api.hcaptcha.com/siteverify",
    "turnstile": "https://challenges.cloudflare.com/turnstile/v0/siteverify",
}


def build_captcha(*, settings: Settings, http_client: httpx.AsyncClient) -> CaptchaVerifier:
    if settings.captcha_provider == "dummy":
        return DummyCaptcha()
    return SiteverifyCaptcha(
        verify_url=VERIFY_URLS[settings.captcha_provider],
        secret=settings.captcha_secret_key.get_secret_value(),
        http_client=http_client,
    )
