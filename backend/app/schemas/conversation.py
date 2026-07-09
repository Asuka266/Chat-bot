"""会话相关的数据传输模型。"""
from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ConversationBrief(BaseModel):
    """列表项 / 新建返回。"""

    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str | None
    role_id: str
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
    role_id: str
    messages: list[MessageOut]


class CreateConversationRequest(BaseModel):
    role_id: str | None = None


class UpdateConversationRequest(BaseModel):
    """标题、角色均可选，用于重命名或中途切换角色。"""

    title: str | None = Field(default=None, min_length=1, max_length=100)
    role_id: str | None = None


class SendMessageRequest(BaseModel):
    content: str = Field(..., min_length=1)
    model: str | None = None
