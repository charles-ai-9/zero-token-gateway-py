import pytest
import json
import asyncio
from unittest.mock import AsyncMock, patch, MagicMock
from config.models import ChatCompletionRequest, ChatMessage, ProviderCredentials
from providers.deepseek.client import DeepSeekWebClient
from providers.claude.client import ClaudeWebClient
from providers.doubao.client import DoubaoWebClient


@pytest.fixture
def deepseek_creds():
    return ProviderCredentials(
        cookie="sessionid=abc123",
        bearer="test-bearer-token",
        user_agent="Mozilla/5.0",
        captured_at=1700000000,
    )


@pytest.fixture
def claude_creds():
    return ProviderCredentials(
        cookie="cf_clearance=xyz; sessionKey=test",
        user_agent="Mozilla/5.0",
        captured_at=1700000000,
        extra={"device_id": "test-device-id"},
    )


@pytest.fixture
def doubao_creds():
    return ProviderCredentials(
        session_id="doubao-session-abc",
        captured_at=1700000000,
    )


@pytest.fixture
def sample_request():
    return ChatCompletionRequest(
        model="deepseek-chat",
        messages=[ChatMessage(role="user", content="Hello")],
        stream=True,
    )


@pytest.mark.asyncio
async def test_deepseek_stream(deepseek_creds, sample_request):
    client = DeepSeekWebClient(deepseek_creds)

    async def fake_stream(*args, **kwargs):
        yield b'data: {"choices":[{"delta":{"content":"Hi"},"finish_reason":null}]}\n\n'
        yield b'data: [DONE]\n\n'

    with patch("httpx.AsyncClient") as mock_client_cls:
        mock_resp = MagicMock()
        mock_resp.__aenter__ = AsyncMock(return_value=mock_resp)
        mock_resp.__aexit__ = AsyncMock(return_value=False)
        mock_resp.raise_for_status = MagicMock()
        mock_resp.aiter_bytes = fake_stream

        mock_client = MagicMock()
        mock_client.__aenter__ = AsyncMock(return_value=mock_client)
        mock_client.__aexit__ = AsyncMock(return_value=False)
        mock_client.stream = MagicMock(return_value=mock_resp)
        mock_client_cls.return_value = mock_client

        chunks = []
        async for chunk in client.stream(sample_request):
            chunks.append(chunk)

    assert len(chunks) > 0


def test_deepseek_model_resolution(deepseek_creds):
    client = DeepSeekWebClient(deepseek_creds)
    assert client._resolve_model("deepseek-chat") == "deepseek_chat"
    assert client._resolve_model("deepseek-reasoner") == "deepseek_reasoner"
    assert client._resolve_model("deepseek-v3") == "deepseek_chat"
    assert client._resolve_model("unknown-model") == "deepseek_chat"


def test_claude_model_resolution(claude_creds):
    client = ClaudeWebClient(claude_creds)
    assert client._resolve_model("claude-3-5-sonnet-20241022") == "claude-sonnet-4-6"
    assert client._resolve_model("claude-3-opus-20240229") == "claude-opus-4-6"
    assert client._resolve_model("claude-3-haiku-20240307") == "claude-haiku-4-6"
    assert client._resolve_model("unknown") == "claude-sonnet-4-6"

