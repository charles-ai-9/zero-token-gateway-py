from __future__ import annotations
from typing import AsyncIterator
import httpx
from config.models import ChatCompletionRequest, ProviderCredentials
from config.settings import settings

DOUBAO_PROXY_URL = "http://127.0.0.1:8000/v1/chat/completions"


class DoubaoWebClient:
    """
    豆包通过本地 doubao-free-api 代理转发（Docker 部署），
    本客户端直接调用本地代理的 OpenAI 兼容接口。
    """

    def __init__(self, creds: ProviderCredentials) -> None:
        self._creds = creds

    def _headers(self) -> dict[str, str]:
        return {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self._creds.session_id}",
        }

    async def stream(self, req: ChatCompletionRequest) -> AsyncIterator[bytes]:
        payload = {
            "model": req.model,
            "messages": [m.model_dump() for m in req.messages],
            "stream": True,
            "temperature": req.temperature,
        }
        if req.max_tokens:
            payload["max_tokens"] = req.max_tokens

        async with httpx.AsyncClient(timeout=120) as client:
            async with client.stream("POST", DOUBAO_PROXY_URL, headers=self._headers(), json=payload) as resp:
                resp.raise_for_status()
                async for chunk in resp.aiter_bytes():
                    yield chunk

