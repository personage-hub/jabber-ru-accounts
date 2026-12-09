import typing

import litestar
import pydantic
from litestar.di import NamedDependency

from app.settings import Settings


class CaptchaConfig(pydantic.BaseModel):
    provider: str
    site_key: str


class PublicConfig(pydantic.BaseModel):
    captcha: CaptchaConfig
    xmpp_host: str


@litestar.get("/config/")
async def get_public_config(settings: NamedDependency[Settings]) -> PublicConfig:
    return PublicConfig(
        captcha=CaptchaConfig(provider=settings.captcha_provider, site_key=settings.captcha_site_key),
        xmpp_host=settings.ejabberd_host,
    )


ROUTER: typing.Final = litestar.Router(path="/api", route_handlers=[get_public_config])
