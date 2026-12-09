"""Служебные эндпоинты: проверка живости и публичная конфигурация для фронтенда."""

from litestar import Controller, get

from jabber_accounts.config import get_settings


class SystemController(Controller):
    path = "/api"
    tags = ["system"]

    @get("/health")
    async def health(self) -> dict[str, bool]:
        return {"ok": True}

    @get("/config")
    async def public_config(self) -> dict[str, object]:
        """То, что фронтенду нужно знать заранее: какой виджет капчи рисовать."""
        settings = get_settings()
        return {
            "captcha": {
                "provider": settings.captcha.provider,
                "site_key": settings.captcha.site_key,
            },
            "xmpp_host": settings.ejabberd.host,
        }
