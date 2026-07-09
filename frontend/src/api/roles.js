// 拉取后端可用角色列表。
export async function fetchRoles() {
  const res = await fetch('/api/roles')
  if (!res.ok) throw new Error('加载角色列表失败')
  return res.json() // { roles: [{id,name}], default }
}
