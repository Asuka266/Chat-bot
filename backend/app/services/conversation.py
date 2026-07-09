"""会话服务：CRUD 与消息持久化。"""
from __future__ import annotations

from sqlalchemy import func, select, update
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.db.models import Conversation, Message


async def create_conversation(session: AsyncSession) -> Conversation:
    conv = Conversation(title=None)
    session.add(conv)
    await session.commit()
    await session.refresh(conv)  # 载入 id / 时间戳
    return conv


async def list_conversations(session: AsyncSession) -> list[Conversation]:
    result = await session.execute(
        select(Conversation).order_by(Conversation.updated_at.desc())
    )
    return list(result.scalars().all())


async def get_conversation(
    session: AsyncSession, conversation_id: int
) -> Conversation | None:
    """取会话并预加载消息（异步下必须 eager load）。"""
    result = await session.execute(
        select(Conversation)
        .where(Conversation.id == conversation_id)
        .options(selectinload(Conversation.messages))
    )
    return result.scalar_one_or_none()


async def rename_conversation(
    session: AsyncSession, conversation_id: int, title: str
) -> Conversation | None:
    conv = await session.get(Conversation, conversation_id)
    if conv is None:
        return None
    conv.title = title
    await session.commit()
    await session.refresh(conv)
    return conv


async def delete_conversation(session: AsyncSession, conversation_id: int) -> bool:
    conv = await session.get(Conversation, conversation_id)
    if conv is None:
        return False
    await session.delete(conv)  # 级联删除消息
    await session.commit()
    return True


async def add_message(
    session: AsyncSession, conversation_id: int, role: str, content: str
) -> Message:
    msg = Message(conversation_id=conversation_id, role=role, content=content)
    session.add(msg)
    await session.commit()
    await session.refresh(msg)
    return msg


async def touch_conversation(session: AsyncSession, conversation_id: int) -> None:
    """更新会话的最近活动时间，用于列表排序。"""
    await session.execute(
        update(Conversation)
        .where(Conversation.id == conversation_id)
        .values(updated_at=func.now())
    )
    await session.commit()
