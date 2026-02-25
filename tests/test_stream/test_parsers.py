import pytest
import asyncio
from stream.deepseek_parser import parse_deepseek_stream
from stream.claude_parser import parse_claude_stream
from stream.doubao_parser import passthrough_stream


async def _bytes_to_async(data: list[bytes]):
    for chunk in data:
        yield chunk


@pytest.mark.asyncio
async def test_deepseek_parser_basic():
    raw = [
        b'data: {"choices":[{"delta":{"content":"Hello "},"finish_reason":null}]}\n\n',
        b'data: {"choices":[{"delta":{"content":"world"},"finish_reason":"stop"}]}\n\n',
        b"data: [DONE]\n\n",
    ]
    chunks = []
    async for chunk in parse_deepseek_stream(_bytes_to_async(raw), "deepseek-chat"):
        chunks.append(chunk)

    assert any("Hello" in c for c in chunks)
    assert any("[DONE]" in c for c in chunks)


@pytest.mark.asyncio
async def test_deepseek_parser_skips_empty():
    raw = [b"\n\n", b"data: \n\n", b"data: [DONE]\n\n"]
    chunks = []
    async for chunk in parse_deepseek_stream(_bytes_to_async(raw), "deepseek-chat"):
        chunks.append(chunk)
    assert chunks == ["data: [DONE]\n\n"]


@pytest.mark.asyncio
async def test_claude_parser_basic():
    raw = [
        b"event: content_block_delta\ndata: {\"delta\":{\"type\":\"text_delta\",\"text\":\"Hi\"}}\n\n",
        b"event: message_stop\ndata: {}\n\n",
    ]
    chunks = []
    async for chunk in parse_claude_stream(_bytes_to_async(raw), "claude-3-5-sonnet-20241022"):
        chunks.append(chunk)

    assert any("Hi" in c for c in chunks)
    assert any("[DONE]" in c for c in chunks)


@pytest.mark.asyncio
async def test_passthrough_stream():
    raw = [b"data: hello\n\n", b"data: [DONE]\n\n"]
    chunks = []
    async for chunk in passthrough_stream(_bytes_to_async(raw)):
        chunks.append(chunk)
    assert chunks == ["data: hello\n\n", "data: [DONE]\n\n"]

