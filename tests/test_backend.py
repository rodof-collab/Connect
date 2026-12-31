import pytest
from httpx import ASGITransport, AsyncClient
from pydantic import ValidationError

from connect.core.config import Settings
from connect.main import app


@pytest.mark.parametrize(
    ("raw", "expected"), [("", []), ("1", [1]), ("1, 2", [1, 2]), ("[1,2]", [1, 2])]
)
def test_admin_ids(monkeypatch, raw, expected):
    monkeypatch.setenv("ADMIN_IDS", raw)
    assert Settings(_env_file=None).admin_ids == expected


@pytest.mark.parametrize(
    "raw", ["1,bad", "0", "-1", "1.0", "1,,2", "[true]", "[1.0]", "[-1,0]", '["1"]']
)
def test_invalid_admin(monkeypatch, raw):
    monkeypatch.setenv("ADMIN_IDS", raw)
    with pytest.raises(ValidationError):
        Settings(_env_file=None)


def test_optional_token(monkeypatch):
    monkeypatch.delenv("BOT_TOKEN", raising=False)
    assert not Settings(_env_file=None).bot_token
    cfg = Settings(_env_file=None, bot_token="private-token")
    assert cfg.bot_token == "private-token"
    assert "private-token" not in repr(cfg)
    assert "bot_token" not in cfg.model_dump()


async def test_health():
    async with (
        app.router.lifespan_context(app),
        AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client,
    ):
        response = await client.get("/health")
        assert response.status_code == 200
        assert response.json() == {"status": "ok"}
