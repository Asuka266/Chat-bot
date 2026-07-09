# Chatbot

基于 LangChain 的多功能聊天机器人，前后端分离（Vue + FastAPI），全链路异步、流式输出、多模型切换。

## 技术栈

| 层 | 技术 |
|---|---|
| 前端 | Vue 3 + Vite + Pinia |
| 后端 | FastAPI + LangChain（全 async） |
| 流式 | SSE（Server-Sent Events） |
| 模型 | LangChain `ChatOpenAI`（OpenAI 兼容协议） |
| 存储 | SQLite（P3 引入） |

## 环境要求

- Python 3.11+
- Node.js 20+
- [uv](https://docs.astral.sh/uv/)（Python 依赖管理）

## 分阶段路线图

> 像真实生产一样分阶段迭代，每阶段：讲设计 → 确认 → 实现 → 可运行验证。

| 阶段 | 目标 | 状态 |
|---|---|---|
| **P0** | 工程地基：配置管理、结构化日志、骨架、健康检查 | ✅ 进行中 |
| **P1** | 核心闭环：单模型多轮对话 + 流式输出 + 异步 | ⬜ |
| **P2** | 多模型切换（初始 + 中途） | ⬜ |
| **P3** | 会话管理 + 持久化（新建/历史/切换/标题自生成/重命名/保存） | ⬜ |
| **P4** | 多用户 | ⬜ |
| **P5** | 预设 Prompt / 会话角色切换 | ⬜ |
| **P6** | 增强：搜索、统计、导出、超时重试 | ⬜ |

## 快速开始（P0）

```bash
# 后端
cd backend
uv sync                       # 安装依赖
cp .env.example .env          # 准备配置
uv run uvicorn app.main:app --reload

# 验证
curl http://localhost:8000/health
```

前端将在 P1 阶段初始化。

## 目录结构

```
Chatbot/
├── backend/          # FastAPI + LangChain 后端
│   └── app/
│       ├── core/     # 配置、日志、异常
│       ├── api/      # 路由
│       └── schemas/  # Pydantic 数据模型
└── frontend/         # Vue 前端（P1 初始化）
```
