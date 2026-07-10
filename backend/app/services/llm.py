"""LLM 服务：统一的异步流式对话接口。

- 已配置 OPENAI_API_KEY：走 LangChain ChatOpenAI（OpenAI 兼容）
- 未配置：自动降级为流式 mock，便于无 Key 开发调试

对外只暴露 stream_chat()，上层（API 层）不关心底层是真实模型还是 mock。
"""
from __future__ import annotations

import asyncio
from collections.abc import AsyncIterator

from app.core.config import get_settings
from app.core.logging import get_logger
from app.schemas.chat import ChatMessage

log = get_logger(__name__)


async def stream_chat(
    messages: list[ChatMessage],
    *,
    model: str | None = None,
    temperature: float | None = None,
    system: str | None = None,
    role_name: str | None = None,
) -> AsyncIterator[str]:
    """异步流式返回模型回复的文本增量（token/片段）。

    system: 角色的 system prompt，注入到消息最前。
    role_name: 角色显示名，仅用于 mock 模式回显。
    """
    settings = get_settings()
    use_model = model or settings.default_model

    # 注入角色 system prompt（若 messages 里已有 system 则不重复加）
    final_messages = list(messages)
    if system and not (final_messages and final_messages[0].role == "system"):
        final_messages.insert(0, ChatMessage(role="system", content=system))

    if not settings.llm_enabled:
        log.info("llm_stream_mock", model=use_model, role=role_name)
        async for chunk in _mock_stream(messages, use_model, role_name):
            yield chunk
        return

    async for chunk in _openai_stream(
        final_messages, model=use_model, temperature=temperature
    ):
        yield chunk


async def _openai_stream(
    messages: list[ChatMessage],
    *,
    model: str,
    temperature: float | None,
) -> AsyncIterator[str]:
    """真实模型：LangChain ChatOpenAI astream。"""
    # 延迟导入，避免无 Key 场景也强依赖 langchain 初始化开销
    from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
    from langchain_openai import ChatOpenAI

    settings = get_settings()

    llm = ChatOpenAI(
        api_key=settings.openai_api_key,
        base_url=settings.openai_base_url,
        model=model,
        temperature=temperature if temperature is not None else settings.llm_temperature,
        timeout=settings.llm_request_timeout,
        streaming=True,
    )

    role_map = {"system": SystemMessage, "user": HumanMessage, "assistant": AIMessage}
    lc_messages = [role_map[m.role](content=m.content) for m in messages]

    # 超时与重试：仅在"尚未吐出任何 token"时重试，避免重复内容。
    last_err: Exception | None = None
    for attempt in range(settings.llm_max_retries + 1):
        yielded = False
        try:
            log.info("llm_stream_openai", model=model, turns=len(messages), attempt=attempt)
            async for chunk in llm.astream(lc_messages):
                text = chunk.content
                if text:
                    yielded = True
                    yield text if isinstance(text, str) else str(text)
            return  # 正常结束
        except Exception as exc:  # noqa: BLE001
            last_err = exc
            if yielded or attempt >= settings.llm_max_retries:
                raise
            backoff = settings.llm_retry_backoff * (2**attempt)
            log.warning(
                "llm_stream_retry", attempt=attempt, error=str(exc), backoff=backoff
            )
            await asyncio.sleep(backoff)

    if last_err:  # 理论上到不了这里
        raise last_err


async def generate_title(first_message: str) -> str:
    """根据首条用户消息生成会话标题。

    有 Key：让模型概括；否则/失败：截取首条消息。
    """
    settings = get_settings()
    fallback = _truncate_title(first_message)
    if not settings.llm_enabled:
        return fallback

    try:
        from langchain_core.messages import HumanMessage, SystemMessage
        from langchain_openai import ChatOpenAI

        llm = ChatOpenAI(
            api_key=settings.openai_api_key,
            base_url=settings.openai_base_url,
            model=settings.default_model,
            temperature=0.3,
            timeout=10.0,
            streaming=False,
        )
        resp = await llm.ainvoke(
            [
                SystemMessage(
                    content="用不超过12个字概括对话主题，只返回标题本身，不要引号或标点。"
                ),
                HumanMessage(content=first_message),
            ]
        )
        title = str(resp.content).strip().strip("\"'《》「」 ")
        return title[:20] or fallback
    except Exception as exc:  # noqa: BLE001 - 标题生成失败不应影响主流程
        log.warning("title_gen_failed", error=str(exc))
        return fallback


def _truncate_title(text: str) -> str:
    stripped = text.strip()
    if not stripped:
        return "新会话"
    first_line = stripped.splitlines()[0]
    return f"{first_line[:18]}…" if len(first_line) > 18 else first_line


async def _mock_stream(
    messages: list[ChatMessage], model: str, role_name: str | None = None
) -> AsyncIterator[str]:
    """mock 模型：把一段固定回复逐字吐出，模拟流式。

    回复里带上当前模型名与角色名，即使没 Key 也能肉眼看到"切换生效"。
    """
    last_user = next(
        (m.content for m in reversed(messages) if m.role == "user"),
        "",
    )
    role_tag = f" · 角色 {role_name}" if role_name else ""
    reply = (
        f"【Mock · {model}{role_tag}】我收到了你的消息：「{last_user}」。\n"
        "当前未配置 OPENAI_API_KEY，这是模拟的流式回复。"
        "切换上方模型或角色，这里的标识会跟着变——说明切换机制已生效。"
        "在 backend/.env 填入真实 Key 即可换成真实模型。"
    )
    for ch in reply:
        yield ch
        await asyncio.sleep(0.02)  # 模拟逐字延迟
