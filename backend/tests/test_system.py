from litestar import Litestar, get
from litestar.testing import TestClient

from jabber_accounts.errors import GENERIC_MESSAGE


def test_health(client: TestClient[Litestar]) -> None:
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json() == {"ok": True}


def test_public_config_exposes_captcha_provider(client: TestClient[Litestar]) -> None:
    body = client.get("/api/config").json()
    assert body["captcha"]["provider"] == "dummy"
    assert "secret_key" not in body["captcha"]


def test_unknown_route_returns_json(client: TestClient[Litestar]) -> None:
    response = client.get("/api/nope")
    assert response.status_code == 404
    assert response.json()["ok"] is False


def test_crash_returns_friendly_message(app: Litestar) -> None:
    @get("/api/boom")
    async def boom() -> None:
        raise RuntimeError("database exploded")

    app.register(boom)
    with TestClient(app=app, raise_server_exceptions=False) as client:
        response = client.get("/api/boom")
    assert response.status_code == 500
    body = response.json()
    assert body["error"] == GENERIC_MESSAGE
    assert "exploded" not in response.text
    assert body["incident_id"]
