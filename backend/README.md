# Chatbot Backend

FastAPI + LangChain 后端，全链路异步。

## 运行

```bash
uv sync
cp .env.example .env
uv run uvicorn app.main:app --port 8000
```

- 服务地址：http://localhost:8000
- 交互式 API 文档：http://localhost:8000/docs
- 健康检查：http://localhost:8000/health

> 不配 `OPENAI_API_KEY` 则自动进入 Mock 模式（模拟流式回复）。

## API 一览

| 方法 | 路径 | 说明 |
|---|---|---|
| GET | `/health` | 健康检查 |
| GET | `/api/models` | 可切换模型列表 |
| GET | `/api/roles` | 预设角色列表 |
| GET | `/api/stats` | 当前用户会话统计 |
| POST | `/api/conversations` | 新建会话（可指定角色） |
| GET | `/api/conversations` | 会话列表（按最近活动排序） |
| GET | `/api/conversations/search?q=` | 搜索会话（标题 + 内容） |
| GET | `/api/conversations/{id}` | 会话详情（含消息） |
| PATCH | `/api/conversations/{id}` | 重命名 / 切换角色 |
| DELETE | `/api/conversations/{id}` | 删除会话 |
| GET | `/api/conversations/{id}/export?format=md` | 导出为 Markdown |
| POST | `/api/conversations/{id}/messages/stream` | 会话内流式发消息（持久化） |

> 除系统类接口外，均需请求头 `X-User-Id`（用户隔离）。

## 配置项（.env）

| 变量 | 默认 | 说明 |
|---|---|---|
| `APP_NAME` | Chatbot | 应用名 |
| `ENVIRONMENT` | development | development / production |
| `DEBUG` | true | 调试开关 |
| `HOST` / `PORT` | 0.0.0.0 / 8000 | 服务绑定 |
| `LOG_LEVEL` | INFO | 日志级别 |
| `LOG_JSON` | false | true=JSON 日志（生产），false=彩色控制台 |
| `CORS_ORIGINS` | localhost:5173 | 允许的前端来源（逗号分隔） |
| `OPENAI_API_KEY` | 空 | 留空则走 Mock 模式 |
| `OPENAI_BASE_URL` | api.openai.com/v1 | OpenAI 兼容网关地址 |
| `OPENAI_MODEL` | gpt-4o-mini | 默认模型 |
| `AVAILABLE_MODELS` | gpt-4o-mini,gpt-4o,deepseek-chat | 可切换模型（逗号分隔） |
| `LLM_TEMPERATURE` | 0.7 | 采样温度 |
| `LLM_REQUEST_TIMEOUT` | 30 | 单次请求超时（秒） |
| `LLM_MAX_RETRIES` | 2 | 首 token 前失败的重试次数 |
| `LLM_RETRY_BACKOFF` | 1.0 | 重试退避基数（秒） |
| `DATABASE_URL` | sqlite+aiosqlite:///./chatbot.db | 数据库连接串 |

## 目录

```
app/
├── main.py              # 入口 + lifespan
├── core/
│   ├── config.py        # 配置管理（pydantic-settings）
│   ├── logging.py       # 结构化日志（structlog）
│   ├── exceptions.py    # 统一异常处理
│   └── roles.py         # 预设角色注册表（system prompt）
├── api/
│   ├── health.py        # 健康检查
│   ├── models.py        # 模型列表
│   ├── roles.py         # 角色列表
│   ├── stats.py         # 统计
│   ├── conversations.py # 会话 CRUD + 搜索 + 导出 + 流式发消息
│   └── deps.py          # get_current_user 依赖
├── db/
│   ├── database.py      # async 引擎、会话工厂、建表与迁移
│   └── models.py        # ORM：User / Conversation / Message
├── schemas/             # Pydantic DTO
└── services/
    ├── llm.py           # LLM 流式（真实/Mock）+ 标题生成 + 超时重试
    ├── conversation.py  # 会话 CRUD + 搜索 + 统计
    └── user.py          # 用户获取/自动建号
```

## 数据库迁移

采用轻量策略：新增列时在 `db/database.py` 写 `_migrate_*` 函数走 `ALTER TABLE`，
启动时自动为旧库补列，无需删库。已有迁移：`user_id`（P4）、`role_id`（P5）。
