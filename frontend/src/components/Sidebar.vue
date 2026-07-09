<script setup>
import { useChatStore } from '../stores/chat'

const store = useChatStore()

function onRename(conv) {
  const title = window.prompt('重命名会话', conv.title || '')
  if (title && title.trim()) store.rename(conv.id, title.trim())
}

function onDelete(conv) {
  if (window.confirm(`删除会话「${conv.title || '新会话'}」？`)) store.remove(conv.id)
}
</script>

<template>
  <aside class="sidebar">
    <button class="sidebar__new" :disabled="store.streaming" @click="store.newConversation()">
      ＋ 新建会话
    </button>

    <ul class="sidebar__list">
      <li
        v-for="c in store.conversations"
        :key="c.id"
        class="conv"
        :class="{ 'conv--active': c.id === store.currentId }"
        @click="store.switchConversation(c.id)"
      >
        <span class="conv__main">
          <span class="conv__title">{{ c.title || '新会话' }}</span>
          <span class="conv__role">{{ store.roleName(c.role_id) }}</span>
        </span>
        <span class="conv__actions">
          <button title="重命名" @click.stop="onRename(c)">✎</button>
          <button title="删除" @click.stop="onDelete(c)">🗑</button>
        </span>
      </li>
    </ul>
  </aside>
</template>

<style scoped>
.sidebar {
  width: 240px;
  flex-shrink: 0;
  border-right: 1px solid var(--border);
  display: flex;
  flex-direction: column;
  background: #fafbfc;
}

.sidebar__new {
  margin: 12px;
  padding: 9px 12px;
  border: 1px solid var(--border);
  border-radius: 8px;
  background: #fff;
  font: inherit;
  cursor: pointer;
}

.sidebar__new:hover:not(:disabled) {
  border-color: var(--user);
  color: var(--user);
}

.sidebar__new:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.sidebar__list {
  list-style: none;
  margin: 0;
  padding: 0 8px;
  overflow-y: auto;
  flex: 1;
}

.conv {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 6px;
  padding: 9px 10px;
  border-radius: 8px;
  cursor: pointer;
  margin-bottom: 2px;
}

.conv:hover {
  background: #eef0f2;
}

.conv--active {
  background: #e5edff;
}

.conv__main {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.conv__title {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  font-size: 14px;
}

.conv__role {
  font-size: 11px;
  color: var(--muted);
}

.conv__actions {
  display: none;
  gap: 2px;
}

.conv:hover .conv__actions {
  display: flex;
}

.conv__actions button {
  border: none;
  background: transparent;
  cursor: pointer;
  font-size: 13px;
  padding: 2px 4px;
  border-radius: 4px;
}

.conv__actions button:hover {
  background: #d5dae0;
}
</style>
