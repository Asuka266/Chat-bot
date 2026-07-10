<script setup>
import { onMounted, ref } from 'vue'
import Sidebar from './components/Sidebar.vue'
import ChatView from './components/ChatView.vue'
import { useChatStore } from './stores/chat'
import { getStats } from './api/stats'

const store = useChatStore()

onMounted(() => {
  store.init()
})

function onSwitchUser() {
  const name = window.prompt('切换 / 输入用户名（演示多用户隔离）', store.currentUser)
  if (name && name.trim()) store.switchUser(name.trim())
}

const showStats = ref(false)
const stats = ref(null)

async function openStats() {
  stats.value = null
  showStats.value = true
  try {
    stats.value = await getStats()
  } catch (err) {
    console.warn(err)
  }
}
</script>

<template>
  <div class="app">
    <Sidebar />
    <div class="main">
      <header class="main__header">
        <div class="main__title">
          <h1>Chatbot</h1>
          <span class="main__tag">LangChain · 全异步 · 流式</span>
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
          <button class="user-chip" title="统计" @click="openStats">📊 统计</button>
          <button class="user-chip" title="切换用户" @click="onSwitchUser">
            👤 {{ store.currentUser }}
          </button>
        </div>
      </header>
      <ChatView />
    </div>

    <div v-if="showStats" class="modal" @click.self="showStats = false">
      <div class="modal__panel">
        <div class="modal__head">
          <strong>会话统计</strong>
          <button class="modal__close" @click="showStats = false">✕</button>
        </div>
        <div v-if="stats" class="modal__body">
          <div class="stat-row"><span>会话总数</span><b>{{ stats.conversation_count }}</b></div>
          <div class="stat-row"><span>消息总数</span><b>{{ stats.message_count }}</b></div>
          <div class="stat-row">
            <span>我发出</span><b>{{ stats.by_message_role.user || 0 }}</b>
          </div>
          <div class="stat-row">
            <span>AI 回复</span><b>{{ stats.by_message_role.assistant || 0 }}</b>
          </div>
          <div class="stat-sub">按角色的会话数</div>
          <div
            v-for="(count, rid) in stats.by_conversation_role"
            :key="rid"
            class="stat-row"
          >
            <span>{{ store.roleName(rid) }}</span><b>{{ count }}</b>
          </div>
        </div>
        <div v-else class="modal__body">加载中…</div>
      </div>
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

.modal {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.35);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 100;
}

.modal__panel {
  width: 320px;
  background: #fff;
  border-radius: 12px;
  overflow: hidden;
  box-shadow: 0 10px 40px rgba(0, 0, 0, 0.2);
}

.modal__head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 12px 16px;
  border-bottom: 1px solid var(--border);
}

.modal__close {
  border: none;
  background: transparent;
  font-size: 16px;
  cursor: pointer;
  color: var(--muted);
}

.modal__body {
  padding: 12px 16px 16px;
}

.stat-row {
  display: flex;
  justify-content: space-between;
  padding: 6px 0;
  font-size: 14px;
}

.stat-sub {
  margin-top: 10px;
  margin-bottom: 2px;
  font-size: 12px;
  color: var(--muted);
}
</style>
