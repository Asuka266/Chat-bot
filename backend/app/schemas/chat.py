"""对话相关的数据模型。"""
from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

Role = Literal["system", "user", "assistant"]


class ChatMessage(BaseModel):
    role: Role
    content: str


class ChatRequest(BaseModel):
    messages: list[ChatMessage] = Field(..., min_length=1)
    # 可选：中途切换模型（P2 深化），为空则用配置默认模型
    model: str | None = None
    temperature: float | None = None
