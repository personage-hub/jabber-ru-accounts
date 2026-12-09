"""Точка сборки приложения Litestar."""

from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

import httpx
from litestar import Litestar
from litestar.exceptions import HTTPException

from jabber_accounts.api.system import SystemController
from jabber_accounts.config import Settings, get_settings
from jabber_accounts.db import sqlalchemy_plugin
from jabber_accounts.errors import http_exception_handler, unhandled_exception_handler
from jabber_accounts.logging import logging_config
from jabber_accounts.services import Services, build_services, dependencies


def create_app(settings: Settings | None = None, services: Services | None = None) -> Litestar:
    settings = settings or get_settings()
    http = httpx.AsyncClient()
    services = services or build_services(settings, http)

    @asynccontextmanager
    async def lifespan(_: Litestar) -> AsyncGenerator[None, None]:
        try:
            yield
        finally:
            await http.aclose()

    return Litestar(
        route_handlers=[SystemController],
        dependencies=dependencies(services),
        plugins=[sqlalchemy_plugin(settings.database_url)],
        exception_handlers={
            HTTPException: http_exception_handler,
            Exception: unhandled_exception_handler,
        },
        logging_config=logging_config(settings.debug),
        lifespan=[lifespan],
        debug=settings.debug,
    )


def app() -> Litestar:
    """Фабрика для `litestar --app jabber_accounts.app:app run`."""
    return create_app()
