import typing

import modern_di_litestar
import pytest
from asgi_lifespan import LifespanManager
from httpx import ASGITransport, AsyncClient

from app.application import build_app


if typing.TYPE_CHECKING:
    import litestar
    import modern_di


@pytest.fixture
async def app() -> typing.AsyncIterator[litestar.Litestar]:
    app_ = build_app()
    async with LifespanManager(app_):  # ty: ignore[invalid-argument-type]
        yield app_


@pytest.fixture
async def client(app: litestar.Litestar) -> typing.AsyncIterator[AsyncClient]:
    async with AsyncClient(
        transport=ASGITransport(app=app),  # ty: ignore[invalid-argument-type]
        base_url="http://test",
    ) as client:
        yield client


@pytest.fixture
def di_container(app: litestar.Litestar) -> modern_di.Container:
    return modern_di_litestar.fetch_di_container(app)
