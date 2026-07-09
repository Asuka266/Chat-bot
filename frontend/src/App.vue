<script setup>
import { onMounted } from 'vue'
import Sidebar from './components/Sidebar.vue'
import ChatView from './components/ChatView.vue'
import { useChatStore } from './stores/chat'

const store = useChatStore()

onMounted(() => {
  store.init()
})

function onSwitchUser() {
  const name = window.prompt('切换 / 输入用户名（演示多用户隔离）', store.currentUser)
  if (name && name.trim()) store.switchUser(name.trim())
}
</script>

<template>
  <div class="app">
    <Sidebar />
    <div class="main">
      <header class="main__header">
        <div class="main__title">
          <h1>Chatbot</h1>
          <span class="main__tag">P5 · 角色切换</span>
        </div>

        <div class="main__controls">
          <label class="model-select">
            <span>角色</span>
            <select
              :value="store.currentRole"
              :disabled="store.streaming"
              @change="store.setRole($event.target.value)"
            >
              <option v-for="r in store.availableRoles" :key="r.id" :value="r.id">
                {{ r.name }}
              </option>
            </select>
          </label>
          <label class="model-select">
            <span>模型</span>
            <select v-model="store.model">
              <option v-for="m in store.availableModels" :key="m.id" :value="m.id">
                {{ m.label }}
              </option>
            </select>
          </label>
          <span v-if="!store.llmEnabled" class="main__mock">Mock 模式</span>
          <button class="user-chip" title="切换用户" @click="onSwitchUser">
            👤 {{ store.currentUser }}
          </button>
        </div>
      </header>
      <ChatView />
    </div>
  </div>
</template>

<style scoped>
.app {
  display: flex;
  height: 100%;
  max-width: 1100px;
  margin: 0 auto;
  background: var(--panel);
  border-left: 1px solid var(--border);
  border-right: 1px solid var(--border);
}

.main {
  display: flex;
  flex-direction: column;
  flex: 1;
  min-width: 0;
}

.main__header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 12px 20px;
  border-bottom: 1px solid var(--border);
}

.main__title {
  display: flex;
  align-items: baseline;
  gap: 10px;
}

.main__title h1 {
  font-size: 18px;
  margin: 0;
}

.main__tag {
  font-size: 12px;
  color: var(--muted);
}

.main__controls {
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

.main__mock {
  font-size: 12px;
  color: #b45309;
  background: #fef3c7;
  padding: 3px 8px;
  border-radius: 6px;
}

.user-chip {
  font: inherit;
  font-size: 13px;
  padding: 5px 10px;
  border: 1px solid var(--border);
  border-radius: 16px;
  background: #fff;
  color: var(--text);
  cursor: pointer;
}

.user-chip:hover {
  border-color: var(--user);
  color: var(--user);
}
</style>
