"""模型列表接口：前端据此渲染可切换的模型下拉。"""
from __future__ import annotations

from fastapi import APIRouter
from pydantic import BaseModel

from app.core.config import get_settings

router = APIRouter(prefix="/api", tags=["models"])


class ModelInfo(BaseModel):
    id: str
    label: str


class ModelsResponse(BaseModel):
    models: list[ModelInfo]
    default: str
    llm_enabled: bool  # False 时前端可提示"当前为 Mock 模式"


@router.get("/models", response_model=ModelsResponse, summary="可用模型列表")
async def list_models() -> ModelsResponse:
    settings = get_settings()
    return ModelsResponse(
        models=[ModelInfo(id=m, label=m) for m in settings.available_models],
        default=settings.default_model,
        llm_enabled=settings.llm_enabled,
    )
