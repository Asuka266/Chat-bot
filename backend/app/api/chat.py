"""对话接口：SSE 流式输出。

前端用 fetch 读取 ReadableStream，逐帧解析 SSE。
每帧格式：data: {json}\\n\\n
  - {"type": "token", "content": "..."}  文本增量
  - {"type": "done"}                       结束
  - {"type": "error", "message": "..."}    出错
"""
from __future__ import annotations

import json
from collections.abc import AsyncIterator

from fastapi import APIRouter
from fastapi.responses import StreamingResponse

from app.core.logging import get_logger
from app.schemas.chat import ChatRequest
from app.services.llm import stream_chat

router = APIRouter(prefix="/api/chat", tags=["chat"])
log = get_logger(__name__)


def _sse(data: dict) -> str:
    """序列化为一帧 SSE。ensure_ascii=False 以正确传中文。"""
    return f"data: {json.dumps(data, ensure_ascii=False)}\n\n"


@router.post("/stream", summary="流式对话")
async def chat_stream(req: ChatRequest) -> StreamingResponse:
    async def event_generator() -> AsyncIterator[str]:
        try:
            async for token in stream_chat(
                req.messages, model=req.model, temperature=req.temperature
            ):
                yield _sse({"type": "token", "content": token})
            yield _sse({"type": "done"})
        except Exception as exc:  # noqa: BLE001 - 兜底转成 SSE 错误帧
            log.error("chat_stream_error", error=str(exc), exc_info=exc)
            yield _sse({"type": "error", "message": "生成失败，请稍后重试"})

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",  # 禁止 nginx 缓冲，保证实时
        },
    )
