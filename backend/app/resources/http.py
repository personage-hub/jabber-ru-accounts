import httpx

from app.settings import Settings


def create_http_client(settings: Settings) -> httpx.AsyncClient:
    return httpx.AsyncClient(timeout=settings.ejabberd_timeout)


async def close_http_client(client: httpx.AsyncClient) -> None:
    await client.aclose()
