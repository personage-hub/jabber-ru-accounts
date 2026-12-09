import typing

import litestar
import pytest
from advanced_alchemy.exceptions import DuplicateKeyError, ForeignKeyError, NotFoundError, RepositoryError
from litestar import status_codes
from sqlalchemy import exc as sa_exc

from app.exceptions import UNEXPECTED_ERROR_MESSAGE


if typing.TYPE_CHECKING:
    from httpx import AsyncClient


async def test_health_check(client: AsyncClient) -> None:
    response: typing.Final = await client.get("/health/")
    assert response.status_code == status_codes.HTTP_200_OK


async def test_public_config_exposes_captcha_without_secret(client: AsyncClient) -> None:
    response: typing.Final = await client.get("/api/config/")
    assert response.status_code == status_codes.HTTP_200_OK
    assert response.json() == {"captcha": {"provider": "dummy", "site_key": ""}, "xmpp_host": "jabber.ru"}


async def test_unknown_route_returns_404(client: AsyncClient) -> None:
    response: typing.Final = await client.get("/api/missing/")
    assert response.status_code == status_codes.HTTP_404_NOT_FOUND


async def test_cors_preflight_allows_frontend_origin(client: AsyncClient) -> None:
    response: typing.Final = await client.options(
        "/api/config/",
        headers={"Origin": "http://localhost:5173", "Access-Control-Request-Method": "GET"},
    )
    assert response.headers["access-control-allow-origin"] == "http://localhost:5173"


def register_failing_route(app: litestar.Litestar, exc: Exception) -> None:
    @litestar.get("/api/failing/", sync_to_thread=False)
    def failing() -> None:
        raise exc

    app.register(failing)


async def test_unexpected_error_hides_details(app: litestar.Litestar, client: AsyncClient) -> None:
    register_failing_route(app, RuntimeError("secret stack trace"))
    response: typing.Final = await client.get("/api/failing/")
    assert response.status_code == status_codes.HTTP_500_INTERNAL_SERVER_ERROR
    assert response.json()["detail"] == UNEXPECTED_ERROR_MESSAGE
    assert response.json()["incident_id"]
    assert "secret" not in response.text


@pytest.mark.parametrize(
    ("exc", "status_code"),
    [
        (DuplicateKeyError("duplicate"), status_codes.HTTP_400_BAD_REQUEST),
        (NotFoundError("missing"), status_codes.HTTP_404_NOT_FOUND),
        (ForeignKeyError("missing"), status_codes.HTTP_404_NOT_FOUND),
        (sa_exc.TimeoutError(), status_codes.HTTP_503_SERVICE_UNAVAILABLE),
        (RepositoryError("broken"), status_codes.HTTP_500_INTERNAL_SERVER_ERROR),
    ],
)
async def test_database_errors_map_to_statuses(
    app: litestar.Litestar, client: AsyncClient, exc: Exception, status_code: int
) -> None:
    register_failing_route(app, exc)
    response: typing.Final = await client.get("/api/failing/")
    assert response.status_code == status_code


async def test_repository_error_in_debug_returns_debug_response(
    app: litestar.Litestar, client: AsyncClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(app, "debug", True)
    register_failing_route(app, RepositoryError("broken"))
    response: typing.Final = await client.get("/api/failing/")
    assert response.status_code == status_codes.HTTP_500_INTERNAL_SERVER_ERROR
    assert "broken" in response.text
