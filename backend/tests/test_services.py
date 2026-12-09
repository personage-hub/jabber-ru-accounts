import typing
import urllib.parse

import httpx
import modern_di
import pytest
from litestar import status_codes

from app import ioc
from app.services.captcha import DummyCaptcha, SiteverifyCaptcha, build_captcha
from app.services.ejabberd import EjabberdError, FakeEjabberdClient, HttpEjabberdClient
from app.services.mail import InMemoryMailSender, SentMail, SmtpMailSender, build_mail_sender
from app.settings import CaptchaProvider, Settings


def mock_http_client(handler: typing.Callable[[httpx.Request], httpx.Response]) -> httpx.AsyncClient:
    return httpx.AsyncClient(transport=httpx.MockTransport(handler))


async def test_dummy_captcha_accepts_any_token_except_fail() -> None:
    captcha: typing.Final = DummyCaptcha()
    assert await captcha.verify("token")
    assert not await captcha.verify("")
    assert not await captcha.verify("fail")


@pytest.mark.parametrize(
    ("provider", "expected_type"),
    [("dummy", DummyCaptcha), ("hcaptcha", SiteverifyCaptcha), ("turnstile", SiteverifyCaptcha)],
)
async def test_build_captcha_follows_settings(provider: CaptchaProvider, expected_type: type) -> None:
    async with httpx.AsyncClient() as http_client:
        captcha = build_captcha(settings=Settings(captcha_provider=provider), http_client=http_client)
    assert isinstance(captcha, expected_type)


async def test_siteverify_captcha_posts_secret_token_and_ip() -> None:
    sent: typing.Final[dict[str, list[str]]] = {}

    def handler(request: httpx.Request) -> httpx.Response:
        sent.update(urllib.parse.parse_qs(request.content.decode()))
        return httpx.Response(status_codes.HTTP_200_OK, json={"success": True})

    async with mock_http_client(handler) as http_client:
        captcha = SiteverifyCaptcha(verify_url="https://captcha.test/", secret="s3cret", http_client=http_client)
        assert await captcha.verify("token", "10.0.0.1")
        assert not await captcha.verify("")
    assert sent == {"secret": ["s3cret"], "response": ["token"], "remoteip": ["10.0.0.1"]}


async def test_siteverify_captcha_without_ip_rejects_failed_check() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert "remoteip" not in request.content.decode()
        return httpx.Response(status_codes.HTTP_200_OK, json={"success": False})

    async with mock_http_client(handler) as http_client:
        captcha = SiteverifyCaptcha(verify_url="https://captcha.test/", secret="s3cret", http_client=http_client)
        assert not await captcha.verify("token")


async def test_http_ejabberd_client_calls_admin_api() -> None:
    calls: typing.Final[list[tuple[str, bytes]]] = []

    def handler(request: httpx.Request) -> httpx.Response:
        calls.append((request.url.path, request.content))
        return httpx.Response(status_codes.HTTP_200_OK, json=0)

    settings: typing.Final = Settings(ejabberd_api_url="http://xmpp.test/api/", ejabberd_host="jabber.test")
    async with mock_http_client(handler) as http_client:
        client = HttpEjabberdClient(settings=settings, http_client=http_client)
        await client.register("alice", "one")
        assert await client.check_account("alice")
        assert await client.check_password("alice", "one")
        await client.change_password("alice", "two")
        await client.unregister("alice")

    assert [path for path, _ in calls] == [
        "/api/register",
        "/api/check_account",
        "/api/check_password",
        "/api/change_password",
        "/api/unregister",
    ]
    assert b'"host":"jabber.test"' in calls[0][1]


@pytest.mark.parametrize(
    "handler",
    [
        lambda _: httpx.Response(status_codes.HTTP_409_CONFLICT, text="conflict"),
        lambda request: (_ for _ in ()).throw(httpx.ConnectError("refused", request=request)),
    ],
)
async def test_http_ejabberd_client_wraps_failures(handler: typing.Callable[[httpx.Request], httpx.Response]) -> None:
    async with mock_http_client(handler) as http_client:
        client = HttpEjabberdClient(settings=Settings(), http_client=http_client)
        with pytest.raises(EjabberdError):
            await client.register("alice", "one")


async def test_fake_ejabberd_client_keeps_accounts_in_memory() -> None:
    client: typing.Final = FakeEjabberdClient()
    await client.register("bob", "one")
    with pytest.raises(EjabberdError):
        await client.register("bob", "again")
    assert await client.check_password("bob", "one")
    await client.change_password("bob", "two")
    assert not await client.check_password("bob", "one")
    await client.unregister("bob")
    assert not await client.check_account("bob")
    with pytest.raises(EjabberdError):
        await client.change_password("bob", "three")


async def test_in_memory_mail_sender_collects_outbox() -> None:
    sender: typing.Final = build_mail_sender(settings=Settings(mail_backend="memory"))
    assert isinstance(sender, InMemoryMailSender)
    await sender.send("user@example.com", "Subject", "Body")
    assert sender.outbox == [SentMail("user@example.com", "Subject", "Body")]


async def test_smtp_mail_sender_sends_built_message(monkeypatch: pytest.MonkeyPatch) -> None:
    sent: typing.Final[list[dict[str, typing.Any]]] = []

    async def fake_send(message: object, **kwargs: object) -> None:
        sent.append({"message": message, **kwargs})

    monkeypatch.setattr("aiosmtplib.send", fake_send)
    settings: typing.Final = Settings(smtp_host="smtp.test", mail_sender="noreply@jabber.test")
    sender: typing.Final = build_mail_sender(settings=settings)
    assert isinstance(sender, SmtpMailSender)

    await sender.send("user@example.com", "Subject", "Body")

    message: typing.Final = sent[0]["message"]
    assert message["From"] == "noreply@jabber.test"
    assert message["To"] == "user@example.com"
    assert sent[0]["hostname"] == "smtp.test"
    assert sent[0]["username"] is None


async def test_container_resolves_integrations() -> None:
    container: typing.Final = modern_di.Container(groups=ioc.ALL_GROUPS)
    try:
        assert isinstance(container.resolve_provider(ioc.Integrations.captcha), DummyCaptcha)
        assert isinstance(container.resolve_provider(ioc.Integrations.ejabberd), HttpEjabberdClient)
        assert container.resolve_provider(ioc.Integrations.mail) is container.resolve_provider(ioc.Integrations.mail)
    finally:
        await container.close_async()
