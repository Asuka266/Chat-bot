// 会话管理接口 + 会话内流式发消息。
import { authHeaders } from './user'

// 逐帧读取 SSE 流并回调。
async function readSSE(res, { onToken, onDone, onError }) {
  if (!res.ok || !res.body) {
    onError?.(new Error(`请求失败：HTTP ${res.status}`))
    return
  }
  const reader = res.body.getReader()
  const decoder = new TextDecoder()
  let buffer = ''

  while (true) {
    const { value, done } = await reader.read()
    if (done) break
    buffer += decoder.decode(value, { stream: true })

    const frames = buffer.split('\n\n')
    buffer = frames.pop() ?? ''

    for (const frame of frames) {
      const line = frame.split('\n').find((l) => l.startsWith('data:'))
      if (!line) continue
      const payload = line.slice(5).trim()
      if (!payload) continue
      let evt
      try {
        evt = JSON.parse(payload)
      } catch {
        continue
      }
      if (evt.type === 'token') onToken?.(evt.content)
      else if (evt.type === 'done') onDone?.(evt)
      else if (evt.type === 'error') onError?.(new Error(evt.message))
    }
  }
}

export async function listConversations() {
  const res = await fetch('/api/conversations', { headers: authHeaders() })
  if (!res.ok) throw new Error('加载会话列表失败')
  return res.json()
}

export async function createConversation(roleId) {
  const res = await fetch('/api/conversations', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', ...authHeaders() },
    body: JSON.stringify({ role_id: roleId || undefined }),
  })
  if (!res.ok) throw new Error('新建会话失败')
  return res.json()
}

export async function getConversation(id) {
  const res = await fetch(`/api/conversations/${id}`, { headers: authHeaders() })
  if (!res.ok) throw new Error('加载会话失败')
  return res.json()
}

export async function renameConversation(id, title) {
  const res = await fetch(`/api/conversations/${id}`, {
    method: 'PATCH',
    headers: { 'Content-Type': 'application/json', ...authHeaders() },
    body: JSON.stringify({ title }),
  })
  if (!res.ok) throw new Error('重命名失败')
  return res.json()
}

export async function changeRole(id, roleId) {
  const res = await fetch(`/api/conversations/${id}`, {
    method: 'PATCH',
    headers: { 'Content-Type': 'application/json', ...authHeaders() },
    body: JSON.stringify({ role_id: roleId }),
  })
  if (!res.ok) throw new Error('切换角色失败')
  return res.json()
}

export async function deleteConversation(id) {
  const res = await fetch(`/api/conversations/${id}`, {
    method: 'DELETE',
    headers: authHeaders(),
  })
  if (!res.ok) throw new Error('删除失败')
}

export async function searchConversations(q) {
  const res = await fetch(`/api/conversations/search?q=${encodeURIComponent(q)}`, {
    headers: authHeaders(),
  })
  if (!res.ok) throw new Error('搜索失败')
  return res.json()
}

// 导出为 Markdown 并触发浏览器下载（带鉴权头，故用 fetch + blob）
export async function exportConversation(id) {
  const res = await fetch(`/api/conversations/${id}/export?format=md`, {
    headers: authHeaders(),
  })
  if (!res.ok) throw new Error('导出失败')
  const blob = await res.blob()
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = `conversation-${id}.md`
  document.body.appendChild(a)
  a.click()
  a.remove()
  URL.revokeObjectURL(url)
}

export async function streamMessage(conversationId, { content, model, onToken, onDone, onError }) {
  let res
  try {
    res = await fetch(`/api/conversations/${conversationId}/messages/stream`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', ...authHeaders() },
      body: JSON.stringify({ content, model: model || undefined }),
    })
  } catch (err) {
    onError?.(err)
    return
  }
  await readSSE(res, { onToken, onDone, onError })
}
