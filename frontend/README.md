# Chatbot Frontend

Vue 3 + Vite + Pinia 前端，消费后端 SSE 流式对话接口。

## 运行

```bash
npm install
npm run dev
```

打开 http://localhost:5173 （需后端已在 :8000 运行）。

Vite 开发服务器已把 `/api` 代理到 `http://localhost:8000`，无需处理跨域。

## 目录

```
src/
├── main.js                    # 入口，挂载 Pinia
├── App.vue                    # 布局
├── api/chat.js                # SSE 流式请求与解析
├── stores/chat.js             # Pinia 会话状态（P1 单会话，P3 扩展多会话）
└── components/ChatView.vue    # 聊天界面（消息列表 + 输入）
```
