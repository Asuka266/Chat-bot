# Chatbot Frontend

Vue 3 + Vite + Pinia 前端，消费后端 SSE 流式对话接口。

## 运行

```bash
npm install
npm run dev
```

打开 http://localhost:5173 （需后端已在 :8000 运行）。

Vite 开发服务器已把 `/api` 代理到 `http://localhost:8000`，无需处理跨域。

## 功能

- 流式聊天（逐字渲染 + 光标动画）
- 会话侧边栏：新建 / 切换 / 重命名 / 删除 / 搜索 / 导出
- 顶部控件：角色切换、模型切换、统计弹层、用户切换
- 用户标识存 localStorage，随请求头 `X-User-Id` 发送

## 目录

```
src/
├── main.js                    # 入口，挂载 Pinia
├── App.vue                    # 布局（侧边栏 + 主区 + 统计弹层）
├── style.css                  # 全局样式变量
├── api/
│   ├── conversations.js       # 会话接口 + SSE 解析 + 导出下载
│   ├── models.js              # 模型列表
│   ├── roles.js               # 角色列表
│   ├── stats.js               # 统计
│   └── user.js                # 用户标识（localStorage + 请求头）
├── stores/
│   └── chat.js                # Pinia：会话/消息/模型/角色/用户/搜索
└── components/
    ├── Sidebar.vue            # 会话列表 + 搜索 + 操作
    └── ChatView.vue           # 消息列表 + 输入
```
