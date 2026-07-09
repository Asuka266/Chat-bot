// 拉取后端可用模型列表。
export async function fetchModels() {
  const res = await fetch('/api/models')
  if (!res.ok) throw new Error(`加载模型列表失败：HTTP ${res.status}`)
  return res.json() // { models: [{id,label}], default, llm_enabled }
}
