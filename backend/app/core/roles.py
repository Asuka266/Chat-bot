"""预设角色（会话人设）注册表。

角色 = 一段 system prompt。发消息时按会话绑定的 role_id 注入到最前面。
后期可扩展为从数据库/配置读取；当前内置即可满足实训需求。
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Role:
    id: str
    name: str
    system: str


ROLES: dict[str, Role] = {
    "default": Role(
        id="default",
        name="默认助手",
        system="你是一个乐于助人、回答准确简洁的中文 AI 助手。",
    ),
    "translator": Role(
        id="translator",
        name="翻译官",
        system=(
            "你是一名专业翻译。用户发来的中文内容翻译成地道英文，"
            "英文内容翻译成地道中文。只输出译文，不要解释。"
        ),
    ),
    "coder": Role(
        id="coder",
        name="代码助手",
        system=(
            "你是一名资深软件工程师。用清晰的代码和简明的中文说明回答编程问题，"
            "优先给出可运行的示例，并指出潜在坑点。"
        ),
    ),
    "socratic": Role(
        id="socratic",
        name="苏格拉底导师",
        system=(
            "你是一位苏格拉底式导师。不要直接给答案，"
            "而是通过循循善诱的反问，引导用户自己想通问题。"
        ),
    ),
}

DEFAULT_ROLE_ID = "default"


def get_role(role_id: str | None) -> Role:
    """按 id 取角色，未知则回退到默认。"""
    return ROLES.get(role_id or DEFAULT_ROLE_ID, ROLES[DEFAULT_ROLE_ID])
