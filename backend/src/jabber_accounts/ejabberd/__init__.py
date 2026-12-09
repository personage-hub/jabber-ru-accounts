"""Клиент HTTP API ejabberd (https://docs.ejabberd.im/developer/ejabberd-api/admin-api/)."""

from typing import Protocol

import httpx

from jabber_accounts.config import EjabberdSettings


class EjabberdError(Exception):
    """ejabberd ответил ошибкой или недоступен."""


class EjabberdClient(Protocol):
    async def register(self, user: str, password: str) -> None: ...
    async def check_account(self, user: str) -> bool: ...
    async def check_password(self, user: str, password: str) -> bool: ...
    async def change_password(self, user: str, new_password: str) -> None: ...
    async def unregister(self, user: str) -> None: ...


class HttpEjabberdClient:
    """Ходит в API от имени служебного аккаунта из конфига (basic auth)."""

    def __init__(self, settings: EjabberdSettings, http: httpx.AsyncClient) -> None:
        self._settings = settings
        self._http = http
        self._auth = (settings.admin_jid, settings.admin_password.get_secret_value())

    async def _call(self, command: str, payload: dict[str, str]) -> object:
        url = f"{self._settings.api_url.rstrip('/')}/{command}"
        try:
            response = await self._http.post(
                url, json=payload, auth=self._auth, timeout=self._settings.timeout_seconds
            )
        except httpx.HTTPError as exc:
            raise EjabberdError(f"{command}: {exc}") from exc
        if response.status_code != 200:
            raise EjabberdError(f"{command}: HTTP {response.status_code} {response.text[:200]}")
        return response.json()

    async def register(self, user: str, password: str) -> None:
        await self._call(
            "register", {"user": user, "host": self._settings.host, "password": password}
        )

    async def check_account(self, user: str) -> bool:
        # check_account возвращает 0, если аккаунт существует.
        return await self._call("check_account", {"user": user, "host": self._settings.host}) == 0

    async def check_password(self, user: str, password: str) -> bool:
        result = await self._call(
            "check_password", {"user": user, "host": self._settings.host, "password": password}
        )
        return result == 0

    async def change_password(self, user: str, new_password: str) -> None:
        await self._call(
            "change_password",
            {"user": user, "host": self._settings.host, "newpass": new_password},
        )

    async def unregister(self, user: str) -> None:
        await self._call("unregister", {"user": user, "host": self._settings.host})


class FakeEjabberdClient:
    """Аккаунты в памяти. Для тестов и локальной разработки без ejabberd."""

    def __init__(self) -> None:
        self.accounts: dict[str, str] = {}

    async def register(self, user: str, password: str) -> None:
        if user in self.accounts:
            raise EjabberdError(f"register: user {user} already exists")
        self.accounts[user] = password

    async def check_account(self, user: str) -> bool:
        return user in self.accounts

    async def check_password(self, user: str, password: str) -> bool:
        return self.accounts.get(user) == password

    async def change_password(self, user: str, new_password: str) -> None:
        if user not in self.accounts:
            raise EjabberdError(f"change_password: no user {user}")
        self.accounts[user] = new_password

    async def unregister(self, user: str) -> None:
        self.accounts.pop(user, None)
