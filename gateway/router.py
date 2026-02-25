from __future__ import annotations
from typing import AsyncIterator
from config.models import ChatCompletionRequest
from auth.store import load_credentials
from providers.deepseek.client import DeepSeekWebClient
from providers.claude.client import ClaudeWebClient
from providers.doubao.client import DoubaoWebClient
from stream.deepseek_parser import parse_deepseek_stream
from stream.claude_parser import parse_claude_stream
from stream.doubao_parser import passthrough_stream


def _detect_provider(model: str) -> str:
    model_lower = model.lower()
    if model_lower.startswith("claude"):
        return "claude"
    if model_lower.startswith("doubao") or "doubao" in model_lower:
        return "doubao"
    return "deepseek"


async def dispatch(req: ChatCompletionRequest) -> AsyncIterator[str]:
    """
    根据 model 字段前缀路由到对应 Provider，
    返回 OpenAI 兼容的 SSE 字符串流。
    """
    provider = _detect_provider(req.model)
    creds = load_credentials(provider)
    if creds is None:
        raise RuntimeError(
            f"No credentials found for provider '{provider}'. "
            f"Run: python -m cli auth --provider {provider}"
        )

    if provider == "deepseek":
        client = DeepSeekWebClient(creds)
        raw = client.stream(req)
        async for chunk in parse_deepseek_stream(raw, req.model):
            yield chunk

    elif provider == "claude":
        client = ClaudeWebClient(creds)
        raw = client.stream(req)
        async for chunk in parse_claude_stream(raw, req.model):
            yield chunk

    elif provider == "doubao":
        client = DoubaoWebClient(creds)
        raw = client.stream(req)
        async for chunk in passthrough_stream(raw):
            yield chunk

    else:
        raise RuntimeError(f"Unknown provider: {provider}")

