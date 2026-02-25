from __future__ import annotations
from typing import AsyncIterator


async def passthrough_stream(raw_stream: AsyncIterator[bytes]) -> AsyncIterator[str]:
    """豆包代理已返回 OpenAI 兼容格式，直接透传"""
    async for chunk in raw_stream:
        yield chunk.decode("utf-8", errors="ignore")

