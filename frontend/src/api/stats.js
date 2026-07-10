import { authHeaders } from './user'

export async function getStats() {
  const res = await fetch('/api/stats', { headers: authHeaders() })
  if (!res.ok) throw new Error('加载统计失败')
  return res.json()
}
