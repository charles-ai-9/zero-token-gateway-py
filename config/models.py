from __future__ import annotations
from typing import Literal
from pydantic import BaseModel, Field


class ChatMessage(BaseModel):
    role: Literal["system", "user", "assistant"]
    content: str


class ChatCompletionRequest(BaseModel):
    model: str
    messages: list[ChatMessage]
    stream: bool = False
    temperature: float = Field(default=1.0, ge=0.0, le=2.0)
    max_tokens: int | None = None


class DeltaChoice(BaseModel):
    index: int = 0
    delta: dict
    finish_reason: str | None = None


class ChatCompletionChunk(BaseModel):
    id: str
    object: str = "chat.completion.chunk"
    created: int
    model: str
    choices: list[DeltaChoice]


class ProviderCredentials(BaseModel):
    cookie: str = ""
    bearer: str = ""
    user_agent: str = ""
    session_id: str = ""
    captured_at: int = 0
    extra: dict = Field(default_factory=dict)

