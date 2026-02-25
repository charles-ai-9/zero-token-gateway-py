from __future__ import annotations
import json
import uuid
from typing import AsyncIterator
from playwright.async_api import BrowserContext
from config.models import ChatCompletionRequest, ProviderCredentials
from browser.chrome import ChromeManager

API_BASE = "https://claude.ai/api"

MODEL_MAP = {
    "claude-3-5-sonnet-20241022": "claude-sonnet-4-6",
    "claude-3-5-sonnet": "claude-sonnet-4-6",
    "claude-3-opus-20240229": "claude-opus-4-6",
    "claude-3-opus": "claude-opus-4-6",
    "claude-3-haiku-20240307": "claude-haiku-4-6",
    "claude-3-haiku": "claude-haiku-4-6",
}


class ClaudeWebClient:
    """
    通过 CDP 连接已登录的 Chrome，在浏览器上下文中执行 fetch，
    利用真实浏览器 TLS 指纹绕过 Cloudflare 检测。
    """

    def __init__(self, creds: ProviderCredentials) -> None:
        self._creds = creds
        self._context: BrowserContext | None = None

    async def _ensure_context(self) -> BrowserContext:
        if self._context is None:
            _, context = await ChromeManager.connect_cdp()
            self._context = context
        return self._context

    def _resolve_model(self, model: str) -> str:
        for key, val in MODEL_MAP.items():
            if key in model:
                return val
        return "claude-sonnet-4-6"

    async def _create_conversation(self, page) -> str:
        conversation_id = str(uuid.uuid4())
        result = await page.evaluate(
            """async ({ url, conversationId }) => {
                const resp = await fetch(url, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ uuid: conversationId, name: '' })
                });
                return resp.ok ? conversationId : null;
            }""",
            {"url": f"{API_BASE}/organizations/me/chat_conversations", "conversationId": conversation_id},
        )
        if result is None:
            raise RuntimeError("Failed to create Claude conversation")
        return conversation_id

    async def stream(self, req: ChatCompletionRequest) -> AsyncIterator[bytes]:
        context = await self._ensure_context()
        page = await ChromeManager.find_page_by_url(context, "claude.ai")
        if page is None:
            raise RuntimeError("No claude.ai tab found in debug Chrome")

        model_id = self._resolve_model(req.model)
        device_id = self._creds.extra.get("device_id", str(uuid.uuid4()))
        conversation_id = await self._create_conversation(page)

        messages = [m.model_dump() for m in req.messages]
        prompt = messages[-1]["content"] if messages else ""

        payload = {
            "prompt": prompt,
            "model": model_id,
            "timezone": "Asia/Shanghai",
            "attachments": [],
            "files": [],
        }

        raw_chunks: list[str] = await page.evaluate(
            """async ({ url, body, deviceId }) => {
                const chunks = [];
                const resp = await fetch(url, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                        'Accept': 'text/event-stream',
                        'anthropic-client-platform': 'web_claude_ai',
                        'anthropic-device-id': deviceId,
                    },
                    body: JSON.stringify(body)
                });
                const reader = resp.body.getReader();
                const decoder = new TextDecoder();
                while (true) {
                    const { done, value } = await reader.read();
                    if (done) break;
                    chunks.push(decoder.decode(value));
                }
                return chunks;
            }""",
            {"url": f"{API_BASE}/organizations/me/chat_conversations/{conversation_id}/completion",
             "body": payload,
             "deviceId": device_id},
        )

        for chunk in raw_chunks:
            yield chunk.encode("utf-8")

