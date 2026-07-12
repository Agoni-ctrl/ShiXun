export const SESSION_STORAGE_KEY = 'rural-tour-session'
export const SESSION_TOKEN_STORAGE_KEY = 'rural-tour-session-token'
export const LEGACY_USER_STORAGE_KEY = 'rural-tour-user'

const API_BASE_URL = (import.meta.env.VITE_API_BASE_URL || '/api').replace(/\/$/, '')

const safeParse = (value, fallback) => {
  try {
    const parsed = JSON.parse(value)
    return parsed ?? fallback
  } catch {
    return fallback
  }
}

const writeStorage = (key, value) => {
  localStorage.setItem(key, JSON.stringify(value))
}

const removeStoredSession = () => {
  localStorage.removeItem(SESSION_STORAGE_KEY)
  localStorage.removeItem(SESSION_TOKEN_STORAGE_KEY)
  localStorage.removeItem(LEGACY_USER_STORAGE_KEY)
}

const getToken = () => localStorage.getItem(SESSION_TOKEN_STORAGE_KEY) || ''

const apiRequest = async (path, options = {}) => {
  const headers = new Headers(options.headers || {})
  const token = options.token ?? getToken()

  if (options.body && !headers.has('Content-Type')) {
    headers.set('Content-Type', 'application/json')
  }
  if (token) {
    headers.set('Authorization', `Bearer ${token}`)
  }

  let response
  try {
    response = await fetch(`${API_BASE_URL}${path}`, { ...options, headers })
  } catch {
    throw new Error('无法连接后端服务，请确认服务已启动。')
  }

  const result = await response.json().catch(() => ({}))
  if (!response.ok) {
    if (response.status === 401 && path !== '/auth/login') {
      removeStoredSession()
    }
    throw new Error(result.message || `请求失败（${response.status}）`)
  }
  return result
}

const persistSession = (user, token = getToken()) => {
  const session = {
    id: user.id,
    account: user.account,
    role: user.role,
    displayName: user.displayName || user.account,
    loginAt: Date.now(),
  }

  writeStorage(SESSION_STORAGE_KEY, session)
  if (token) {
    localStorage.setItem(SESSION_TOKEN_STORAGE_KEY, token)
  }

  if (user.role === 'user') {
    writeStorage(LEGACY_USER_STORAGE_KEY, session)
  } else {
    localStorage.removeItem(LEGACY_USER_STORAGE_KEY)
  }
  return session
}

const resultFromRequest = async (requestCall) => {
  try {
    return await requestCall()
  } catch (error) {
    return { ok: false, message: error.message || '操作失败，请稍后重试。' }
  }
}

export const loginAccount = (payload) =>
  resultFromRequest(async () => {
    const result = await apiRequest('/auth/login', {
      method: 'POST',
      token: '',
      body: JSON.stringify(payload),
    })
    return { ...result, session: persistSession(result.user, result.token) }
  })

export const registerAccount = (payload) =>
  resultFromRequest(() =>
    apiRequest('/auth/register', {
      method: 'POST',
      token: '',
      body: JSON.stringify(payload),
    }),
  )

export const fetchAccounts = async ({ search = '', role = 'all' } = {}) => {
  const parameters = new URLSearchParams()
  if (search.trim()) parameters.set('search', search.trim())
  if (role !== 'all') parameters.set('role', role)
  const query = parameters.toString()
  const result = await apiRequest(`/admin/users${query ? `?${query}` : ''}`)
  return result.users
}

export const fetchAccountStats = async () => {
  const result = await apiRequest('/admin/users/stats')
  return result.stats
}

export const createAccount = (payload) =>
  resultFromRequest(async () => {
    const result = await apiRequest('/admin/users', {
      method: 'POST',
      body: JSON.stringify(payload),
    })
    return { ...result, account: result.user }
  })

export const updateAccount = (id, payload) =>
  resultFromRequest(async () => {
    const result = await apiRequest(`/admin/users/${id}`, {
      method: 'PUT',
      body: JSON.stringify(payload),
    })
    return { ...result, account: result.user }
  })

export const deleteAccount = (id) =>
  resultFromRequest(() => apiRequest(`/admin/users/${id}`, { method: 'DELETE' }))

export const updateStoredSession = (user) => persistSession(user)

export const validateSession = async () => {
  if (!getToken()) {
    removeStoredSession()
    return null
  }
  try {
    const result = await apiRequest('/auth/me')
    return persistSession(result.user)
  } catch {
    removeStoredSession()
    return null
  }
}

export const getSession = () => safeParse(localStorage.getItem(SESSION_STORAGE_KEY), null)

export const isAuthenticated = () => Boolean(getSession() && getToken())

export const hasRole = (role) => getSession()?.role === role

export const clearSession = () => {
  const token = getToken()
  removeStoredSession()
  if (token) {
    apiRequest('/auth/logout', { method: 'POST', token }).catch(() => {})
  }
}

export const getDefaultRedirect = (role) => (role === 'admin' ? '/admin' : '/home')
