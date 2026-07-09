<script setup>
import { ref, nextTick, watch } from 'vue'
import { useChatStore } from '../stores/chat'

const store = useChatStore()
const input = ref('')
const listEl = ref(null)

async function scrollToBottom() {
  await nextTick()
  if (listEl.value) listEl.value.scrollTop = listEl.value.scrollHeight
}

// 消息变化（含流式逐字追加）时自动滚到底
watch(
  () => store.messages.map((m) => m.content).join(''),
  scrollToBottom,
)

async function onSend() {
  const text = input.value
  if (!text.trim() || store.streaming) return
  input.value = ''
  await store.send(text)
}

function onKeydown(e) {
  // Enter 发送，Shift+Enter 换行
  if (e.key === 'Enter' && !e.shiftKey) {
    e.preventDefault()
    onSend()
  }
}
</script>

<template>
  <div class="chat">
    <div ref="listEl" class="chat__list">
      <p v-if="store.messages.length === 0" class="chat__empty">
        开始对话吧 —— 输入消息，回车发送。
      </p>

      <div
        v-for="(m, i) in store.messages"
        :key="i"
        class="msg"
        :class="`msg--${m.role}`"
      >
        <div class="msg__role">{{ m.role === 'user' ? '你' : 'AI' }}</div>
        <div class="msg__bubble">
          {{ m.content
          }}<span v-if="store.streaming && i === store.messages.length - 1" class="cursor"
            >▍</span
          >
        </div>
      </div>
    </div>

    <div class="chat__input">
      <textarea
        v-model="input"
        rows="1"
        placeholder="输入消息…（Enter 发送 / Shift+Enter 换行）"
        :disabled="store.streaming"
        @keydown="onKeydown"
      ></textarea>
      <button :disabled="store.streaming || !input.trim()" @click="onSend">
        {{ store.streaming ? '生成中…' : '发送' }}
      </button>
    </div>
  </div>
</template>

<style scoped>
.chat {
  display: flex;
  flex-direction: column;
  flex: 1;
  min-height: 0;
}

.chat__list {
  flex: 1;
  overflow-y: auto;
  padding: 20px;
}

.chat__empty {
  color: var(--muted);
  text-align: center;
  margin-top: 40px;
}

.msg {
  display: flex;
  flex-direction: column;
  margin-bottom: 16px;
}

.msg--user {
  align-items: flex-end;
}

.msg__role {
  font-size: 12px;
  color: var(--muted);
  margin-bottom: 4px;
}

.msg__bubble {
  max-width: 78%;
  padding: 10px 14px;
  border-radius: 12px;
  white-space: pre-wrap;
  word-break: break-word;
  line-height: 1.6;
}

.msg--user .msg__bubble {
  background: var(--user);
  color: var(--user-text);
  border-bottom-right-radius: 4px;
}

.msg--assistant .msg__bubble {
  background: var(--assistant);
  border-bottom-left-radius: 4px;
}

.cursor {
  animation: blink 1s step-end infinite;
}

@keyframes blink {
  50% {
    opacity: 0;
  }
}

.chat__input {
  display: flex;
  gap: 10px;
  padding: 14px 20px;
  border-top: 1px solid var(--border);
}

.chat__input textarea {
  flex: 1;
  resize: none;
  padding: 10px 12px;
  border: 1px solid var(--border);
  border-radius: 8px;
  font: inherit;
  line-height: 1.5;
  max-height: 160px;
}

.chat__input textarea:focus {
  outline: none;
  border-color: var(--user);
}

.chat__input button {
  padding: 0 20px;
  border: none;
  border-radius: 8px;
  background: var(--user);
  color: #fff;
  font: inherit;
  cursor: pointer;
}

.chat__input button:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}
</style>
