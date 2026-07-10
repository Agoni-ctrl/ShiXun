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
const normalizeRole = (role) => (role === 'admin' ? 'admin' : 'user')

const createAccountId = (role) => `${role}-${Date.now()}-${Math.floor(Math.random() * 10000)}`

const persistAccounts = (accounts) => {
  writeStorage(ACCOUNT_STORAGE_KEY, accounts)
  return accounts
}

const validateAccountPayload = ({ account, password = '', role }, accounts, currentId = '', requirePassword = true) => {
  const trimmedAccount = account.trim()
  const trimmedPassword = password.trim()
  const normalizedRole = normalizeRole(role)

  if (!trimmedAccount || (requirePassword && !trimmedPassword)) {
    return { ok: false, message: '请先填写完整账号和密码。' }
  }

  if (trimmedAccount.length < 3) {
    return { ok: false, message: '账号至少 3 个字符。' }
  }

  if (trimmedPassword && trimmedPassword.length < 6) {
    return { ok: false, message: '密码至少 6 位。' }
  }

  const normalized = normalizeAccount(trimmedAccount)
  const duplicated = accounts.some(
    (item) => item.id !== currentId && item.role === normalizedRole && normalizeAccount(item.account) === normalized,
  )

  if (duplicated) {
    return { ok: false, message: `${normalizedRole === 'admin' ? '管理员' : '用户'}账号已存在。` }
  }

  return {
    ok: true,
    account: trimmedAccount,
    password: trimmedPassword,
    role: normalizedRole,
  }
}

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

export const createAccount = ({ account, password, role = 'user', displayName = '' }) => {
  const accounts = getAccounts()
  const validation = validateAccountPayload({ account, password, role }, accounts)

  if (!validation.ok) {
    return validation
  }

  const now = Date.now()

  const newAccount = {
    id: createAccountId(validation.role),
    account: validation.account,
    password: validation.password,
    role: validation.role,
    displayName: displayName.trim() || validation.account,
    createdAt: now,
    updatedAt: now,
    lastLoginAt: null,
    loginCount: 0,
  }

  const nextAccounts = [newAccount, ...accounts]
  persistAccounts(nextAccounts)

  return { ok: true, message: '账号创建成功。', account: newAccount }
}

export const registerAccount = (payload) => {
  const result = createAccount(payload)

  if (!result.ok) {
    return result
  }

  return { ...result, message: '注册成功，请直接登录。' }
}

export const updateAccount = (id, payload) => {
  const accounts = getAccounts()
  const target = accounts.find((item) => item.id === id)

  if (!target) {
    return { ok: false, message: '未找到要修改的账号。' }
  }

  const nextRole = normalizeRole(payload.role ?? target.role)
  const validation = validateAccountPayload(
    {
      account: payload.account ?? target.account,
      password: payload.password || '',
      role: nextRole,
    },
    accounts,
    id,
    false,
  )

  if (!validation.ok) {
    return validation
  }

  const adminCount = accounts.filter((item) => item.role === 'admin').length
  if (target.role === 'admin' && nextRole !== 'admin' && adminCount <= 1) {
    return { ok: false, message: '至少需要保留一个管理员账号。' }
  }

  const updatedAccount = {
    ...target,
    account: validation.account,
    role: nextRole,
    displayName: (payload.displayName ?? target.displayName ?? '').trim() || validation.account,
    updatedAt: Date.now(),
  }

  if (validation.password) {
    updatedAccount.password = validation.password
  }

  const nextAccounts = accounts.map((item) => (item.id === id ? updatedAccount : item))
  persistAccounts(nextAccounts)

  const session = getSession()
  if (session?.id === id) {
    persistSession(updatedAccount)
  }

  return { ok: true, message: '账号修改成功。', account: updatedAccount }
}

export const deleteAccount = (id) => {
  const accounts = getAccounts()
  const target = accounts.find((item) => item.id === id)

  if (!target) {
    return { ok: false, message: '未找到要删除的账号。' }
  }

  if (target.role === 'admin' && accounts.filter((item) => item.role === 'admin').length <= 1) {
    return { ok: false, message: '至少需要保留一个管理员账号。' }
  }

  persistAccounts(accounts.filter((item) => item.id !== id))

  if (getSession()?.id === id) {
    clearSession()
  }

  return { ok: true, message: '账号删除成功。' }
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

  const now = Date.now()
  const activeAccount = {
    ...matched,
    lastLoginAt: now,
    loginCount: Number(matched.loginCount || 0) + 1,
  }
  persistAccounts(accounts.map((item) => (item.id === matched.id ? activeAccount : item)))

  return {
    ok: true,
    message: '登录成功。',
    session: persistSession(activeAccount),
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
