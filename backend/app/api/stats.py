"""统计接口：当前用户的会话/消息统计。"""
from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.db.database import get_session
from app.db.models import User
from app.services import conversation as conv_service

router = APIRouter(prefix="/api", tags=["stats"])


@router.get("/stats", summary="会话统计")
async def stats(
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
) -> dict:
    return await conv_service.get_stats(session, user.id)
