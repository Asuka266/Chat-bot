"""数据库：异步引擎、会话工厂、初始化。"""
from __future__ import annotations

from collections.abc import AsyncIterator

from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import DeclarativeBase

from app.core.config import get_settings

settings = get_settings()

engine = create_async_engine(settings.database_url, echo=False)
SessionLocal = async_sessionmaker(engine, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


async def init_db() -> None:
    """建表并做轻量迁移。应用启动时调用一次。"""
    # 确保模型已被导入注册到 Base.metadata
    from app.db import models  # noqa: F401

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
        await conn.run_sync(_migrate_add_user_id)
        await conn.run_sync(_migrate_add_role_id)


def _migrate_add_user_id(conn) -> None:
    """P4 迁移：给旧的 conversations 表补 user_id 列，旧会话归到 default 用户。

    新库由 create_all 直接建好，无需迁移；仅处理 P3 遗留库。
    """
    from sqlalchemy import inspect, text

    inspector = inspect(conn)
    if "conversations" not in inspector.get_table_names():
        return
    columns = {c["name"] for c in inspector.get_columns("conversations")}
    if "user_id" in columns:
        return  # 已是新结构

    # 建一个 default 用户承接旧会话
    conn.execute(text("INSERT OR IGNORE INTO users (username) VALUES ('default')"))
    default_id = conn.execute(
        text("SELECT id FROM users WHERE username = 'default'")
    ).scalar_one()
    conn.execute(text("ALTER TABLE conversations ADD COLUMN user_id INTEGER"))
    conn.execute(
        text("UPDATE conversations SET user_id = :uid WHERE user_id IS NULL"),
        {"uid": default_id},
    )


def _migrate_add_role_id(conn) -> None:
    """P5 迁移：给旧的 conversations 表补 role_id 列，默认 'default'。"""
    from sqlalchemy import inspect, text

    inspector = inspect(conn)
    if "conversations" not in inspector.get_table_names():
        return
    columns = {c["name"] for c in inspector.get_columns("conversations")}
    if "role_id" in columns:
        return
    conn.execute(
        text("ALTER TABLE conversations ADD COLUMN role_id VARCHAR(32) DEFAULT 'default'")
    )


async def get_session() -> AsyncIterator[AsyncSession]:
    """FastAPI 依赖：提供一个数据库会话。"""
    async with SessionLocal() as session:
        yield session
