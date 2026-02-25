from __future__ import annotations
from typing import AsyncIterator
import httpx
from config.models import ChatCompletionRequest, ProviderCredentials

API_URL = "https://chat.deepseek.com/api/v0/chat/completions"
REFERER = "https://chat.deepseek.com/"

MODEL_MAP = {
    "deepseek-chat": "deepseek_chat",
    "deepseek-reasoner": "deepseek_reasoner",
    "deepseek-v3": "deepseek_chat",
    "deepseek-r1": "deepseek_reasoner",
}


class DeepSeekWebClient:
    def __init__(self, creds: ProviderCredentials) -> None:
        self._creds = creds

    def _headers(self) -> dict[str, str]:
        return {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self._creds.bearer}",
            "Cookie": self._creds.cookie,
            "User-Agent": self._creds.user_agent,
            "Referer": REFERER,
            "Origin": "https://chat.deepseek.com",
        }

    def _resolve_model(self, model: str) -> str:
        for key, val in MODEL_MAP.items():
            if key in model:
                return val
        return "deepseek_chat"

    async def stream(self, req: ChatCompletionRequest) -> AsyncIterator[bytes]:
        payload = {
            "model": self._resolve_model(req.model),
            "messages": [m.model_dump() for m in req.messages],
            "stream": True,
            "temperature": req.temperature,
        }
        if req.max_tokens:
            payload["max_tokens"] = req.max_tokens

        async with httpx.AsyncClient(timeout=120) as client:
            async with client.stream("POST", API_URL, headers=self._headers(), json=payload) as resp:
                resp.raise_for_status()
                async for chunk in resp.aiter_bytes():
                    yield chunk

