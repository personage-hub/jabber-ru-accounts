import typing

import httpx
from litestar import status_codes

from app.settings import Settings


COMMAND_SUCCEEDED: typing.Final = 0


class EjabberdError(Exception):
    pass


class EjabberdClient(typing.Protocol):
    async def register(self, user: str, password: str) -> None: ...
    async def check_account(self, user: str) -> bool: ...
    async def check_password(self, user: str, password: str) -> bool: ...
    async def change_password(self, user: str, new_password: str) -> None: ...
    async def unregister(self, user: str) -> None: ...


class HttpEjabberdClient:
    def __init__(self, *, settings: Settings, http_client: httpx.AsyncClient) -> None:
        self._api_url = settings.ejabberd_api_url.rstrip("/")
        self._host = settings.ejabberd_host
        self._auth = (settings.ejabberd_admin_jid, settings.ejabberd_admin_password.get_secret_value())
        self._http_client = http_client

    async def _call(self, command: str, payload: dict[str, str]) -> object:
        try:
            response: typing.Final = await self._http_client.post(
                f"{self._api_url}/{command}", json=payload, auth=self._auth
            )
        except httpx.HTTPError as exc:
            msg = f"{command}: {exc}"
            raise EjabberdError(msg) from exc
        if response.status_code != status_codes.HTTP_200_OK:
            msg = f"{command}: HTTP {response.status_code} {response.text[:200]}"
            raise EjabberdError(msg)
        return response.json()

    async def register(self, user: str, password: str) -> None:
        await self._call("register", {"user": user, "host": self._host, "password": password})

    async def check_account(self, user: str) -> bool:
        return await self._call("check_account", {"user": user, "host": self._host}) == COMMAND_SUCCEEDED

    async def check_password(self, user: str, password: str) -> bool:
        return (
            await self._call("check_password", {"user": user, "host": self._host, "password": password})
            == COMMAND_SUCCEEDED
        )

    async def change_password(self, user: str, new_password: str) -> None:
        await self._call("change_password", {"user": user, "host": self._host, "newpass": new_password})

    async def unregister(self, user: str) -> None:
        await self._call("unregister", {"user": user, "host": self._host})


class FakeEjabberdClient:
    def __init__(self) -> None:
        self.accounts: dict[str, str] = {}

    async def register(self, user: str, password: str) -> None:
        if user in self.accounts:
            msg = f"register: user {user} already exists"
            raise EjabberdError(msg)
        self.accounts[user] = password

    async def check_account(self, user: str) -> bool:
        return user in self.accounts

    async def check_password(self, user: str, password: str) -> bool:
        return self.accounts.get(user) == password

    async def change_password(self, user: str, new_password: str) -> None:
        if user not in self.accounts:
            msg = f"change_password: no user {user}"
            raise EjabberdError(msg)
        self.accounts[user] = new_password

    async def unregister(self, user: str) -> None:
        self.accounts.pop(user, None)
