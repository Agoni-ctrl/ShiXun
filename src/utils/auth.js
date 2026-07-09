export const ACCOUNT_STORAGE_KEY = 'rural-tour-accounts'
export const SESSION_STORAGE_KEY = 'rural-tour-session'
export const LEGACY_USER_STORAGE_KEY = 'rural-tour-user'

const seedAccounts = [
  {
    id: 'seed-user-1',
    account: 'traveler01',
    password: '123456',
    role: 'user',
    displayName: '乡野旅人',
    createdAt: Date.now(),
  },
  {
    id: 'seed-admin-1',
    account: 'admin01',
    password: '123456',
    role: 'admin',
    displayName: '平台管理员',
    createdAt: Date.now(),
  },
]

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

const normalizeAccount = (account) => account.trim().toLowerCase()

export const getAccounts = () => {
  const stored = safeParse(localStorage.getItem(ACCOUNT_STORAGE_KEY), [])
  const list = Array.isArray(stored) ? stored : []

  if (!list.length) {
    writeStorage(ACCOUNT_STORAGE_KEY, seedAccounts)
    return [...seedAccounts]
  }

  const missingSeeds = seedAccounts.filter(
    (seed) => !list.some((item) => item.account === seed.account && item.role === seed.role),
  )

  if (missingSeeds.length) {
    const merged = [...list, ...missingSeeds]
    writeStorage(ACCOUNT_STORAGE_KEY, merged)
    return merged
  }

  return list
}

export const registerAccount = ({ account, password, role, displayName = '' }) => {
  const trimmedAccount = account.trim()
  const trimmedPassword = password.trim()

  if (!trimmedAccount || !trimmedPassword) {
    return { ok: false, message: '请先填写完整账号和密码。' }
  }

  if (trimmedAccount.length < 3) {
    return { ok: false, message: '账号至少 3 个字符。' }
  }

  if (trimmedPassword.length < 6) {
    return { ok: false, message: '密码至少 6 位。' }
  }

  const accounts = getAccounts()
  const normalized = normalizeAccount(trimmedAccount)
  const duplicated = accounts.some((item) => item.role === role && normalizeAccount(item.account) === normalized)

  if (duplicated) {
    return { ok: false, message: `${role === 'admin' ? '管理员' : '用户'}账号已存在。` }
  }

  const newAccount = {
    id: `${role}-${Date.now()}`,
    account: trimmedAccount,
    password: trimmedPassword,
    role,
    displayName: displayName.trim() || trimmedAccount,
    createdAt: Date.now(),
  }

  const nextAccounts = [newAccount, ...accounts]
  writeStorage(ACCOUNT_STORAGE_KEY, nextAccounts)

  return { ok: true, message: '注册成功，请直接登录。', account: newAccount }
}

export const persistSession = (account) => {
  const session = {
    id: account.id,
    account: account.account,
    role: account.role,
    displayName: account.displayName || account.account,
    loginAt: Date.now(),
  }

  writeStorage(SESSION_STORAGE_KEY, session)

  if (account.role === 'user') {
    writeStorage(LEGACY_USER_STORAGE_KEY, {
      account: account.account,
      displayName: account.displayName || account.account,
      role: account.role,
      loginAt: session.loginAt,
    })
  } else {
    localStorage.removeItem(LEGACY_USER_STORAGE_KEY)
  }

  return session
}

export const loginAccount = ({ account, password, role }) => {
  const trimmedAccount = account.trim()
  const trimmedPassword = password.trim()

  if (!trimmedAccount || !trimmedPassword) {
    return { ok: false, message: '请输入账号和密码后再登录。' }
  }

  const accounts = getAccounts()
  const normalized = normalizeAccount(trimmedAccount)
  const matched = accounts.find(
    (item) => item.role === role && normalizeAccount(item.account) === normalized && item.password === trimmedPassword,
  )

  if (!matched) {
    return { ok: false, message: '账号、密码或登录类型不匹配。' }
  }

  return {
    ok: true,
    message: '登录成功。',
    session: persistSession(matched),
  }
}

export const getSession = () => safeParse(localStorage.getItem(SESSION_STORAGE_KEY), null)

export const isAuthenticated = () => Boolean(getSession())

export const hasRole = (role) => getSession()?.role === role

export const clearSession = () => {
  localStorage.removeItem(SESSION_STORAGE_KEY)
  localStorage.removeItem(LEGACY_USER_STORAGE_KEY)
}

export const getDefaultRedirect = (role) => (role === 'admin' ? '/admin' : '/home')
