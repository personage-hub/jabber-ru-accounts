from collections.abc import Iterator

import pytest
from litestar import Litestar
from litestar.testing import TestClient

from jabber_accounts.app import create_app
from jabber_accounts.captcha import DummyCaptcha
from jabber_accounts.config import Settings
from jabber_accounts.ejabberd import FakeEjabberdClient
from jabber_accounts.mail import InMemoryMailSender
from jabber_accounts.services import Services


@pytest.fixture
def settings() -> Settings:
    return Settings(database_url="sqlite+aiosqlite:///:memory:")


@pytest.fixture
def services() -> Services:
    return Services(
        captcha=DummyCaptcha(), ejabberd=FakeEjabberdClient(), mail=InMemoryMailSender()
    )


@pytest.fixture
def app(settings: Settings, services: Services) -> Litestar:
    return create_app(settings, services)


@pytest.fixture
def client(app: Litestar) -> Iterator[TestClient[Litestar]]:
    with TestClient(app=app) as test_client:
        yield test_client
