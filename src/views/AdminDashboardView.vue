<script setup>
import { computed, onBeforeUnmount, onMounted, reactive, ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import {
  clearSession,
  createAccount,
  deleteAccount,
  fetchAccounts,
  fetchAccountStats,
  getSession,
  updateAccount,
  updateStoredSession,
} from '../utils/auth'

const router = useRouter()

const COMMUNITY_STORAGE_KEY = 'rural_tour_community_posts'

const adminSession = getSession() || {}
const accounts = ref([])
const communityPosts = JSON.parse(localStorage.getItem(COMMUNITY_STORAGE_KEY) || '[]')

const activeSection = ref('dashboard')
const accountMode = ref('create')
const accountFeedback = ref('')
const accountError = ref('')
const accountSearch = ref('')
const accountRoleFilter = ref('all')
const accountDialogOpen = ref(false)
const accountLoading = ref(false)
const accountSubmitting = ref(false)
const accountStats = reactive({
  total: 0,
  users: 0,
  admins: 0,
  activeSessions: 0,
  loginsToday: 0,
  totalLogins: 0,
})
const deleteDialog = reactive({
  open: false,
  type: 'danger',
  title: '',
  message: '',
  confirmText: '确认删除',
  cancelText: '取消',
  account: null,
})
const accountForm = reactive({
  id: '',
  account: '',
  password: '',
  displayName: '',
  role: 'user',
})

const navItems = [
  { key: 'dashboard', label: '仪表盘' },
  { key: 'users', label: '用户管理' },
  { key: 'recommend', label: '乡村推荐管理' },
  { key: 'community', label: '乡野社区管理' },
]

const adminName = computed(() => adminSession.displayName || adminSession.account || '平台管理员')
const adminAccount = computed(() => adminSession.account || 'admin01')
const allPosts = computed(() => [...communityPosts])
const latestAccounts = computed(() =>
  [...accounts.value].sort((a, b) => new Date(b.createdAt || 0) - new Date(a.createdAt || 0)),
)
const filteredAccounts = computed(() => latestAccounts.value)
const latestUsers = computed(() => latestAccounts.value.filter((item) => item.role === 'user').slice(0, 6))
const hotPosts = computed(() => [...allPosts.value].sort((a, b) => (b.likes || 0) - (a.likes || 0)).slice(0, 6))
const latestPosts = computed(() => [...allPosts.value].slice(0, 8))
const communityCategories = computed(() => {
  const map = new Map()
  allPosts.value.forEach((post) => {
    const key = post.category || '未分类'
    map.set(key, (map.get(key) || 0) + 1)
  })
  return [...map.entries()].map(([label, count]) => ({ label, count }))
})

const recommendationRows = computed(() => {
  const source = hotPosts.value.length ? hotPosts.value : latestPosts.value
  return source.slice(0, 6).map((post, index) => ({
    id: post.id,
    title: post.title,
    scene: post.category || '乡村推荐',
    location: post.location || '乡旅内容池',
    heat: (post.likes || 0) + (post.favorites || 0) + (post.shares || 0),
    status: index < 3 ? '推荐中' : '待调整',
  }))
})

const dashboardCards = computed(() => [
  { label: '用户总数', value: `${accountStats.users}`, note: '前台访问账号', accent: 'sky' },
  { label: '管理员账号', value: `${accountStats.admins}`, note: '后台可登录角色', accent: 'leaf' },
  { label: '推荐内容', value: `${recommendationRows.value.length}`, note: '当前推荐位样本', accent: 'amber' },
  { label: '社区帖子', value: `${allPosts.value.length}`, note: '来自乡野社区', accent: 'coral' },
])

const dashboardPanels = computed(() => [
  {
    title: '最近注册用户',
    caption: `${latestUsers.value.length} 个账号`,
    rows: latestUsers.value.map((item) => ({
      primary: item.account,
      secondary: item.displayName || item.account,
      meta: formatDate(item.createdAt),
      tag: '用户',
    })),
  },
  {
    title: '最近社区动态',
    caption: `${latestPosts.value.length} 条内容`,
    rows: latestPosts.value.slice(0, 5).map((post) => ({
      primary: post.title,
      secondary: post.author || '游客用户',
      meta: `${post.likes || 0} 赞 · ${post.comments || 0} 评`,
      tag: post.category || '社区',
    })),
  },
])

const communityStats = computed(() => ({
  posts: allPosts.value.length,
  comments: allPosts.value.reduce((sum, post) => sum + Number(post.comments || 0), 0),
  likes: allPosts.value.reduce((sum, post) => sum + Number(post.likes || 0), 0),
  shares: allPosts.value.reduce((sum, post) => sum + Number(post.shares || 0), 0),
}))

const formatDate = (value) => {
  if (!value) return '刚刚更新'
  return new Date(value).toLocaleString('zh-CN', {
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit',
  })
}

const roleLabel = (role) => (role === 'admin' ? '管理员' : '用户')
const modeLabel = computed(() => (accountMode.value === 'edit' ? '编辑账号' : '新增账号'))
const sectionTitleMap = {
  dashboard: '仪表盘',
  users: '用户管理',
  recommend: '乡村推荐管理',
  community: '乡野社区管理',
}
const sectionNoteMap = {
  dashboard: '把账号、推荐内容和社区互动放在一个工作台里查看。',
  users: '统一查看账号结构、角色分布和最近注册情况。',
  recommend: '围绕乡村推荐位整理内容池、场景和热度。',
  community: '聚焦社区帖子、互动数据和内容分布。',
}

const switchSection = (key) => {
  activeSection.value = key
}

let accountRequestId = 0
let accountSearchTimer = null

const refreshAccounts = async () => {
  const requestId = ++accountRequestId
  accountLoading.value = true
  try {
    const result = await fetchAccounts({
      search: accountSearch.value,
      role: accountRoleFilter.value,
    })
    if (requestId === accountRequestId) {
      accounts.value = result
      accountError.value = ''
    }
  } catch (error) {
    if (requestId === accountRequestId) {
      accountError.value = error.message || '账号列表加载失败。'
    }
  } finally {
    if (requestId === accountRequestId) {
      accountLoading.value = false
    }
  }
}

const refreshAccountStats = async () => {
  try {
    Object.assign(accountStats, await fetchAccountStats())
  } catch (error) {
    accountError.value = error.message || '统计数据加载失败。'
  }
}

const resetAccountForm = () => {
  accountMode.value = 'create'
  accountForm.id = ''
  accountForm.account = ''
  accountForm.password = ''
  accountForm.displayName = ''
  accountForm.role = 'user'
  accountFeedback.value = ''
  accountError.value = ''
}

const openCreateAccountDialog = () => {
  resetAccountForm()
  accountDialogOpen.value = true
}

const closeAccountDialog = () => {
  accountDialogOpen.value = false
  resetAccountForm()
}

const editAccount = (item) => {
  accountMode.value = 'edit'
  accountForm.id = item.id
  accountForm.account = item.account
  accountForm.password = ''
  accountForm.displayName = item.displayName || item.account
  accountForm.role = item.role
  accountFeedback.value = ''
  accountError.value = ''
  accountDialogOpen.value = true
}

const closeDeleteDialog = () => {
  deleteDialog.open = false
  deleteDialog.type = 'danger'
  deleteDialog.title = ''
  deleteDialog.message = ''
  deleteDialog.confirmText = '确认删除'
  deleteDialog.cancelText = '取消'
  deleteDialog.account = null
}

const getDeleteBlockedMessage = (item) => {
  if (item.id === adminSession.id) {
    return '当前登录的管理员账号不能直接删除，请先切换到其他管理员账号后再操作。'
  }

  if (item.role === 'admin' && accountStats.admins <= 1) {
    return '至少需要保留一个管理员账号，请先新增其他管理员后再删除该账号。'
  }

  return ''
}

const submitAccount = async () => {
  if (accountSubmitting.value) return
  const payload = {
    account: accountForm.account,
    password: accountForm.password,
    displayName: accountForm.displayName,
    role: accountForm.role,
  }

  if (accountMode.value === 'edit' && accountForm.id === adminSession.id && payload.role !== 'admin') {
    accountError.value = '不能把当前登录的管理员账号改成普通用户。'
    accountFeedback.value = ''
    return
  }

  accountSubmitting.value = true
  const result = await (
    accountMode.value === 'edit' ? updateAccount(accountForm.id, payload) : createAccount(payload)
  )
  accountSubmitting.value = false

  if (!result.ok) {
    accountError.value = result.message
    accountFeedback.value = ''
    return
  }

  if (result.account?.id === adminSession.id) {
    adminSession.account = result.account.account
    adminSession.displayName = result.account.displayName
    adminSession.role = result.account.role
    updateStoredSession(result.account)
  }

  await Promise.all([refreshAccounts(), refreshAccountStats()])
  accountDialogOpen.value = false
  resetAccountForm()
  accountFeedback.value = result.message
  accountError.value = ''
}

const removeAccount = (item) => {
  const blockedMessage = getDeleteBlockedMessage(item)

  accountError.value = ''
  accountFeedback.value = ''
  deleteDialog.open = true
  deleteDialog.type = blockedMessage ? 'notice' : 'danger'
  deleteDialog.title = blockedMessage ? '无法删除账号' : '确认删除账号'
  deleteDialog.message =
    blockedMessage || '删除后该账号将无法继续登录，账号资料会从数据库中移除，历史登录记录仍用于安全审计。'
  deleteDialog.confirmText = blockedMessage ? '知道了' : '确认删除'
  deleteDialog.cancelText = blockedMessage ? '' : '取消'
  deleteDialog.account = item
}

const confirmDeleteAccount = async () => {
  const target = deleteDialog.account

  if (!target || deleteDialog.type !== 'danger') {
    closeDeleteDialog()
    return
  }

  const result = await deleteAccount(target.id)

  if (!result.ok) {
    deleteDialog.type = 'notice'
    deleteDialog.title = '删除失败'
    deleteDialog.message = result.message
    deleteDialog.confirmText = '知道了'
    deleteDialog.cancelText = ''
    accountError.value = result.message
    accountFeedback.value = ''
    return
  }

  if (accountForm.id === target.id) {
    resetAccountForm()
  }

  await Promise.all([refreshAccounts(), refreshAccountStats()])
  accountFeedback.value = result.message
  accountError.value = ''
  closeDeleteDialog()
}

const logout = () => {
  clearSession()
  router.push('/login')
}

watch([accountSearch, accountRoleFilter], () => {
  window.clearTimeout(accountSearchTimer)
  accountSearchTimer = window.setTimeout(refreshAccounts, 250)
})

onMounted(() => {
  Promise.all([refreshAccounts(), refreshAccountStats()])
})

onBeforeUnmount(() => {
  window.clearTimeout(accountSearchTimer)
})
</script>

<template>
  <main class="admin-console-shell">
    <aside class="admin-sidebar">
      <div class="admin-sidebar__brand">
        <span class="admin-sidebar__mark">知</span>
        <div>
          <strong>管理后台</strong>
        </div>
      </div>

      <nav class="admin-sidebar__nav" aria-label="后台导航">
        <button
          v-for="item in navItems"
          :key="item.key"
          type="button"
          class="admin-nav-item"
          :class="{ 'admin-nav-item--active': activeSection === item.key }"
          @click="switchSection(item.key)"
        >
          <span class="admin-nav-item__icon">{{ item.label.slice(0, 1) }}</span>
          <div>
            <strong>{{ item.label }}</strong>
          </div>
        </button>
      </nav>

      <section class="admin-sidebar__card">
        <span>当前身份</span>
        <strong>{{ adminName }}</strong>
        <small>{{ adminAccount }} · 超级管理员</small>
      </section>
    </aside>

    <section class="admin-workspace">
      <header class="admin-topbar">
        <div>
          <p class="admin-topbar__eyebrow">乡村旅行业务后台</p>
          <h1>{{ sectionTitleMap[activeSection] }}</h1>
          <span>{{ sectionNoteMap[activeSection] }}</span>
        </div>

        <div class="admin-topbar__actions">
          <div class="admin-topbar__user">
            <span>{{ adminName.slice(0, 1) }}</span>
            <div>
              <strong>{{ adminName }}</strong>
              <small>超级管理员</small>
            </div>
          </div>
          <button type="button" class="ghost-btn" @click="router.push('/login')">返回登录</button>
          <button type="button" class="primary-btn" @click="logout">退出后台</button>
        </div>
      </header>

      <div class="admin-content">
        <template v-if="activeSection === 'dashboard'">
          <section class="admin-card-grid">
            <article
              v-for="card in dashboardCards"
              :key="card.label"
              class="admin-stat-card"
              :class="`admin-stat-card--${card.accent}`"
            >
              <div>
                <strong>{{ card.value }}</strong>
                <h3>{{ card.label }}</h3>
                <p>{{ card.note }}</p>
              </div>
              <span class="admin-stat-card__badge">{{ card.label.slice(0, 2) }}</span>
            </article>
          </section>

          <section class="admin-panel-grid admin-panel-grid--dashboard">
            <article v-for="panel in dashboardPanels" :key="panel.title" class="admin-surface-panel">
              <header class="admin-surface-panel__head">
                <div>
                  <strong>{{ panel.title }}</strong>
                  <span>{{ panel.caption }}</span>
                </div>
              </header>

              <div class="admin-list-table">
                <div v-for="row in panel.rows" :key="`${panel.title}-${row.primary}`" class="admin-list-table__row">
                  <div>
                    <strong>{{ row.primary }}</strong>
                    <p>{{ row.secondary }}</p>
                  </div>
                  <span>{{ row.meta }}</span>
                  <i>{{ row.tag }}</i>
                </div>
              </div>
            </article>
          </section>
        </template>

        <template v-else-if="activeSection === 'users'">
          <section class="admin-card-grid admin-card-grid--compact admin-account-metrics">
            <article class="admin-metric-card admin-metric-card--total">
              <span class="admin-metric-card__icon">账</span>
              <div>
                <strong>{{ accountStats.total }}</strong>
                <span>账号总量</span>
                <small>全部可登录账号</small>
              </div>
            </article>
            <article class="admin-metric-card admin-metric-card--user">
              <span class="admin-metric-card__icon">用</span>
              <div>
                <strong>{{ accountStats.users }}</strong>
                <span>用户账号</span>
                <small>前台旅行用户</small>
              </div>
            </article>
            <article class="admin-metric-card admin-metric-card--admin">
              <span class="admin-metric-card__icon">管</span>
              <div>
                <strong>{{ accountStats.admins }}</strong>
                <span>管理员账号</span>
                <small>后台操作人员</small>
              </div>
            </article>
            <article class="admin-metric-card admin-metric-card--chat">
              <span class="admin-metric-card__icon">会</span>
              <div>
                <strong>{{ accountStats.activeSessions }}</strong>
                <span>活跃会话</span>
                <small>今日成功登录 {{ accountStats.loginsToday }} 次</small>
              </div>
            </article>
          </section>

          <section class="admin-panel-grid admin-panel-grid--users">
            <article class="admin-surface-panel admin-surface-panel--wide">
              <header class="admin-surface-panel__head admin-surface-panel__head--stack admin-account-list-head">
                <div>
                  <strong>账号列表</strong>
                  <span>支持查询、新增、编辑和删除，当前共 {{ filteredAccounts.length }} 条结果</span>
                </div>
              </header>

              <p v-if="accountError" class="admin-account-message admin-account-message--error">{{ accountError }}</p>
              <p v-else-if="accountFeedback" class="admin-account-message admin-account-message--success">{{ accountFeedback }}</p>

              <div class="admin-account-toolbar">
                <div class="admin-account-tools">
                  <label class="admin-account-search">
                    <span aria-hidden="true"></span>
                    <input v-model.trim="accountSearch" type="search" placeholder="搜索账号或昵称" aria-label="搜索账号或昵称" />
                  </label>
                  <label class="admin-account-filter">
                    <select v-model="accountRoleFilter" aria-label="筛选角色">
                      <option value="all">全部角色</option>
                      <option value="user">用户</option>
                      <option value="admin">管理员</option>
                    </select>
                  </label>
                  <button type="button" class="admin-add-account-btn" @click="openCreateAccountDialog">
                    <span aria-hidden="true">+</span>
                    新增账号
                  </button>
                </div>
              </div>

              <div class="admin-table-grid admin-table-grid--accounts">
                <div class="admin-table-grid__head">
                  <span>账号</span>
                  <span>昵称</span>
                  <span>角色</span>
                  <span>最近登录</span>
                  <span>创建时间</span>
                  <span>操作</span>
                </div>
                <div v-for="item in filteredAccounts" :key="item.id" class="admin-table-grid__row">
                  <span class="admin-account-identity">
                    <i>{{ (item.displayName || item.account).slice(0, 1) }}</i>
                    <b>{{ item.account }}</b>
                  </span>
                  <span>{{ item.displayName || item.account }}</span>
                  <span :class="['admin-role-pill', `admin-role-pill--${item.role}`]">
                    {{ roleLabel(item.role) }}
                  </span>
                  <span class="admin-login-cell">
                    <b>{{ item.lastLoginAt ? formatDate(item.lastLoginAt) : '尚未登录' }}</b>
                    <small>登录 {{ item.loginCount || 0 }} 次</small>
                  </span>
                  <span>{{ formatDate(item.createdAt) }}</span>
                  <span class="admin-row-actions">
                    <button type="button" @click="editAccount(item)">编辑</button>
                    <button type="button" class="admin-row-actions__danger" @click.stop="removeAccount(item)">删除</button>
                  </span>
                </div>
                <div v-if="accountLoading" class="admin-table-grid__empty">正在加载账号...</div>
                <div v-else-if="!filteredAccounts.length" class="admin-table-grid__empty">暂无匹配账号</div>
              </div>
            </article>
          </section>
        </template>

        <template v-else-if="activeSection === 'recommend'">
          <section class="admin-panel-grid">
            <article class="admin-surface-panel admin-surface-panel--wide">
              <header class="admin-surface-panel__head">
                <div>
                  <strong>推荐内容池</strong>
                  <span>从当前业务内容里提炼推荐管理视角</span>
                </div>
              </header>

              <div class="admin-table-grid admin-table-grid--recommend">
                <div class="admin-table-grid__head">
                  <span>推荐标题</span>
                  <span>场景分类</span>
                  <span>地点</span>
                  <span>热度</span>
                  <span>状态</span>
                </div>
                <div v-for="item in recommendationRows" :key="item.id" class="admin-table-grid__row">
                  <span>{{ item.title }}</span>
                  <span>{{ item.scene }}</span>
                  <span>{{ item.location }}</span>
                  <span>{{ item.heat }}</span>
                  <span><b :class="['admin-status-pill', item.status === '推荐中' ? 'admin-status-pill--active' : '']">{{ item.status }}</b></span>
                </div>
              </div>
            </article>

            <article class="admin-surface-panel">
              <header class="admin-surface-panel__head">
                <div>
                  <strong>分类覆盖</strong>
                  <span>当前推荐内容主要来源</span>
                </div>
              </header>

              <div class="admin-tag-stack">
                <div v-for="item in communityCategories" :key="item.label" class="admin-tag-stack__row">
                  <strong>{{ item.label }}</strong>
                  <span>{{ item.count }} 条</span>
                </div>
              </div>
            </article>
          </section>
        </template>

        <template v-else>
          <section class="admin-card-grid admin-card-grid--compact">
            <article class="admin-metric-card">
              <strong>{{ communityStats.posts }}</strong>
              <span>帖子总数</span>
            </article>
            <article class="admin-metric-card">
              <strong>{{ communityStats.comments }}</strong>
              <span>评论总量</span>
            </article>
            <article class="admin-metric-card">
              <strong>{{ communityStats.likes }}</strong>
              <span>累计点赞</span>
            </article>
            <article class="admin-metric-card">
              <strong>{{ communityStats.shares }}</strong>
              <span>累计分享</span>
            </article>
          </section>

          <section class="admin-panel-grid">
            <article class="admin-surface-panel admin-surface-panel--wide">
              <header class="admin-surface-panel__head">
                <div>
                  <strong>社区内容列表</strong>
                  <span>按当前前台数据同步展示，不修改原有接口逻辑</span>
                </div>
              </header>

              <div class="admin-table-grid admin-table-grid--community">
                <div class="admin-table-grid__head">
                  <span>标题</span>
                  <span>作者</span>
                  <span>分类</span>
                  <span>互动</span>
                </div>
                <div v-for="post in latestPosts" :key="post.id" class="admin-table-grid__row">
                  <span>{{ post.title }}</span>
                  <span>{{ post.author || '游客用户' }}</span>
                  <span>{{ post.category || '乡野社区' }}</span>
                  <span>{{ post.likes || 0 }} 赞 / {{ post.comments || 0 }} 评 / {{ post.shares || 0 }} 分享</span>
                </div>
              </div>
            </article>

            <article class="admin-surface-panel">
              <header class="admin-surface-panel__head">
                <div>
                  <strong>热帖观察</strong>
                  <span>优先关注传播快的内容</span>
                </div>
              </header>

              <div class="admin-tag-stack">
                <div v-for="post in hotPosts" :key="post.id" class="admin-post-brief">
                  <strong>{{ post.title }}</strong>
                  <span>{{ post.author || '游客用户' }} · {{ post.likes || 0 }} 赞</span>
                </div>
              </div>
            </article>
          </section>
        </template>
      </div>
    </section>
  </main>

  <Teleport to="body">
    <div v-if="accountDialogOpen" class="admin-dialog-backdrop" @click.self="closeAccountDialog">
      <section class="admin-account-dialog" role="dialog" aria-modal="true" :aria-label="modeLabel">
        <button type="button" class="admin-delete-dialog__close" aria-label="关闭弹窗" @click="closeAccountDialog">
          <span aria-hidden="true">×</span>
        </button>

        <header class="admin-account-dialog__head">
          <div>
            <strong>{{ modeLabel }}</strong>
            <span>{{ accountMode === 'edit' ? '留空密码表示不修改密码' : '创建后账号可立即用于登录' }}</span>
          </div>
          <i>{{ accountMode === 'edit' ? 'EDIT' : 'NEW' }}</i>
        </header>

        <form class="admin-account-form" @submit.prevent="submitAccount">
          <label class="admin-account-field">
            <span>账号</span>
            <input v-model.trim="accountForm.account" type="text" placeholder="例如 traveler02" />
          </label>

          <label class="admin-account-field">
            <span>昵称</span>
            <input v-model.trim="accountForm.displayName" type="text" placeholder="例如 乡野体验官" />
          </label>

          <label class="admin-account-field">
            <span>{{ accountMode === 'edit' ? '新密码' : '密码' }}</span>
            <input
              v-model.trim="accountForm.password"
              type="password"
              :placeholder="accountMode === 'edit' ? '不修改可留空' : '至少 6 位'"
            />
          </label>

          <label class="admin-account-field">
            <span>角色</span>
            <select v-model="accountForm.role">
              <option value="user">用户</option>
              <option value="admin">管理员</option>
            </select>
          </label>

          <p v-if="accountError" class="admin-account-message admin-account-message--error">{{ accountError }}</p>

          <div class="admin-account-form__actions">
            <button type="submit" class="primary-btn" :disabled="accountSubmitting">
              {{ accountSubmitting ? '提交中...' : accountMode === 'edit' ? '保存修改' : '新增账号' }}
            </button>
            <button type="button" class="ghost-btn" @click="closeAccountDialog">取消</button>
          </div>
        </form>
      </section>
    </div>
  </Teleport>

  <Teleport to="body">
    <div v-if="deleteDialog.open" class="admin-dialog-backdrop" @click.self="closeDeleteDialog">
      <section class="admin-delete-dialog" role="dialog" aria-modal="true" :aria-label="deleteDialog.title">
        <button type="button" class="admin-delete-dialog__close" aria-label="关闭弹窗" @click="closeDeleteDialog">
          <span aria-hidden="true">×</span>
        </button>

        <header class="admin-delete-dialog__head">
          <span :class="['admin-delete-dialog__mark', `admin-delete-dialog__mark--${deleteDialog.type}`]">
            {{ deleteDialog.type === 'danger' ? '删' : '!' }}
          </span>
          <div>
            <strong>{{ deleteDialog.title }}</strong>
            <p>{{ deleteDialog.message }}</p>
          </div>
        </header>

        <div v-if="deleteDialog.account" class="admin-delete-dialog__account">
          <span>
            <small>账号</small>
            <b>{{ deleteDialog.account.account }}</b>
          </span>
          <span>
            <small>昵称</small>
            <b>{{ deleteDialog.account.displayName || deleteDialog.account.account }}</b>
          </span>
          <span>
            <small>角色</small>
            <b>{{ roleLabel(deleteDialog.account.role) }}</b>
          </span>
        </div>

        <footer class="admin-delete-dialog__actions">
          <button
            v-if="deleteDialog.cancelText"
            type="button"
            class="ghost-btn"
            @click="closeDeleteDialog"
          >
            {{ deleteDialog.cancelText }}
          </button>
          <button
            type="button"
            :class="deleteDialog.type === 'danger' ? 'admin-delete-dialog__danger-btn' : 'primary-btn'"
            @click="confirmDeleteAccount"
          >
            {{ deleteDialog.confirmText }}
          </button>
        </footer>
      </section>
    </div>
  </Teleport>
</template>

<style scoped>
.admin-console-shell {
  min-height: 100vh;
  display: grid;
  grid-template-columns: 248px minmax(0, 1fr);
  background:
    linear-gradient(180deg, rgba(255, 253, 249, 0.98), rgba(243, 246, 237, 0.96)),
    linear-gradient(120deg, rgba(122, 166, 173, 0.08), transparent 32%),
    linear-gradient(300deg, rgba(217, 137, 91, 0.08), transparent 24%);
}

.admin-sidebar {
  display: grid;
  align-content: start;
  gap: 1.25rem;
  padding: 1.1rem 1rem;
  border-right: 1px solid rgba(220, 210, 191, 0.72);
  background:
    radial-gradient(circle at 100% 0%, rgba(229, 237, 216, 0.12), transparent 22%),
    linear-gradient(180deg, #4a6242 0%, #58724e 100%);
  color: rgba(255, 253, 249, 0.92);
}

.admin-sidebar__brand {
  display: flex;
  align-items: center;
  gap: 0.85rem;
  min-height: 72px;
  padding: 0.9rem 0.85rem;
  border-radius: 18px;
  background: rgba(255, 253, 249, 0.09);
}

.admin-sidebar__mark {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 44px;
  height: 44px;
  border-radius: 14px;
  background: rgba(255, 253, 249, 0.14);
  font-size: 1.25rem;
  font-weight: 900;
}

.admin-sidebar__brand strong,
.admin-nav-item strong,
.admin-sidebar__card strong,
.admin-topbar h1,
.admin-stat-card strong,
.admin-stat-card h3,
.admin-surface-panel__head strong,
.admin-list-table__row strong,
.admin-metric-card strong,
.admin-tag-stack__row strong,
.admin-post-brief strong,
.admin-table-grid__head {
  color: var(--title);
  font-weight: 900;
}

.admin-sidebar__brand strong,
.admin-nav-item strong,
.admin-sidebar__card strong {
  color: #fffdf9;
}

.admin-sidebar__brand small,
.admin-nav-item small,
.admin-sidebar__card small {
  color: rgba(255, 253, 249, 0.62);
}

.admin-sidebar__nav {
  display: grid;
  gap: 0.55rem;
}

.admin-nav-item {
  display: grid;
  grid-template-columns: 38px minmax(0, 1fr);
  gap: 0.8rem;
  align-items: center;
  min-height: 68px;
  padding: 0.8rem 0.85rem;
  border-radius: 18px;
  color: rgba(255, 253, 249, 0.88);
  text-align: left;
}

.admin-nav-item__icon {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 38px;
  height: 38px;
  border-radius: 12px;
  background: rgba(255, 253, 249, 0.1);
  font-weight: 900;
}

.admin-nav-item--active {
  background: rgba(255, 253, 249, 0.1);
  box-shadow: inset 0 0 0 1px rgba(255, 253, 249, 0.08);
}

.admin-nav-item--active .admin-nav-item__icon {
  background: rgba(229, 237, 216, 0.24);
}

.admin-sidebar__card {
  display: grid;
  gap: 0.32rem;
  padding: 1rem 0.9rem;
  border-radius: 18px;
  background: rgba(255, 253, 249, 0.09);
}

.admin-sidebar__card span,
.admin-topbar__eyebrow,
.admin-topbar span,
.admin-stat-card p,
.admin-surface-panel__head span,
.admin-list-table__row p,
.admin-list-table__row span,
.admin-metric-card span,
.admin-post-brief span,
.admin-tag-stack__row span,
.admin-table-grid__row,
.admin-topbar__user small {
  color: var(--text-soft);
}

.admin-workspace {
  display: grid;
  grid-template-rows: auto minmax(0, 1fr);
}

.admin-topbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 1.5rem;
  padding: 1.35rem 1.5rem 1.15rem;
  border-bottom: 1px solid rgba(220, 210, 191, 0.72);
  background: rgba(255, 253, 249, 0.88);
  backdrop-filter: blur(10px);
}

.admin-topbar__eyebrow {
  margin-bottom: 0.35rem;
  font-size: 0.8rem;
  font-weight: 800;
  letter-spacing: 0.08em;
  text-transform: uppercase;
}

.admin-topbar h1 {
  font-size: clamp(1.6rem, 2vw, 2rem);
  line-height: 1.15;
}

.admin-topbar__actions {
  display: flex;
  align-items: center;
  gap: 0.75rem;
}

.admin-topbar__user {
  display: flex;
  align-items: center;
  gap: 0.7rem;
  min-height: 52px;
  padding: 0.45rem 0.7rem;
  border: 1px solid rgba(220, 210, 191, 0.72);
  border-radius: 999px;
  background: rgba(255, 253, 249, 0.88);
  box-shadow: 0 12px 24px rgba(77, 92, 58, 0.08);
}

.admin-topbar__user > span {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 34px;
  height: 34px;
  border-radius: 50%;
  background: rgba(95, 127, 75, 0.12);
  color: var(--primary-deep);
  font-weight: 900;
}

.admin-topbar__user strong {
  color: var(--title);
  font-weight: 900;
}

.admin-content {
  display: grid;
  gap: 1.35rem;
  padding: 1.35rem 1.5rem 1.6rem;
}

.admin-card-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 1rem;
}

.admin-card-grid--compact {
  grid-template-columns: repeat(4, minmax(0, 1fr));
}

.admin-stat-card,
.admin-metric-card,
.admin-surface-panel {
  border: 1px solid rgba(220, 210, 191, 0.72);
  border-radius: 20px;
  background: rgba(255, 253, 249, 0.88);
  box-shadow: 0 18px 38px rgba(77, 92, 58, 0.08);
}

.admin-stat-card {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 1rem;
  min-height: 136px;
  padding: 1.2rem 1.25rem;
}

.admin-stat-card strong {
  display: block;
  font-size: clamp(2rem, 3vw, 2.4rem);
  line-height: 1;
}

.admin-stat-card h3 {
  margin-top: 0.8rem;
  font-size: 1.2rem;
}

.admin-stat-card p {
  margin-top: 0.35rem;
}

.admin-stat-card__badge {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-width: 56px;
  height: 56px;
  border-radius: 16px;
  font-size: 0.95rem;
  font-weight: 900;
}

.admin-stat-card--sky .admin-stat-card__badge {
  background: rgba(72, 149, 239, 0.12);
  color: #4895ef;
}

.admin-stat-card--leaf .admin-stat-card__badge {
  background: rgba(97, 195, 78, 0.12);
  color: #61c34e;
}

.admin-stat-card--amber .admin-stat-card__badge {
  background: rgba(232, 168, 62, 0.14);
  color: #d08b2d;
}

.admin-stat-card--coral .admin-stat-card__badge {
  background: rgba(217, 137, 91, 0.14);
  color: #d9895b;
}

.admin-panel-grid {
  display: grid;
  grid-template-columns: minmax(0, 1.28fr) minmax(300px, 0.72fr);
  gap: 1rem;
}

.admin-panel-grid--dashboard {
  grid-template-columns: repeat(2, minmax(0, 1fr));
}

.admin-panel-grid--users {
  grid-template-columns: 1fr;
  align-items: start;
}

.admin-surface-panel {
  padding: 1.2rem;
}

.admin-surface-panel--wide {
  min-width: 0;
}

.admin-surface-panel__head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 1rem;
  margin-bottom: 1rem;
}

.admin-surface-panel__head--stack {
  align-items: flex-start;
  margin-bottom: 0.85rem;
}

.admin-account-list-head {
  align-items: center;
}

.admin-account-metrics .admin-metric-card {
  position: relative;
  overflow: hidden;
  display: grid;
  grid-template-columns: 58px minmax(0, 1fr);
  align-items: center;
  gap: 1rem;
  min-height: 128px;
  padding: 1.15rem;
  background:
    radial-gradient(circle at 100% 0%, rgba(255, 253, 249, 0.9), transparent 35%),
    linear-gradient(135deg, rgba(255, 253, 249, 0.98), rgba(241, 245, 231, 0.72));
}

.admin-account-metrics .admin-metric-card::after {
  content: '';
  position: absolute;
  right: -32px;
  bottom: -40px;
  width: 120px;
  height: 120px;
  border-radius: 50%;
  background: rgba(95, 127, 75, 0.08);
}

.admin-metric-card__icon {
  position: relative;
  z-index: 1;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 56px;
  height: 56px;
  border-radius: 18px;
  background: rgba(229, 237, 216, 0.9);
  color: var(--primary-deep);
  font-size: 1rem;
  font-weight: 900;
  box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.72);
}

.admin-account-metrics .admin-metric-card > div {
  position: relative;
  z-index: 1;
  display: grid;
  gap: 0.25rem;
}

.admin-account-metrics .admin-metric-card strong {
  font-size: 2.25rem;
}

.admin-account-metrics .admin-metric-card span:not(.admin-metric-card__icon) {
  color: var(--title);
  font-weight: 900;
}

.admin-account-metrics .admin-metric-card small {
  color: var(--text-soft);
  font-weight: 700;
}

.admin-metric-card--user .admin-metric-card__icon {
  background: rgba(122, 166, 173, 0.16);
  color: #426f72;
}

.admin-metric-card--admin .admin-metric-card__icon {
  background: rgba(217, 137, 91, 0.14);
  color: #a8643a;
}

.admin-metric-card--chat .admin-metric-card__icon {
  background: rgba(232, 168, 62, 0.14);
  color: #98681f;
}

.admin-account-form-panel {
  position: sticky;
  top: 1rem;
  overflow: hidden;
  background:
    linear-gradient(180deg, rgba(255, 253, 249, 0.96), rgba(248, 250, 242, 0.92)),
    radial-gradient(circle at 100% 0%, rgba(229, 237, 216, 0.65), transparent 38%);
}

.admin-account-form-panel::before {
  content: '';
  position: absolute;
  inset: 0 auto 0 0;
  width: 5px;
  background: linear-gradient(180deg, var(--primary), rgba(122, 166, 173, 0.75));
}

.admin-account-form-panel__head {
  position: relative;
  align-items: center;
}

.admin-account-form-panel__head > div,
.admin-account-dialog__head > div,
.admin-surface-panel__head--stack > div {
  display: grid;
  gap: 0.28rem;
}

.admin-account-form-panel__head strong,
.admin-account-dialog__head strong,
.admin-surface-panel__head--stack strong {
  line-height: 1.2;
}

.admin-account-form-panel__head span,
.admin-account-dialog__head span,
.admin-surface-panel__head--stack span {
  display: block;
  line-height: 1.55;
}

.admin-account-form-panel__head i,
.admin-account-dialog__head i {
  display: inline-flex;
  min-height: 32px;
  padding: 0.2rem 0.7rem;
  border-radius: 999px;
  background: rgba(95, 127, 75, 0.12);
  color: var(--primary-deep);
  font-size: 0.78rem;
  font-style: normal;
  font-weight: 900;
  letter-spacing: 0.08em;
}

.admin-add-account-btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 0.32rem;
  min-height: 56px;
  height: 56px;
  padding: 0 1.2rem;
  border-radius: 18px;
  background: var(--primary);
  color: #fffdf9;
  font-size: 1.05rem;
  font-weight: 900;
  box-shadow: 0 10px 18px rgba(95, 127, 75, 0.18);
  transition:
    transform 0.2s ease,
    background-color 0.2s ease,
    box-shadow 0.2s ease;
}

.admin-add-account-btn:hover {
  transform: translateY(-1px);
  background: var(--primary-deep);
}

.admin-add-account-btn span {
  font-size: 1.05rem;
  line-height: 1;
}

.admin-account-form {
  display: grid;
  gap: 1.05rem;
}

.admin-account-form label {
  display: grid;
  gap: 0.55rem;
  color: var(--text-soft);
  font-weight: 800;
}

.admin-account-field span,
.admin-account-tools label span {
  color: var(--title);
  font-size: 1rem;
  font-weight: 900;
  line-height: 1;
}

.admin-account-form input,
.admin-account-form select,
.admin-account-tools input,
.admin-account-tools select {
  appearance: none;
  width: 100%;
  min-height: 58px;
  height: 58px;
  padding: 0 1.1rem;
  border: 1px solid rgba(220, 210, 191, 0.88);
  border-radius: 18px;
  outline: none;
  background: rgba(255, 253, 249, 0.94);
  color: var(--text);
  font-size: 1.05rem;
  font-weight: 800;
  box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.72);
}

.admin-account-form select,
.admin-account-tools select {
  padding-right: 2.6rem;
  background-image:
    linear-gradient(45deg, transparent 50%, rgba(48, 67, 54, 0.78) 50%),
    linear-gradient(135deg, rgba(48, 67, 54, 0.78) 50%, transparent 50%);
  background-position:
    calc(100% - 24px) 50%,
    calc(100% - 17px) 50%;
  background-size: 7px 7px, 7px 7px;
  background-repeat: no-repeat;
}

.admin-account-form input::placeholder,
.admin-account-tools input::placeholder {
  color: rgba(102, 120, 95, 0.52);
  font-weight: 800;
}

.admin-account-form input:focus,
.admin-account-form select:focus,
.admin-account-tools input:focus,
.admin-account-tools select:focus {
  border-color: rgba(95, 127, 75, 0.62);
  box-shadow: 0 0 0 4px rgba(95, 127, 75, 0.12);
}

.admin-account-form__actions {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 0.75rem;
  margin-top: 0.35rem;
}

.admin-account-form__actions .primary-btn,
.admin-account-form__actions .ghost-btn {
  min-height: 58px;
  border-radius: 999px;
  font-size: 1.05rem;
}

.admin-account-form__actions .primary-btn {
  width: 100%;
}

.admin-account-form__actions .ghost-btn {
  width: 100%;
}

.admin-account-message {
  padding: 0.75rem 0.85rem;
  border-radius: 14px;
  font-weight: 800;
}

.admin-account-message--error {
  background: rgba(182, 94, 79, 0.1);
  color: #b65e4f;
}

.admin-account-message--success {
  background: rgba(95, 127, 75, 0.12);
  color: var(--primary-deep);
}

.admin-account-toolbar {
  display: flex;
  justify-content: flex-start;
  margin: 0.25rem 0 0.95rem;
  padding: 0;
  border: 0;
  background: transparent;
  box-shadow: none;
}

.admin-account-tools {
  display: grid;
  grid-template-columns: minmax(0, 1fr) 180px 150px;
  align-items: center;
  gap: 0.8rem;
  width: 100%;
}

.admin-account-tools label {
  display: block;
  position: relative;
  min-width: 0;
}

.admin-account-tools input,
.admin-account-tools select {
  min-height: 56px;
  height: 56px;
  border: 1px solid rgba(220, 210, 191, 0.82);
  border-radius: 18px;
  background-color: rgba(255, 253, 249, 0.96);
  font-size: 1.05rem;
  font-weight: 800;
  box-shadow:
    inset 0 1px 0 rgba(255, 255, 255, 0.76),
    0 10px 22px rgba(77, 92, 58, 0.05);
}

.admin-account-search {
  border-right: 0;
}

.admin-account-search span {
  position: absolute;
  left: 1.15rem;
  top: 50%;
  width: 18px;
  height: 18px;
  border: 2.4px solid rgba(95, 127, 75, 0.72);
  border-radius: 50%;
  transform: translateY(-56%);
  pointer-events: none;
}

.admin-account-search span::after {
  content: '';
  position: absolute;
  right: -7px;
  bottom: -6px;
  width: 9px;
  border-top: 2.4px solid rgba(95, 127, 75, 0.72);
  transform: rotate(45deg);
}

.admin-account-search input {
  padding-left: 3.2rem;
}

.admin-account-filter select {
  font-weight: 800;
  background-position:
    calc(100% - 24px) 50%,
    calc(100% - 17px) 50%;
}

.admin-account-tools input:focus,
.admin-account-tools select:focus {
  border-color: rgba(95, 127, 75, 0.58);
  box-shadow:
    0 0 0 4px rgba(95, 127, 75, 0.12),
    0 12px 24px rgba(77, 92, 58, 0.07);
}

.admin-list-table,
.admin-tag-stack {
  display: grid;
  gap: 0.75rem;
}

.admin-list-table__row,
.admin-tag-stack__row,
.admin-post-brief {
  display: grid;
  grid-template-columns: minmax(0, 1fr) auto auto;
  gap: 0.8rem;
  align-items: center;
  padding: 0.9rem 1rem;
  border: 1px solid rgba(220, 210, 191, 0.58);
  border-radius: 16px;
  background: rgba(255, 253, 249, 0.9);
}

.admin-list-table__row i,
.admin-status-pill {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-height: 28px;
  padding: 0.18rem 0.65rem;
  border-radius: 999px;
  background: rgba(229, 237, 216, 0.74);
  color: var(--primary-deep);
  font-style: normal;
  font-weight: 800;
}

.admin-status-pill--active {
  background: rgba(95, 127, 75, 0.18);
}

.admin-metric-card {
  display: grid;
  gap: 0.35rem;
  min-height: 118px;
  padding: 1rem 1.1rem;
}

.admin-metric-card strong {
  font-size: 2rem;
  line-height: 1;
}

.admin-table-grid {
  display: grid;
  overflow: hidden;
  border: 1px solid rgba(220, 210, 191, 0.58);
  border-radius: 22px;
  background: rgba(255, 253, 249, 0.72);
}

.admin-table-grid__head,
.admin-table-grid__row {
  display: grid;
  align-items: center;
  gap: 1rem;
  padding: 0.95rem 1rem;
}

.admin-table-grid__head {
  background:
    linear-gradient(180deg, rgba(229, 237, 216, 0.86), rgba(241, 245, 231, 0.76));
}

.admin-table-grid__row {
  color: var(--text-soft);
  border-top: 1px solid rgba(220, 210, 191, 0.5);
  background: rgba(255, 253, 249, 0.88);
}

.admin-table-grid--accounts .admin-table-grid__row {
  min-height: 82px;
  transition: background-color 0.2s ease, transform 0.2s ease;
}

.admin-table-grid--accounts .admin-table-grid__row:hover {
  background: rgba(255, 253, 249, 0.98);
}

.admin-table-grid--accounts .admin-table-grid__head,
.admin-table-grid--accounts .admin-table-grid__row {
  grid-template-columns: 1.12fr 0.9fr 0.7fr 1fr 0.9fr 126px;
}

.admin-table-grid--recommend .admin-table-grid__head,
.admin-table-grid--recommend .admin-table-grid__row {
  grid-template-columns: 1.3fr 0.9fr 0.9fr 0.6fr 0.7fr;
}

.admin-table-grid--community .admin-table-grid__head,
.admin-table-grid--community .admin-table-grid__row {
  grid-template-columns: 1.25fr 0.7fr 0.7fr 0.95fr;
}

.admin-role-dot {
  display: inline-block;
  width: 9px;
  height: 9px;
  margin-right: 8px;
  border-radius: 50%;
}

.admin-role-dot--admin {
  background: #d9895b;
}

.admin-role-dot--user {
  background: #86a59a;
}

.admin-account-identity {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  min-width: 0;
}

.admin-account-identity i {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 42px;
  height: 42px;
  flex: 0 0 42px;
  border-radius: 14px;
  background: rgba(95, 127, 75, 0.12);
  color: var(--primary-deep);
  font-style: normal;
  font-weight: 900;
}

.admin-account-identity b {
  overflow: hidden;
  color: var(--title);
  font-weight: 900;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.admin-role-pill {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: fit-content;
  min-height: 34px;
  padding: 0.2rem 0.8rem;
  border-radius: 999px;
  font-weight: 900;
}

.admin-role-pill--user {
  background: rgba(122, 166, 173, 0.14);
  color: #426f72;
}

.admin-role-pill--admin {
  background: rgba(217, 137, 91, 0.14);
  color: #a8643a;
}

.admin-login-cell {
  display: grid;
  gap: 0.16rem;
}

.admin-login-cell b {
  color: var(--text);
  font-weight: 800;
}

.admin-login-cell small {
  color: var(--text-soft);
  font-size: 0.8rem;
}

.admin-row-actions {
  display: flex;
  align-items: center;
  gap: 0.45rem;
}

.admin-row-actions button {
  min-height: 36px;
  padding: 0.2rem 0.8rem;
  border-radius: 999px;
  background: rgba(229, 237, 216, 0.8);
  color: var(--primary-deep);
  font-weight: 900;
  transition: transform 0.2s ease, background-color 0.2s ease;
}

.admin-row-actions button:hover {
  transform: translateY(-1px);
  background: rgba(229, 237, 216, 1);
}

.admin-row-actions__danger {
  background: rgba(182, 94, 79, 0.1) !important;
  color: #b65e4f !important;
}

.admin-table-grid__empty {
  padding: 1.2rem;
  color: var(--text-soft);
  text-align: center;
  background: rgba(255, 253, 249, 0.88);
  border-top: 1px solid rgba(220, 210, 191, 0.5);
}

.admin-dialog-backdrop {
  position: fixed;
  inset: 0;
  z-index: 80;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 1rem;
  background: rgba(32, 51, 40, 0.34);
  backdrop-filter: blur(10px);
}

.admin-account-dialog {
  position: relative;
  display: grid;
  gap: 1.05rem;
  width: min(460px, 100%);
  padding: 1.3rem;
  border: 1px solid rgba(220, 210, 191, 0.9);
  border-radius: 24px;
  background:
    linear-gradient(180deg, rgba(255, 253, 249, 0.98), rgba(248, 250, 242, 0.96)),
    linear-gradient(135deg, rgba(229, 237, 216, 0.42), transparent 46%);
  box-shadow: 0 28px 70px rgba(32, 51, 40, 0.22);
}

.admin-account-dialog__head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 1rem;
  padding-right: 2.4rem;
}

.admin-account-dialog__head strong {
  color: var(--title);
  font-size: 1.35rem;
  font-weight: 900;
}

.admin-delete-dialog {
  position: relative;
  display: grid;
  gap: 1rem;
  width: min(520px, 100%);
  padding: 1.3rem;
  border: 1px solid rgba(220, 210, 191, 0.9);
  border-radius: 24px;
  background:
    linear-gradient(180deg, rgba(255, 253, 249, 0.98), rgba(248, 250, 242, 0.96)),
    linear-gradient(135deg, rgba(229, 237, 216, 0.42), transparent 46%);
  box-shadow: 0 28px 70px rgba(32, 51, 40, 0.22);
}

.admin-delete-dialog__close {
  position: absolute;
  top: 0.85rem;
  right: 0.85rem;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 38px;
  height: 38px;
  border-radius: 50%;
  background: rgba(229, 237, 216, 0.72);
  color: var(--primary-deep);
  font-size: 1.1rem;
  font-weight: 900;
}

.admin-delete-dialog__head {
  display: grid;
  grid-template-columns: 56px minmax(0, 1fr);
  gap: 0.9rem;
  padding-right: 2.4rem;
}

.admin-delete-dialog__mark {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 56px;
  height: 56px;
  border-radius: 18px;
  font-weight: 900;
}

.admin-delete-dialog__mark--danger {
  background: rgba(182, 94, 79, 0.12);
  color: #b65e4f;
}

.admin-delete-dialog__mark--notice {
  background: rgba(232, 168, 62, 0.16);
  color: #98681f;
}

.admin-delete-dialog__head strong {
  display: block;
  color: var(--title);
  font-size: 1.35rem;
  font-weight: 900;
  line-height: 1.25;
}

.admin-delete-dialog__head p {
  margin-top: 0.35rem;
  color: var(--text-soft);
  font-weight: 700;
  line-height: 1.7;
}

.admin-delete-dialog__account {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 0.7rem;
  padding: 0.8rem;
  border: 1px solid rgba(220, 210, 191, 0.72);
  border-radius: 18px;
  background: rgba(255, 253, 249, 0.72);
}

.admin-delete-dialog__account span {
  display: grid;
  gap: 0.2rem;
  min-width: 0;
}

.admin-delete-dialog__account small {
  color: var(--text-soft);
  font-size: 0.78rem;
  font-weight: 800;
}

.admin-delete-dialog__account b {
  overflow: hidden;
  color: var(--title);
  font-weight: 900;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.admin-delete-dialog__actions {
  display: flex;
  justify-content: flex-end;
  gap: 0.75rem;
}

.admin-delete-dialog__actions .ghost-btn,
.admin-delete-dialog__actions .primary-btn,
.admin-delete-dialog__danger-btn {
  min-width: 116px;
  min-height: 48px;
  border-radius: 999px;
  font-weight: 900;
}

.admin-delete-dialog__danger-btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  padding: 0.85rem 1.4rem;
  background: #b65e4f;
  color: #fffdf9;
  box-shadow: 0 12px 24px rgba(182, 94, 79, 0.22);
  transition:
    transform 0.2s ease,
    background-color 0.2s ease,
    box-shadow 0.2s ease;
}

.admin-delete-dialog__danger-btn:hover {
  transform: translateY(-1px);
  background: #9f4e42;
}

.admin-post-brief {
  grid-template-columns: 1fr;
  justify-items: start;
}

@media (max-width: 1200px) {
  .admin-card-grid,
  .admin-card-grid--compact,
  .admin-panel-grid,
  .admin-panel-grid--dashboard {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .admin-panel-grid {
    grid-template-columns: 1fr;
  }

  .admin-account-form-panel {
    position: relative;
    top: auto;
  }
}

@media (max-width: 920px) {
  .admin-console-shell {
    grid-template-columns: 1fr;
  }

  .admin-sidebar {
    gap: 0.9rem;
    border-right: 0;
    border-bottom: 1px solid rgba(220, 210, 191, 0.72);
  }

  .admin-sidebar__nav {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .admin-topbar {
    flex-direction: column;
    align-items: flex-start;
  }

  .admin-topbar__actions {
    width: 100%;
    flex-wrap: wrap;
  }
}

@media (max-width: 720px) {
  .admin-content,
  .admin-topbar {
    padding-left: 1rem;
    padding-right: 1rem;
  }

  .admin-sidebar {
    padding: 0.9rem;
  }

  .admin-sidebar__nav,
  .admin-card-grid,
  .admin-card-grid--compact,
  .admin-panel-grid--dashboard {
    grid-template-columns: 1fr;
  }

  .admin-topbar__actions,
  .admin-topbar__actions .ghost-btn,
  .admin-topbar__actions .primary-btn,
  .admin-topbar__user {
    width: 100%;
  }

  .admin-table-grid {
    overflow-x: auto;
  }

  .admin-table-grid__head,
  .admin-table-grid__row,
  .admin-list-table__row,
  .admin-tag-stack__row {
    min-width: 640px;
  }

  .admin-account-tools {
    grid-template-columns: 1fr;
    min-width: 0;
    width: 100%;
  }

  .admin-account-toolbar {
    justify-content: stretch;
  }

  .admin-surface-panel__head--stack {
    align-items: stretch;
  }

  .admin-account-list-head {
    gap: 0.8rem;
  }

  .admin-account-tools .admin-add-account-btn {
    width: 100%;
  }

  .admin-table-grid--accounts .admin-table-grid__head,
  .admin-table-grid--accounts .admin-table-grid__row {
    min-width: 920px;
  }

  .admin-account-dialog {
    padding: 1.1rem;
  }

  .admin-account-dialog__head {
    align-items: flex-start;
  }

  .admin-delete-dialog {
    padding: 1.1rem;
  }

  .admin-delete-dialog__head,
  .admin-delete-dialog__account {
    grid-template-columns: 1fr;
  }

  .admin-delete-dialog__actions {
    flex-direction: column-reverse;
  }

  .admin-delete-dialog__actions .ghost-btn,
  .admin-delete-dialog__actions .primary-btn,
  .admin-delete-dialog__danger-btn {
    width: 100%;
  }

  .admin-list-table__row,
  .admin-tag-stack__row {
    border-radius: 14px;
  }
}
</style>
