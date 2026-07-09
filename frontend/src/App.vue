<script setup>
import ChatView from './components/ChatView.vue'
</script>

<template>
  <div class="app">
    <header class="app__header">
      <h1>Chatbot</h1>
      <span class="app__tag">P1 · 流式对话</span>
    </header>
    <ChatView />
  </div>
</template>

<style scoped>
.app {
  display: flex;
  flex-direction: column;
  height: 100%;
  max-width: 860px;
  margin: 0 auto;
  background: var(--panel);
  border-left: 1px solid var(--border);
  border-right: 1px solid var(--border);
}

.app__header {
  display: flex;
  align-items: baseline;
  gap: 10px;
  padding: 14px 20px;
  border-bottom: 1px solid var(--border);
}

.app__header h1 {
  font-size: 18px;
  margin: 0;
}

.app__tag {
  font-size: 12px;
  color: var(--muted);
}
</style>
