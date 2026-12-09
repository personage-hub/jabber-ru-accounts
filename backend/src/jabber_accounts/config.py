"""Конфигурация. Все значения берутся из переменных окружения с префиксом JA_."""

from functools import lru_cache
from typing import Literal

from pydantic import BaseModel, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class EjabberdSettings(BaseModel):
    api_url: str = "http://localhost:5281/api"
    # Служебный аккаунт, от имени которого сайт ходит в API ejabberd.
    admin_jid: str = "admin@localhost"
    admin_password: SecretStr = SecretStr("")
    host: str = "jabber.ru"
    timeout_seconds: float = 10.0


class MailSettings(BaseModel):
    backend: Literal["smtp", "memory"] = "smtp"
    smtp_host: str = "localhost"
    smtp_port: int = 25
    smtp_user: str | None = None
    smtp_password: SecretStr | None = None
    smtp_starttls: bool = False
    sender: str = "noreply@jabber.ru"
    admin_address: str = "admin@jabber.ru"


class CaptchaSettings(BaseModel):
    # Провайдер выбирается конфигом, код от него не зависит.
    provider: Literal["dummy", "hcaptcha", "turnstile"] = "dummy"
    site_key: str = ""
    secret_key: SecretStr = SecretStr("")


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="JA_", env_nested_delimiter="__", env_file=".env", extra="ignore"
    )

    debug: bool = False
    database_url: str = "postgresql+asyncpg://jabber:jabber@localhost:5432/jabber_accounts"
    redis_url: str = "redis://localhost:6379/0"
    public_url: str = "https://jabber.ru"

    ejabberd: EjabberdSettings = EjabberdSettings()
    mail: MailSettings = MailSettings()
    captcha: CaptchaSettings = CaptchaSettings()


@lru_cache
def get_settings() -> Settings:
    return Settings()
