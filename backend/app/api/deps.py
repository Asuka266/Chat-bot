"""API 依赖：当前用户解析。

轻量方案：客户端在 X-User-Id 头里带一个标识，后端据此获取/自动建号。
后期若要升级为真正的登录鉴权，替换此依赖即可，路由无需改动。
"""
from __future__ import annotations

from fastapi import Depends, Header
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import AppException
from app.db.database import get_session
from app.db.models import User
from app.services.user import get_or_create_user


async def get_current_user(
    x_user_id: str | None = Header(default=None),
    session: AsyncSession = Depends(get_session),
) -> User:
    username = (x_user_id or "").strip()
    if not username:
        raise AppException("缺少用户标识 X-User-Id", status_code=401, code="no_user")
    return await get_or_create_user(session, username)
