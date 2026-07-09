import { defineStore } from 'pinia'
import { ref } from 'vue'
import { streamChat } from '../api/chat'

// P1：单会话、前端持有完整历史（多轮上下文）。持久化与多会话留到 P3。
export const useChatStore = defineStore('chat', () => {
  const messages = ref([]) // { role: 'user'|'assistant', content: string }
  const streaming = ref(false)
  const model = ref('') // 为空则用后端默认模型（P2 深化多模型切换）

  async function send(text) {
    const content = text.trim()
    if (!content || streaming.value) return

    messages.value.push({ role: 'user', content })
    // 追加一条空的助手消息，流式往里填
    messages.value.push({ role: 'assistant', content: '' })
    const idx = messages.value.length - 1
    streaming.value = true

    // 发给后端的历史：不含刚插入的空助手占位
    const history = messages.value.slice(0, idx).map((m) => ({
      role: m.role,
      content: m.content,
    }))

    await streamChat(history, {
      model: model.value,
      onToken: (t) => {
        messages.value[idx].content += t
      },
      onError: (err) => {
        messages.value[idx].content += `\n\n[出错] ${err.message}`
      },
    })

    streaming.value = false
  }

  function clear() {
    messages.value = []
  }

  return { messages, streaming, model, send, clear }
})
