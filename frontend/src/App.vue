<script setup>
import { onMounted } from 'vue'
import ChatView from './components/ChatView.vue'
import { useChatStore } from './stores/chat'

const store = useChatStore()

onMounted(() => {
  store.loadModels()
})
</script>

<template>
  <div class="app">
    <header class="app__header">
      <div class="app__title">
        <h1>Chatbot</h1>
        <span class="app__tag">P2 · 多模型切换</span>
      </div>

      <div class="app__controls">
        <label class="model-select">
          <span>模型</span>
          <select v-model="store.model">
            <option v-for="m in store.availableModels" :key="m.id" :value="m.id">
              {{ m.label }}
            </option>
          </select>
        </label>
        <span v-if="!store.llmEnabled" class="app__mock">Mock 模式</span>
      </div>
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
  align-items: center;
  justify-content: space-between;
  padding: 12px 20px;
  border-bottom: 1px solid var(--border);
}

.app__title {
  display: flex;
  align-items: baseline;
  gap: 10px;
}

.app__title h1 {
  font-size: 18px;
  margin: 0;
}

.app__tag {
  font-size: 12px;
  color: var(--muted);
}

.app__controls {
  display: flex;
  align-items: center;
  gap: 10px;
}

.model-select {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 13px;
  color: var(--muted);
}

.model-select select {
  font: inherit;
  padding: 5px 8px;
  border: 1px solid var(--border);
  border-radius: 6px;
  background: #fff;
  color: var(--text);
  cursor: pointer;
}

.app__mock {
  font-size: 12px;
  color: #b45309;
  background: #fef3c7;
  padding: 3px 8px;
  border-radius: 6px;
}
</style>
