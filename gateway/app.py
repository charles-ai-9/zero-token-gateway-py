from __future__ import annotations
from fastapi import FastAPI, HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.responses import StreamingResponse
from config.models import ChatCompletionRequest
from config.settings import settings
from gateway.router import dispatch

app = FastAPI(title="Zero Token Gateway", version="1.0.0")
_security = HTTPBearer()


def _verify_token(credentials: HTTPAuthorizationCredentials = Depends(_security)):
    if credentials.credentials != settings.gateway_token:
        raise HTTPException(status_code=401, detail="Invalid gateway token")
    return credentials.credentials


@app.get("/health")
async def health():
    return {"status": "ok", "version": "1.0.0"}


@app.get("/v1/models")
async def list_models(_: str = Depends(_verify_token)):
    models = [
        {"id": "deepseek-chat", "object": "model"},
        {"id": "deepseek-reasoner", "object": "model"},
        {"id": "claude-3-5-sonnet-20241022", "object": "model"},
        {"id": "claude-3-opus-20240229", "object": "model"},
        {"id": "claude-3-haiku-20240307", "object": "model"},
        {"id": "doubao-pro-4k", "object": "model"},
    ]
    return {"object": "list", "data": models}


@app.post("/v1/chat/completions")
async def chat_completions(
    req: ChatCompletionRequest,
    _: str = Depends(_verify_token),
):
    async def event_generator():
        try:
            async for chunk in dispatch(req):
                yield chunk
        except Exception as exc:
            yield f"data: {{\"error\": \"{str(exc)}\"}}\n\n"

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )

