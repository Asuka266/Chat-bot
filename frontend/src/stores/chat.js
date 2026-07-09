import { defineStore } from 'pinia'
import { ref } from 'vue'
import { fetchModels } from '../api/models'
import {
  listConversations,
  createConversation,
  getConversation,
  renameConversation,
  deleteConversation,
  streamMessage,
} from '../api/conversations'
import { getUserId, setUserId } from '../api/user'

// P4：多用户。会话按 user 隔离，用户标识存 localStorage 并随请求头发送。
export const useChatStore = defineStore('chat', () => {
  const conversations = ref([]) // [{ id, title, updated_at }]
  const currentId = ref(null)
  const messages = ref([]) // 当前会话消息 { role, content }
  const streaming = ref(false)

  const model = ref('')
  const availableModels = ref([])
  const llmEnabled = ref(true)

  const currentUser = ref('')

  // 应用启动：确定用户 + 加载模型/会话，并进入一个会话
  async function init() {
    currentUser.value = getUserId()
    await Promise.all([loadModels(), loadConversations()])
    await enterFirstOrNew()
  }

  async function enterFirstOrNew() {
    if (conversations.value.length === 0) {
      await newConversation()
    } else {
      await switchConversation(conversations.value[0].id)
    }
  }

  // 切换用户：换标识后重新加载该用户的会话
  async function switchUser(name) {
    const username = (name || '').trim()
    if (!username || username === currentUser.value) return
    setUserId(username)
    currentUser.value = username
    conversations.value = []
    messages.value = []
    currentId.value = null
    await loadConversations()
    await enterFirstOrNew()
  }

  async function loadModels() {
    try {
      const data = await fetchModels()
      availableModels.value = data.models
      llmEnabled.value = data.llm_enabled
      if (!model.value) model.value = data.default
    } catch (err) {
      console.warn(err)
    }
  }

  async function loadConversations() {
    try {
      conversations.value = await listConversations()
    } catch (err) {
      console.warn(err)
    }
  }

  async function newConversation() {
    const conv = await createConversation()
    conversations.value.unshift(conv)
    currentId.value = conv.id
    messages.value = []
  }

  async function switchConversation(id) {
    if (streaming.value) return
    currentId.value = id
    const detail = await getConversation(id)
    messages.value = detail.messages.map((m) => ({ role: m.role, content: m.content }))
  }

  async function rename(id, title) {
    const updated = await renameConversation(id, title)
    const c = conversations.value.find((c) => c.id === id)
    if (c) c.title = updated.title
  }

  async function remove(id) {
    await deleteConversation(id)
    conversations.value = conversations.value.filter((c) => c.id !== id)
    if (currentId.value === id) {
      if (conversations.value.length) await switchConversation(conversations.value[0].id)
      else await newConversation()
    }
  }

  async function send(text) {
    const content = text.trim()
    if (!content || streaming.value || currentId.value == null) return

    const cid = currentId.value
    messages.value.push({ role: 'user', content })
    messages.value.push({ role: 'assistant', content: '' })
    const idx = messages.value.length - 1
    streaming.value = true

    await streamMessage(cid, {
      content,
      model: model.value,
      onToken: (t) => {
        messages.value[idx].content += t
      },
      onDone: (evt) => {
        // 首轮返回自动生成的标题，更新侧边栏
        if (evt && evt.title) {
          const c = conversations.value.find((c) => c.id === cid)
          if (c) c.title = evt.title
        }
      },
      onError: (err) => {
        messages.value[idx].content += `\n\n[出错] ${err.message}`
      },
    })

    bumpToTop(cid) // 有新活动，置顶
    streaming.value = false
  }

  function bumpToTop(id) {
    const i = conversations.value.findIndex((c) => c.id === id)
    if (i > 0) {
      const [c] = conversations.value.splice(i, 1)
      conversations.value.unshift(c)
    }
  }

  return {
    conversations,
    currentId,
    messages,
    streaming,
    model,
    availableModels,
    llmEnabled,
    currentUser,
    init,
    switchUser,
    newConversation,
    switchConversation,
    rename,
    remove,
    send,
  }
})
