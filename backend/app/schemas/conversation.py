"""会话相关的数据传输模型。"""
from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ConversationBrief(BaseModel):
    """列表项 / 新建返回。"""

    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str | None
    updated_at: datetime


class MessageOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    role: str
    content: str


class ConversationDetail(BaseModel):
    """会话详情（含消息），切换会话时用。"""

    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str | None
    messages: list[MessageOut]


class RenameRequest(BaseModel):
    title: str = Field(..., min_length=1, max_length=100)


class SendMessageRequest(BaseModel):
    content: str = Field(..., min_length=1)
    model: str | None = None
