// 客户端用户标识：存 localStorage，随每个请求带 X-User-Id 头。
// 轻量多用户方案（非真实鉴权），用于演示用户隔离。

const KEY = 'chatbot_user_id'

export function getUserId() {
  let id = localStorage.getItem(KEY)
  if (!id) {
    id = 'user-' + Math.random().toString(36).slice(2, 8)
    localStorage.setItem(KEY, id)
  }
  return id
}

export function setUserId(id) {
  localStorage.setItem(KEY, id)
}

export function authHeaders() {
  return { 'X-User-Id': getUserId() }
}
