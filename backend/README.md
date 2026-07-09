# Chatbot Backend

FastAPI + LangChain 后端，全链路异步。

## 运行

```bash
uv sync
cp .env.example .env
uv run uvicorn app.main:app --reload
```

- 服务地址：http://localhost:8000
- 交互式 API 文档：http://localhost:8000/docs
- 健康检查：http://localhost:8000/health

## 目录

```
app/
├── main.py          # FastAPI 入口 + lifespan
├── core/
│   ├── config.py    # 配置管理（pydantic-settings）
│   ├── logging.py   # 结构化日志（structlog）
│   └── exceptions.py# 统一异常处理
├── api/
│   └── health.py    # 健康检查路由
└── schemas/         # Pydantic 数据模型（后续阶段填充）
```
