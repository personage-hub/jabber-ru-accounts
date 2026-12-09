import typing

import pydantic
import pydantic_settings
from granian.log import LogLevels, log_levels_map
from lite_bootstrap import LitestarConfig
from sqlalchemy.engine.url import URL, make_url


CaptchaProvider = typing.Literal["dummy", "hcaptcha", "turnstile"]


class Settings(pydantic_settings.BaseSettings):
    service_name: str = "jabber-ru-accounts"
    service_version: str = "1.0.0"
    service_environment: str = "local"
    service_debug: bool = False
    log_level: typing.Annotated[LogLevels, pydantic.BeforeValidator(str.lower)] = LogLevels.info

    db_dsn: str = "postgresql+asyncpg://postgres:password@db/postgres"
    db_replica_dsn: str = ""
    db_pool_size: pydantic.PositiveInt = 5
    db_max_overflow: pydantic.NonNegativeInt = 0
    db_pool_pre_ping: bool = False
    db_pool_timeout: float = 5
    db_pool_recycle: int = -1

    app_host: str = "0.0.0.0"  # noqa: S104
    app_port: int = 8000
    app_workers: int = 1

    opentelemetry_endpoint: str = ""
    sentry_dsn: str = ""
    logging_buffer_capacity: int = 0
    swagger_offline_docs: bool = True

    cors_allowed_origins: list[str] = ["http://localhost:5173"]
    cors_allowed_methods: list[str] = ["*"]
    cors_allowed_headers: list[str] = ["*"]
    cors_exposed_headers: list[str] = []

    request_max_body_size: int = 1024 * 1024

    public_url: str = "http://localhost:5173"

    ejabberd_api_url: str = "http://localhost:5281/api"
    ejabberd_admin_jid: str = "admin@localhost"
    ejabberd_admin_password: pydantic.SecretStr = pydantic.SecretStr("")
    ejabberd_host: str = "jabber.ru"
    ejabberd_timeout: float = 10

    mail_backend: typing.Literal["smtp", "memory"] = "smtp"
    mail_sender: str = "noreply@jabber.ru"
    mail_admin_address: str = "admin@jabber.ru"
    smtp_host: str = "localhost"
    smtp_port: int = 25
    smtp_user: str = ""
    smtp_password: pydantic.SecretStr = pydantic.SecretStr("")
    smtp_starttls: bool = False

    captcha_provider: CaptchaProvider = "dummy"
    captcha_site_key: str = ""
    captcha_secret_key: pydantic.SecretStr = pydantic.SecretStr("")

    @property
    def db_dsn_parsed(self) -> URL:
        return make_url(self.db_dsn)

    @property
    def api_bootstrapper_config(self) -> LitestarConfig:
        return LitestarConfig(
            service_name=self.service_name,
            service_version=self.service_version,
            service_environment=self.service_environment,
            service_debug=self.service_debug,
            opentelemetry_endpoint=self.opentelemetry_endpoint,
            opentelemetry_exclude_spans=["receive", "send"],
            sentry_dsn=self.sentry_dsn,
            cors_allowed_origins=self.cors_allowed_origins,
            cors_allowed_methods=self.cors_allowed_methods,
            cors_allowed_headers=self.cors_allowed_headers,
            cors_exposed_headers=self.cors_exposed_headers,
            logging_log_level=log_levels_map[self.log_level],
            logging_buffer_capacity=self.logging_buffer_capacity,
            swagger_offline_docs=self.swagger_offline_docs,
        )


settings = Settings()
