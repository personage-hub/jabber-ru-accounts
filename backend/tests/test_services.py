import httpx
import pytest

from jabber_accounts.captcha import DummyCaptcha, SiteverifyCaptcha, build_captcha
from jabber_accounts.config import CaptchaSettings, EjabberdSettings
from jabber_accounts.ejabberd import EjabberdError, FakeEjabberdClient, HttpEjabberdClient


async def test_dummy_captcha() -> None:
    captcha = DummyCaptcha()
    assert await captcha.verify("anything")
    assert not await captcha.verify("")
    assert not await captcha.verify("fail")


def test_build_captcha_picks_provider_from_config() -> None:
    http = httpx.AsyncClient()
    assert isinstance(build_captcha(CaptchaSettings(provider="dummy"), http), DummyCaptcha)
    assert isinstance(build_captcha(CaptchaSettings(provider="hcaptcha"), http), SiteverifyCaptcha)


async def test_siteverify_captcha_sends_secret_and_token() -> None:
    seen: dict[str, str] = {}

    def handler(request: httpx.Request) -> httpx.Response:
        seen.update(dict(httpx.QueryParams(request.content.decode())))
        return httpx.Response(200, json={"success": True})

    async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as http:
        captcha = SiteverifyCaptcha("https://captcha.test/siteverify", "s3cret", http)
        assert await captcha.verify("tok", "1.2.3.4")
    assert seen == {"secret": "s3cret", "response": "tok", "remoteip": "1.2.3.4"}


async def test_http_ejabberd_register_calls_api() -> None:
    calls: list[tuple[str, bytes]] = []

    def handler(request: httpx.Request) -> httpx.Response:
        calls.append((request.url.path, request.content))
        return httpx.Response(200, json=0)

    settings = EjabberdSettings(api_url="http://xmpp.test/api", host="jabber.test")
    async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as http:
        client = HttpEjabberdClient(settings, http)
        await client.register("alice", "pw")
        assert await client.check_account("alice")
    assert calls[0][0] == "/api/register"
    assert b'"host":"jabber.test"' in calls[0][1].replace(b" ", b"")


async def test_http_ejabberd_error_is_wrapped() -> None:
    def handler(_: httpx.Request) -> httpx.Response:
        return httpx.Response(409, text="conflict")

    async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as http:
        client = HttpEjabberdClient(EjabberdSettings(), http)
        with pytest.raises(EjabberdError):
            await client.register("alice", "pw")


async def test_fake_ejabberd_roundtrip() -> None:
    client = FakeEjabberdClient()
    await client.register("bob", "one")
    assert await client.check_password("bob", "one")
    await client.change_password("bob", "two")
    assert not await client.check_password("bob", "one")
    await client.unregister("bob")
    assert not await client.check_account("bob")
