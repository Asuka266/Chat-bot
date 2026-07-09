"""会话管理接口：CRUD + 会话内流式发消息（持久化）。"""
from __future__ import annotations

import json
from collections.abc import AsyncIterator

from fastapi import APIRouter, Depends, Header
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.core.exceptions import AppException
from app.core.logging import get_logger
from app.db.database import SessionLocal, get_session
from app.db.models import User
from app.schemas.chat import ChatMessage
from app.services.user import get_or_create_user
from app.schemas.conversation import (
    ConversationBrief,
    ConversationDetail,
    RenameRequest,
    SendMessageRequest,
)
from app.services import conversation as conv_service
from app.services.llm import generate_title, stream_chat

router = APIRouter(prefix="/api/conversations", tags=["conversations"])
log = get_logger(__name__)


def _sse(data: dict) -> str:
    return f"data: {json.dumps(data, ensure_ascii=False)}\n\n"


@router.post("", response_model=ConversationBrief, summary="新建会话")
async def create(
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
) -> ConversationBrief:
    conv = await conv_service.create_conversation(session, user.id)
    return ConversationBrief.model_validate(conv)


@router.get("", response_model=list[ConversationBrief], summary="会话列表")
async def index(
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
) -> list[ConversationBrief]:
    convs = await conv_service.list_conversations(session, user.id)
    return [ConversationBrief.model_validate(c) for c in convs]


@router.get("/{conversation_id}", response_model=ConversationDetail, summary="会话详情")
async def show(
    conversation_id: int,
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
) -> ConversationDetail:
    conv = await conv_service.get_conversation(session, conversation_id, user.id)
    if conv is None:
        raise AppException("会话不存在", status_code=404, code="not_found")
    return ConversationDetail.model_validate(conv)


@router.patch(
    "/{conversation_id}", response_model=ConversationBrief, summary="重命名会话"
)
async def rename(
    conversation_id: int,
    req: RenameRequest,
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
) -> ConversationBrief:
    conv = await conv_service.rename_conversation(
        session, conversation_id, user.id, req.title
    )
    if conv is None:
        raise AppException("会话不存在", status_code=404, code="not_found")
    return ConversationBrief.model_validate(conv)


@router.delete("/{conversation_id}", summary="删除会话")
async def destroy(
    conversation_id: int,
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
) -> dict:
    ok = await conv_service.delete_conversation(session, conversation_id, user.id)
    if not ok:
        raise AppException("会话不存在", status_code=404, code="not_found")
    return {"ok": True}


@router.post("/{conversation_id}/messages/stream", summary="会话内流式发消息")
async def send_message(
    conversation_id: int,
    req: SendMessageRequest,
    x_user_id: str | None = Header(default=None),
) -> StreamingResponse:
    # 流式响应的生成器会在请求函数返回后才执行，因此在生成器内部自管一个
    # 数据库会话，避免 Depends 提供的会话被提前关闭。
    username = (x_user_id or "").strip()

    async def event_generator() -> AsyncIterator[str]:
        if not username:
            yield _sse({"type": "error", "message": "缺少用户标识"})
            return
        async with SessionLocal() as session:
            user = await get_or_create_user(session, username)
            conv = await conv_service.get_conversation(
                session, conversation_id, user.id
            )
            if conv is None:
                yield _sse({"type": "error", "message": "会话不存在"})
                return

            history = [
                ChatMessage(role=m.role, content=m.content) for m in conv.messages
            ]
            is_first = len(history) == 0
            history.append(ChatMessage(role="user", content=req.content))

            await conv_service.add_message(
                session, conversation_id, "user", req.content
            )

            parts: list[str] = []
            try:
                async for token in stream_chat(history, model=req.model):
                    parts.append(token)
                    yield _sse({"type": "token", "content": token})
            except Exception as exc:  # noqa: BLE001
                log.error("send_message_error", error=str(exc), exc_info=exc)
                yield _sse({"type": "error", "message": "生成失败，请稍后重试"})
                return

            await conv_service.add_message(
                session, conversation_id, "assistant", "".join(parts)
            )

            title: str | None = None
            if is_first:
                title = await generate_title(req.content)
                await conv_service.rename_conversation(
                    session, conversation_id, title
                )
            await conv_service.touch_conversation(session, conversation_id)

            done: dict = {"type": "done"}
            if title:
                done["title"] = title
            yield _sse(done)

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )
