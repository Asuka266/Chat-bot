// 调用后端 SSE 流式对话接口，逐帧解析并回调。
//
// 后端每帧：data: {json}\n\n
//   {"type":"token","content":"..."} | {"type":"done"} | {"type":"error","message":"..."}

export async function streamChat(messages, { model, onToken, onDone, onError, signal } = {}) {
  let res
  try {
    res = await fetch('/api/chat/stream', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ messages, model: model || undefined }),
      signal,
    })
  } catch (err) {
    onError?.(err)
    return
  }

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

    // 按 SSE 帧分隔符切分，最后一段可能不完整，留在 buffer
    const frames = buffer.split('\n\n')
    buffer = frames.pop() ?? ''

    for (const frame of frames) {
      const dataLine = frame.split('\n').find((l) => l.startsWith('data:'))
      if (!dataLine) continue
      const payload = dataLine.slice(5).trim()
      if (!payload) continue

      let evt
      try {
        evt = JSON.parse(payload)
      } catch {
        continue
      }

      if (evt.type === 'token') onToken?.(evt.content)
      else if (evt.type === 'done') onDone?.()
      else if (evt.type === 'error') onError?.(new Error(evt.message))
    }
  }
}
