import asyncio
from unittest.mock import patch

import httpx
from sqlalchemy.exc import SQLAlchemyError

from app.core.config import settings
from app.main import app


# 直接调用 ASGI 应用，接口测试不用启动本地端口。
def request(method, path, **kwargs):
    async def run():
        async with httpx.AsyncClient(
            transport=httpx.ASGITransport(app=app), base_url="http://test"
        ) as client:
            return await client.request(method, path, **kwargs)

    return asyncio.run(run())


def test_health():
    with patch("app.api.health.engine") as engine:
        assert request("GET", "/health/live").status_code == 200
        engine.connect.assert_not_called()
        assert request("GET", "/health/db").status_code == 200
        engine.connect.side_effect = SQLAlchemyError("private")
        response = request("GET", "/health/db")
        assert response.status_code == 503
        assert "private" not in response.text


def test_invalid_request(monkeypatch):
    monkeypatch.setattr(settings, "log_request_body", False)
    response = request(
        "POST",
        "/api/v1/documents/upload",
        json={"content": "private"},
        headers={"X-Request-ID": "trace-1"},
    )
    assert response.headers["X-Request-ID"] == "trace-1"
    assert response.json()["code"] == 20002
    assert "private" not in response.text
