import typing

import httpx
from db_retry import Transaction
from modern_di import Group, Scope, providers

from app.resources.db import (
    autocommit_isolation_level,
    choose_sa_engine,
    close_sa_engine,
    close_session,
    create_sa_engine,
    create_session,
    read_engine_url,
)
from app.resources.http import close_http_client, create_http_client
from app.services.captcha import CaptchaVerifier, build_captcha
from app.services.ejabberd import EjabberdClient, HttpEjabberdClient
from app.services.mail import MailSender, build_mail_sender
from app.settings import Settings


class Config(Group):
    settings = providers.Factory(creator=Settings, cache=True)


class Database(Group):
    database_engine = providers.Factory(
        creator=create_sa_engine,
        cache=providers.CacheSettings(finalizer=close_sa_engine),
        bound_type=None,
        kwargs={"settings": Config.settings, "url": Config.settings.derive(lambda s: s.db_dsn_parsed)},
    )
    database_read_engine = providers.Factory(
        creator=create_sa_engine,
        cache=providers.CacheSettings(finalizer=close_sa_engine),
        bound_type=None,
        kwargs={"settings": Config.settings, "url": Config.settings.derive(read_engine_url), "read_only": True},
    )
    dynamic_engine = providers.Factory(
        scope=Scope.REQUEST,
        creator=choose_sa_engine,
        kwargs={"primary_engine": database_engine, "read_engine": database_read_engine},
    )
    session = providers.Factory(
        scope=Scope.REQUEST,
        creator=create_session,
        cache=providers.CacheSettings(finalizer=close_session),
        kwargs={"engine": dynamic_engine},
    )
    transaction = providers.Factory(
        scope=Scope.REQUEST,
        creator=Transaction,
        kwargs={"session": session},
    )
    autocommit_isolation_level = providers.Factory(creator=autocommit_isolation_level, bound_type=None)
    autocommit_transaction = providers.Factory(
        scope=Scope.REQUEST,
        creator=Transaction,
        bound_type=None,
        kwargs={"session": session, "isolation_level": autocommit_isolation_level},
    )


class Integrations(Group):
    http_client = providers.Factory(
        creator=create_http_client,
        cache=providers.CacheSettings(finalizer=close_http_client),
        bound_type=httpx.AsyncClient,
        kwargs={"settings": Config.settings},
    )
    captcha = providers.Factory(
        creator=build_captcha,
        cache=True,
        bound_type=CaptchaVerifier,
        kwargs={"settings": Config.settings, "http_client": http_client},
    )
    ejabberd = providers.Factory(
        creator=HttpEjabberdClient,
        cache=True,
        bound_type=EjabberdClient,
        kwargs={"settings": Config.settings, "http_client": http_client},
    )
    mail = providers.Factory(
        creator=build_mail_sender,
        cache=True,
        bound_type=MailSender,
        kwargs={"settings": Config.settings},
    )


ALL_GROUPS: typing.Final[list[type[Group]]] = [Config, Database, Integrations]
