"""Логи: HTTP-лог и отдельный лог действий (registration, recovery, account, ...)."""

import logging

from litestar.logging.config import LoggingConfig

ACTION_LOGGER = "jabber_accounts.actions"


def logging_config(debug: bool) -> LoggingConfig:
    level = "DEBUG" if debug else "INFO"
    return LoggingConfig(
        root={"level": level, "handlers": ["queue_listener"]},
        formatters={
            "standard": {"format": "%(asctime)s %(levelname)s %(name)s: %(message)s"},
        },
        loggers={
            ACTION_LOGGER: {"level": "INFO", "propagate": True},
        },
        log_exceptions="always",
    )


def action_logger(action: str) -> logging.Logger:
    """Логгер для конкретной функции: action_logger("registration").info(...)."""
    return logging.getLogger(f"{ACTION_LOGGER}.{action}")
