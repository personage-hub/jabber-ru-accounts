"""База данных: SQLAlchemy через advanced-alchemy, миграции через Alembic."""

from advanced_alchemy.base import orm_registry
from advanced_alchemy.extensions.litestar import (
    AsyncSessionConfig,
    SQLAlchemyAsyncConfig,
    SQLAlchemyPlugin,
)

# Все модели наследуются от базовых классов advanced_alchemy.base
# и попадают в эту metadata (её же использует Alembic).
metadata = orm_registry.metadata


def sqlalchemy_plugin(database_url: str) -> SQLAlchemyPlugin:
    config = SQLAlchemyAsyncConfig(
        connection_string=database_url,
        session_config=AsyncSessionConfig(expire_on_commit=False),
        create_all=False,
    )
    return SQLAlchemyPlugin(config=config)
