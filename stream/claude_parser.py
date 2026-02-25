from __future__ import annotations
import json
import time
import uuid
from typing import AsyncIterator


def _make_chunk(model: str, delta_text: str, finish: bool = False) -> str:
    chunk = {
        "id": f"chatcmpl-{uuid.uuid4().hex[:12]}",
        "object": "chat.completion.chunk",
        "created": int(time.time()),
        "model": model,
        "choices": [
            {
                "index": 0,
                "delta": {"content": delta_text} if not finish else {},
                "finish_reason": "stop" if finish else None,
            }
        ],
    }
    return f"data: {json.dumps(chunk, ensure_ascii=False)}\n\n"


async def parse_claude_stream(
    raw_stream: AsyncIterator[bytes], model: str
) -> AsyncIterator[str]:
    """将 Claude Web SSE 原始字节流转换为 OpenAI 兼容的 SSE 字符串"""
    buffer = ""
    event_type = ""

    async for chunk in raw_stream:
        buffer += chunk.decode("utf-8", errors="ignore")
        while "\n" in buffer:
            line, buffer = buffer.split("\n", 1)
            line = line.strip()

            if line.startswith("event:"):
                event_type = line[6:].strip()
                continue

            if not line.startswith("data:"):
                continue

            data = line[5:].strip()
            if data == "[DONE]" or event_type == "message_stop":
                yield _make_chunk(model, "", finish=True)
                yield "data: [DONE]\n\n"
                return

            try:
                obj = json.loads(data)
                if event_type == "content_block_delta":
                    delta = obj.get("delta", {})
                    if delta.get("type") == "text_delta":
                        text = delta.get("text", "")
                        if text:
                            yield _make_chunk(model, text)
            except json.JSONDecodeError:
                continue

