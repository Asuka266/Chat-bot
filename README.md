# Chatbot

基于 **LangChain** 的多功能聊天机器人，前后端分离（Vue + FastAPI），**全链路异步**、**流式输出**、**多模型切换**、**多用户**、**会话管理**、**预设角色**。

## 功能一览

- 🗣️ **多轮对话** —— 前端持有 / 后端持久化完整上下文
- ⚡ **流式输出** —— SSE 逐字返回，前端逐字渲染
- 🔀 **多模型切换** —— OpenAI 兼容，支持初始与对话中途切换
- 🧩 **异步架构** —— FastAPI + LangChain `astream` + async SQLAlchemy 全链路 async
- 👥 **多用户** —— 按用户隔离会话（轻量 `X-User-Id` 方案，接口层预留登录升级口）
- 💬 **会话管理** —— 新建 / 历史列表 / 切换 / **标题自生成** / 重命名 / 删除（自动持久化）
- 🎭 **预设角色** —— 默认助手 / 翻译官 / 代码助手 / 苏格拉底导师，绑定到会话，可中途切换
- 🔍 **搜索** —— 按标题与消息内容检索
- 📊 **统计** —— 会话数 / 消息数 / 按角色分布
- 📥 **导出** —— 会话导出为 Markdown
- 🔁 **超时与重试** —— LLM 调用超时，首 token 前失败自动重试
- 🪵 **结构化日志** —— structlog，开发彩色 / 生产 JSON
- ⚙️ **配置管理** —— pydantic-settings，`.env` 驱动

> 未配置 `OPENAI_API_KEY` 时自动进入 **Mock 模式**：模拟流式回复，无需真实模型即可跑通全部功能。

## 技术栈

| 层 | 技术 |
|---|---|
| 前端 | Vue 3 + Vite + Pinia |
| 后端 | FastAPI + LangChain（全 async） |
| 流式 | SSE（Server-Sent Events） |
| 模型 | LangChain `ChatOpenAI`（OpenAI 兼容协议） |
| 存储 | SQLite（async SQLAlchemy 2.0 + aiosqlite） |
| 日志 | structlog |
| 配置 | pydantic-settings |

## 环境要求

- Python 3.11+
- Node.js 20+
- [uv](https://docs.astral.sh/uv/)（Python 依赖管理）

## 快速开始

需要**两个终端**，分别跑后端与前端。

**后端**（终端 1）：

```bash
cd backend
uv sync                       # 安装依赖
cp .env.example .env          # 准备配置（可选，不配 Key 走 Mock）
uv run uvicorn app.main:app --port 8000
```

**前端**（终端 2）：

```bash
cd frontend
npm install
npm run dev
```

浏览器打开 **http://localhost:5173**。后端 API 文档见 http://localhost:8000/docs。

> 接真实模型：在 `backend/.env` 填入 `OPENAI_API_KEY`（及可选的 `OPENAI_BASE_URL`、`AVAILABLE_MODELS`），重启后端即可。

## 目录结构

```
Chatbot/
├── backend/                  # FastAPI + LangChain 后端
│   └── app/
│       ├── main.py           # 入口 + lifespan（建库、配日志、挂路由）
│       ├── core/             # 配置、日志、异常、角色注册表
│       ├── api/              # 路由：health/models/roles/stats/conversations
│       ├── db/               # async 引擎、ORM 模型、迁移
│       ├── schemas/          # Pydantic DTO
│       └── services/         # LLM、会话、用户 业务逻辑
├── frontend/                 # Vue 3 前端
│   └── src/
│       ├── api/              # 后端接口封装 + SSE 解析
│       ├── stores/           # Pinia 状态
│       └── components/       # Sidebar / ChatView
├── CHANGELOG.md              # 分阶段开发日志（P0–P6）
└── README.md
```

## 开发历程

项目像真实生产一样**分阶段迭代**（P0 地基 → P6 增强），每阶段详情见 [CHANGELOG.md](CHANGELOG.md)。
