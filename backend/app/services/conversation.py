"""会话服务：CRUD 与消息持久化。所有查询均按 user_id 隔离。"""
from __future__ import annotations

from sqlalchemy import func, or_, select, update
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.db.models import Conversation, Message


async def _get_owned(
    session: AsyncSession, conversation_id: int, user_id: int
) -> Conversation | None:
    """按归属取会话（不含消息），非本人返回 None。"""
    result = await session.execute(
        select(Conversation).where(
            Conversation.id == conversation_id, Conversation.user_id == user_id
        )
    )
    return result.scalar_one_or_none()


async def create_conversation(
    session: AsyncSession, user_id: int, role_id: str = "default"
) -> Conversation:
    conv = Conversation(user_id=user_id, title=None, role_id=role_id)
    session.add(conv)
    await session.commit()
    await session.refresh(conv)
    return conv


async def list_conversations(
    session: AsyncSession, user_id: int
) -> list[Conversation]:
    result = await session.execute(
        select(Conversation)
        .where(Conversation.user_id == user_id)
        .order_by(Conversation.updated_at.desc())
    )
    return list(result.scalars().all())


async def get_conversation(
    session: AsyncSession, conversation_id: int, user_id: int
) -> Conversation | None:
    """取会话并预加载消息（按归属隔离）。"""
    result = await session.execute(
        select(Conversation)
        .where(Conversation.id == conversation_id, Conversation.user_id == user_id)
        .options(selectinload(Conversation.messages))
    )
    return result.scalar_one_or_none()


async def rename_conversation(
    session: AsyncSession, conversation_id: int, user_id: int, title: str
) -> Conversation | None:
    conv = await _get_owned(session, conversation_id, user_id)
    if conv is None:
        return None
    conv.title = title
    await session.commit()
    await session.refresh(conv)
    return conv


async def update_conversation(
    session: AsyncSession,
    conversation_id: int,
    user_id: int,
    *,
    title: str | None = None,
    role_id: str | None = None,
) -> Conversation | None:
    """更新标题和/或角色（中途切换角色）。"""
    conv = await _get_owned(session, conversation_id, user_id)
    if conv is None:
        return None
    if title is not None:
        conv.title = title
    if role_id is not None:
        conv.role_id = role_id
    await session.commit()
    await session.refresh(conv)
    return conv


async def delete_conversation(
    session: AsyncSession, conversation_id: int, user_id: int
) -> bool:
    conv = await _get_owned(session, conversation_id, user_id)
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


async def search_conversations(
    session: AsyncSession, user_id: int, query: str
) -> list[Conversation]:
    """按标题或消息内容搜索该用户的会话。"""
    like = f"%{query}%"
    matched_ids = select(Message.conversation_id).where(Message.content.like(like))
    result = await session.execute(
        select(Conversation)
        .where(
            Conversation.user_id == user_id,
            or_(
                Conversation.title.like(like),
                Conversation.id.in_(matched_ids),
            ),
        )
        .order_by(Conversation.updated_at.desc())
    )
    return list(result.scalars().all())


async def get_stats(session: AsyncSession, user_id: int) -> dict:
    """该用户的会话统计。"""
    conv_count = await session.scalar(
        select(func.count(Conversation.id)).where(Conversation.user_id == user_id)
    )

    # 消息总数与按角色（user/assistant）分布
    msg_rows = await session.execute(
        select(Message.role, func.count(Message.id))
        .join(Conversation, Message.conversation_id == Conversation.id)
        .where(Conversation.user_id == user_id)
        .group_by(Message.role)
    )
    by_message_role = {role: count for role, count in msg_rows.all()}

    # 会话按人设角色分布
    role_rows = await session.execute(
        select(Conversation.role_id, func.count(Conversation.id))
        .where(Conversation.user_id == user_id)
        .group_by(Conversation.role_id)
    )
    by_conversation_role = {rid: count for rid, count in role_rows.all()}

    return {
        "conversation_count": conv_count or 0,
        "message_count": sum(by_message_role.values()),
        "by_message_role": by_message_role,
        "by_conversation_role": by_conversation_role,
    }
