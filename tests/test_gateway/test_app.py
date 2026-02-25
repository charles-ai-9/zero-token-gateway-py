import pytest
from httpx import AsyncClient, ASGITransport
from unittest.mock import patch, AsyncMock
from gateway.app import app


@pytest.fixture
def auth_headers():
    return {"Authorization": "Bearer change-me-please"}


@pytest.mark.asyncio
async def test_health():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        resp = await client.get("/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"


@pytest.mark.asyncio
async def test_list_models(auth_headers):
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        resp = await client.get("/v1/models", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert data["object"] == "list"
    assert len(data["data"]) > 0


@pytest.mark.asyncio
async def test_unauthorized():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        resp = await client.get("/v1/models", headers={"Authorization": "Bearer wrong-token"})
    assert resp.status_code == 401


@pytest.mark.asyncio
async def test_chat_completions_stream(auth_headers):
    async def fake_dispatch(req):
        yield 'data: {"id":"test","choices":[{"delta":{"content":"Hello"},"finish_reason":null}]}\n\n'
        yield "data: [DONE]\n\n"

    with patch("gateway.app.dispatch", side_effect=fake_dispatch):
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            resp = await client.post(
                "/v1/chat/completions",
                headers=auth_headers,
                json={
                    "model": "deepseek-chat",
                    "messages": [{"role": "user", "content": "Hi"}],
                    "stream": True,
                },
            )
    assert resp.status_code == 200
    assert "text/event-stream" in resp.headers["content-type"]

