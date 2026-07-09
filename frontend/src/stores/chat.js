import { defineStore } from 'pinia'
import { ref } from 'vue'
import { streamChat } from '../api/chat'
import { fetchModels } from '../api/models'

// P1：单会话、前端持有完整历史（多轮上下文）。持久化与多会话留到 P3。
export const useChatStore = defineStore('chat', () => {
  const messages = ref([]) // { role: 'user'|'assistant', content: string }
  const streaming = ref(false)
  const model = ref('') // 当前选中模型，为空则用后端默认
  const availableModels = ref([]) // [{ id, label }]
  const llmEnabled = ref(true) // false 时前端提示 Mock 模式

  // 加载可切换的模型列表（应用启动时调用）
  async function loadModels() {
    try {
      const data = await fetchModels()
      availableModels.value = data.models
      llmEnabled.value = data.llm_enabled
      if (!model.value) model.value = data.default
    } catch (err) {
      // 拉取失败不阻塞聊天，后端会用默认模型
      console.warn(err)
    }
  }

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

  return {
    messages,
    streaming,
    model,
    availableModels,
    llmEnabled,
    loadModels,
    send,
    clear,
  }
})
