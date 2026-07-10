# 开发日志（CHANGELOG）

项目像真实生产一样分阶段迭代，每阶段：讲设计 → 确认 → 实现 → 可运行验证。

---

## P0 · 工程地基

搭起前后端分离骨架，只做地基不碰业务。

- FastAPI 骨架 + `lifespan` 生命周期
- 配置管理（pydantic-settings，`.env` 驱动）
- 结构化日志（structlog，开发彩色 / 生产 JSON，含 uvicorn 日志统一）
- 统一异常处理
- `GET /health` 健康检查
- **验收**：uvicorn 起得来、/health 返 200、日志结构化、配置从 .env 读

> 踩坑：pydantic-settings v2 会把 `list` 环境变量当 JSON 解析，用 `NoDecode` 注解交给自定义 validator 处理逗号分隔字符串。

## P1 · 核心闭环

打通最关键的一环：输入 → 流式 → 逐字输出 → 多轮上下文。

- LangChain `ChatOpenAI`（OpenAI 兼容）异步流式
- **Mock 模式**：未配置 Key 时模拟流式回复，开发不卡壳
- SSE 协议：`token` / `done` / `error` 帧
- 前端 Vue3 + Vite + Pinia 脚手架，`fetch` + ReadableStream 消费 SSE
- 多轮：前端持有完整历史

## P2 · 多模型切换

- 可配置模型列表（`AVAILABLE_MODELS`），`GET /api/models`
- 前端模型下拉，支持初始与对话中途切换
- Mock 回复带上当前模型名，切换可见

## P3 · 会话管理 + 持久化

引入 SQLite 持久化（async SQLAlchemy 2.0 + aiosqlite）。

- 表：`conversations` / `messages`
- 会话 CRUD：新建 / 列表 / 切换 / 重命名 / 删除
- **标题自生成**：首轮对话后自动生成（有 Key 用模型概括，否则截取首条消息）
- 会话自动持久化（"保存"即自动落库）
- 前端会话侧边栏 + store 重构

## P4 · 多用户

- `users` 表；`conversations` 加 `user_id`（旧库自动迁移）
- 轻量鉴权：`X-User-Id` 请求头 + `get_current_user` 依赖（预留登录升级口）
- 所有会话查询按 `user_id` 隔离 + 归属校验
- 前端用户标识存 localStorage，支持切换用户演示隔离

## P5 · 预设 Prompt / 角色切换

- 角色注册表（`app/core/roles.py`）：默认助手 / 翻译官 / 代码助手 / 苏格拉底导师
- `conversations` 加 `role_id`（旧库自动迁移），角色绑定到会话
- `GET /api/roles`；发消息时按会话角色注入 system prompt
- 支持新建时选角色、对话中途切换角色
- 前端角色下拉 + 侧边栏显示会话角色

## P6 · 增强

需求清单"额外"部分收尾。

- **搜索**：`GET /api/conversations/search?q=`（标题 + 消息内容）
- **统计**：`GET /api/stats`（会话数 / 消息数 / 按角色分布）
- **导出**：`GET /api/conversations/{id}/export?format=md`（Markdown 下载）
- **超时与重试**：LLM 调用超时，首 token 前失败自动重试（已吐字则不重试，防重复）
- 前端：侧边栏搜索框、导出按钮、统计弹层

> 端到端自测抓到并修复一个 bug：P4 给 `rename_conversation` 加了 `user_id` 参数，
> 但发消息接口的调用点漏改，导致标题自动生成静默失败 + `done` 帧丢失。

---

**六个阶段完成后，需求清单（基础 + 额外）全部覆盖。**
