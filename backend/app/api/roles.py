"""角色列表接口：前端据此渲染角色下拉。"""
from __future__ import annotations

from fastapi import APIRouter
from pydantic import BaseModel

from app.core.roles import DEFAULT_ROLE_ID, ROLES

router = APIRouter(prefix="/api", tags=["roles"])


class RoleInfo(BaseModel):
    id: str
    name: str


class RolesResponse(BaseModel):
    roles: list[RoleInfo]
    default: str


@router.get("/roles", response_model=RolesResponse, summary="可用角色列表")
async def list_roles() -> RolesResponse:
    return RolesResponse(
        roles=[RoleInfo(id=r.id, name=r.name) for r in ROLES.values()],
        default=DEFAULT_ROLE_ID,
    )
