<script setup>
import { computed, onBeforeUnmount, onMounted, reactive, ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import {
  clearSession,
  createAccount,
  createAdminCommunityPost,
  createRecommendation,
  deleteAccount,
  deleteAdminCommunityPost,
  deleteRecommendation,
  fetchAccounts,
  fetchAccountStats,
  fetchAdminCommunityPosts,
  fetchCommunityStats,
  fetchRecommendations,
  fetchRecommendationStats,
  getSession,
  updateAccount,
  updateAdminCommunityPost,
  updateRecommendation,
  updateStoredSession,
} from '../utils/auth'

const router = useRouter()

const adminSession = getSession() || {}
const accounts = ref([])
const recommendations = ref([])
const communityPosts = ref([])

const activeSection = ref('dashboard')
const accountMode = ref('create')
const accountFeedback = ref('')
const accountError = ref('')
const accountSearch = ref('')
const accountRoleFilter = ref('all')
const accountDialogOpen = ref(false)
const accountLoading = ref(false)
const accountSubmitting = ref(false)
const recommendationSearch = ref('')
const recommendationCategoryFilter = ref('all')
const recommendationStatusFilter = ref('all')
const recommendationMode = ref('create')
const recommendationDialogOpen = ref(false)
const recommendationFeedback = ref('')
const recommendationError = ref('')
const recommendationLoading = ref(false)
const recommendationSubmitting = ref(false)
const communitySearch = ref('')
const communityCategoryFilter = ref('all')
const communitySort = ref('latest')
const communityMode = ref('create')
const communityDialogOpen = ref(false)
const communityFeedback = ref('')
const communityError = ref('')
const communityLoading = ref(false)
const communitySubmitting = ref(false)
const accountStats = reactive({
  total: 0,
  users: 0,
  admins: 0,
  activeSessions: 0,
  loginsToday: 0,
  totalLogins: 0,
})
const recommendationStats = reactive({
  total: 0,
  active: 0,
  pending: 0,
  disabled: 0,
  categories: [],
})
const communityStats = reactive({
  posts: 0,
  comments: 0,
  likes: 0,
  favorites: 0,
  shares: 0,
  categories: [],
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
const recommendationForm = reactive({
  id: '',
  title: '',
  category: '乡村趣事',
  location: '',
  excerpt: '',
  imageData: '',
  imageUrl: '',
  imageName: '',
  heat: 0,
  status: '待调整',
})
const recommendationDeleteDialog = reactive({
  open: false,
  item: null,
})
const communityForm = reactive({
  id: '',
  title: '',
  author: '',
  category: '乡村趣事',
  location: '',
  excerpt: '',
  likes: 0,
  comments: 0,
  shares: 0,
})
const communityDeleteDialog = reactive({
  open: false,
  item: null,
})

const navItems = [
  { key: 'dashboard', label: '仪表盘' },
  { key: 'users', label: '用户管理' },
  { key: 'recommend', label: '乡村推荐管理' },
  { key: 'community', label: '乡野社区管理' },
]

const adminName = computed(() => adminSession.displayName || adminSession.account || '平台管理员')
const adminAccount = computed(() => adminSession.account || 'admin01')
const allPosts = computed(() => [...communityPosts.value])
const latestAccounts = computed(() =>
  [...accounts.value].sort((a, b) => new Date(b.createdAt || 0) - new Date(a.createdAt || 0)),
)
const filteredAccounts = computed(() => latestAccounts.value)
const latestUsers = computed(() => latestAccounts.value.filter((item) => item.role === 'user').slice(0, 6))
const latestPosts = computed(() => [...allPosts.value].slice(0, 8))

const recommendationRows = computed(() => recommendations.value)
const recommendationCategories = computed(() => {
  const categories = new Set(['乡村趣事', '路线分享', '民宿体验', '活动见闻'])
  recommendationStats.categories.forEach((item) => categories.add(item.label))
  communityStats.categories.forEach((item) => categories.add(item.label))
  allPosts.value.forEach((post) => categories.add(post.category || '未分类'))
  return [...categories]
})
const filteredRecommendationRows = computed(() => recommendationRows.value)

const dashboardCards = computed(() => [
  { label: '用户总数', value: `${accountStats.users}`, note: '前台访问账号', accent: 'sky' },
  { label: '管理员账号', value: `${accountStats.admins}`, note: '后台可登录角色', accent: 'leaf' },
  { label: '推荐内容', value: `${recommendationStats.total}`, note: '当前推荐位样本', accent: 'amber' },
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

const dashboardComposition = computed(() => [
  { label: '推荐内容', value: Number(recommendationStats.total || 0), color: '#56a86f' },
  { label: '社区帖子', value: Number(communityStats.posts || 0), color: '#ed9c47' },
  { label: '社区评论', value: Number(communityStats.comments || 0), color: '#538bd1' },
])

const dashboardCompositionTotal = computed(() =>
  dashboardComposition.value.reduce((sum, item) => sum + item.value, 0),
)

const dashboardCompositionStyle = computed(() => {
  const total = dashboardCompositionTotal.value
  if (!total) return { background: 'conic-gradient(#e7ebe4 0 100%)' }
  let cursor = 0
  const segments = dashboardComposition.value.map((item) => {
    const start = cursor
    cursor += (item.value / total) * 100
    return `${item.color} ${start}% ${cursor}%`
  })
  return { background: `conic-gradient(${segments.join(', ')})` }
})

const dashboardHighlights = computed(() => [
  {
    label: '推荐发布率',
    value: `${recommendationStats.total ? Math.round((recommendationStats.active / recommendationStats.total) * 100) : 0}%`,
    note: `${recommendationStats.active} 条正在前台展示`,
  },
  {
    label: '当前会话',
    value: Number(accountStats.activeSessions || 0),
    note: `今日登录 ${accountStats.loginsToday} 次`,
  },
  {
    label: '社区互动',
    value: Number(communityStats.likes || 0) + Number(communityStats.comments || 0) + Number(communityStats.shares || 0),
    note: '点赞、评论与分享总和',
  },
])

const dashboardRecommendationStatuses = computed(() => {
  const total = Math.max(Number(recommendationStats.total || 0), 1)
  return [
    { label: '推荐中', value: Number(recommendationStats.active || 0), color: '#56a86f' },
    { label: '待调整', value: Number(recommendationStats.pending || 0), color: '#ed9c47' },
    { label: '已停用', value: Number(recommendationStats.disabled || 0), color: '#a5ada4' },
  ].map((item) => ({ ...item, width: `${(item.value / total) * 100}%` }))
})

const dashboardEngagementSummary = computed(() => [
  { label: '点赞', value: Number(communityStats.likes || 0), color: '#d96f74' },
  { label: '收藏', value: Number(communityStats.favorites || 0), color: '#ed9c47' },
  { label: '分享', value: Number(communityStats.shares || 0), color: '#538bd1' },
])

const dashboardSmoothPath = (points) => {
  if (!points.length) return ''
  if (points.length === 1) return `M ${points[0].x} ${points[0].y}`
  return points.slice(1).reduce((path, point, index) => {
    const previous = points[index]
    const controlX = (previous.x + point.x) / 2
    return `${path} C ${controlX} ${previous.y}, ${controlX} ${point.y}, ${point.x} ${point.y}`
  }, `M ${points[0].x} ${points[0].y}`)
}

const dashboardDateKey = (value) => {
  const date = new Date(value)
  if (Number.isNaN(date.getTime())) return ''
  return `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, '0')}-${String(date.getDate()).padStart(2, '0')}`
}

const dashboardTrend = computed(() => {
  const today = new Date()
  today.setHours(0, 0, 0, 0)
  const days = Array.from({ length: 7 }, (_, index) => {
    const date = new Date(today)
    date.setDate(today.getDate() - 6 + index)
    return { key: dashboardDateKey(date), label: `${date.getMonth() + 1}/${date.getDate()}` }
  })
  const dayIndex = new Map(days.map((item, index) => [item.key, index]))
  const countByDay = (items, field) => {
    const values = Array(7).fill(0)
    items.forEach((item) => {
      const index = dayIndex.get(dashboardDateKey(item[field]))
      if (index !== undefined) values[index] += 1
    })
    return values
  }
  const rawSeries = [
    { label: '新增用户', color: '#56a86f', values: countByDay(accounts.value, 'createdAt') },
    { label: '社区发帖', color: '#538bd1', values: countByDay(communityPosts.value, 'createdAt') },
    { label: '推荐更新', color: '#ed9c47', values: countByDay(recommendations.value, 'updatedAt') },
  ]
  const firstActiveIndex = days.findIndex((_, index) => rawSeries.some((item) => item.values[index] > 0))
  const startIndex = firstActiveIndex === -1
    ? 0
    : Math.max(0, Math.min(firstActiveIndex - 1, days.length - 3))
  const visibleDays = days.slice(startIndex)
  const visibleSeries = rawSeries.map((item) => ({ ...item, values: item.values.slice(startIndex) }))
  const maximum = Math.max(...visibleSeries.flatMap((item) => item.values), 1)
  const left = 42
  const right = 700
  const top = 18
  const bottom = 162
  const xFor = (index) => left + ((right - left) * index) / Math.max(visibleDays.length - 1, 1)
  const yFor = (value) => bottom - ((bottom - top) * value) / maximum
  return {
    left,
    right,
    bottom,
    days: visibleDays.map((item, index) => ({ ...item, x: xFor(index) })),
    ticks: [0, 0.25, 0.5, 0.75, 1].map((ratio) => ({
      y: bottom - (bottom - top) * ratio,
      label: Math.round(maximum * ratio),
    })),
    series: visibleSeries.map((item) => {
      const points = item.values.map((value, index) => ({ x: xFor(index), y: yFor(value), value }))
      return { ...item, points, path: dashboardSmoothPath(points), total: item.values.reduce((sum, value) => sum + value, 0) }
    }),
  }
})

const dashboardCategoryRows = computed(() => {
  const categoryMap = new Map()
  recommendationStats.categories.forEach((item) => {
    categoryMap.set(item.label, { label: item.label, recommendations: Number(item.count || 0), posts: 0 })
  })
  communityStats.categories.forEach((item) => {
    const current = categoryMap.get(item.label) || { label: item.label, recommendations: 0, posts: 0 }
    current.posts = Number(item.count || 0)
    categoryMap.set(item.label, current)
  })
  const rows = [...categoryMap.values()]
    .map((item) => ({ ...item, total: item.recommendations + item.posts }))
    .sort((a, b) => b.total - a.total)
    .slice(0, 6)
  const maximum = Math.max(...rows.flatMap((item) => [item.recommendations, item.posts]), 1)
  return rows.map((item) => ({
    ...item,
    recommendationWidth: `${(item.recommendations / maximum) * 100}%`,
    postWidth: `${(item.posts / maximum) * 100}%`,
  }))
})

const dashboardUserGrowth = computed(() => {
  const today = new Date()
  today.setHours(23, 59, 59, 999)
  const days = Array.from({ length: 7 }, (_, index) => {
    const date = new Date(today)
    date.setDate(today.getDate() - 6 + index)
    return { date, label: `${date.getMonth() + 1}/${date.getDate()}` }
  })
  const dailyNew = days.map((day, index) => {
    const previous = new Date(day.date)
    previous.setHours(0, 0, 0, 0)
    if (index) previous.setTime(days[index - 1].date.getTime() + 1)
    return accounts.value.filter((item) => {
      const createdAt = new Date(item.createdAt)
      return createdAt >= previous && createdAt <= day.date
    }).length
  })
  const firstActiveIndex = dailyNew.findIndex((value) => value > 0)
  const startIndex = firstActiveIndex === -1
    ? 0
    : Math.max(0, Math.min(firstActiveIndex - 1, days.length - 3))
  const visibleDays = days.slice(startIndex)
  const values = visibleDays.map((day) => accounts.value.filter((item) => new Date(item.createdAt) <= day.date).length)
  const maximum = Math.max(...values, 1)
  const left = 34
  const right = 390
  const top = 18
  const bottom = 202
  const points = values.map((value, index) => ({
    x: left + ((right - left) * index) / Math.max(visibleDays.length - 1, 1),
    y: bottom - ((bottom - top) * value) / maximum,
    value,
  }))
  const linePath = dashboardSmoothPath(points)
  return {
    days: visibleDays.map((item, index) => ({ ...item, x: points[index].x })),
    points,
    linePath,
    areaPath: `${linePath} L ${right} ${bottom} L ${left} ${bottom} Z`,
    lastValue: values[values.length - 1] || 0,
  }
})

const filteredCommunityPosts = computed(() => {
  const keyword = communitySearch.value.trim().toLowerCase()
  const result = allPosts.value.filter((post) => {
    const category = post.category || '未分类'
    const matchesCategory = communityCategoryFilter.value === 'all' || category === communityCategoryFilter.value
    const haystack = `${post.title || ''} ${post.author || ''} ${post.excerpt || post.content || ''} ${post.location || ''}`.toLowerCase()
    return matchesCategory && (!keyword || haystack.includes(keyword))
  })

  if (communitySort.value === 'popular') {
    return result.sort(
      (a, b) =>
        Number(b.likes || 0) + Number(b.comments || 0) + Number(b.shares || 0) -
        (Number(a.likes || 0) + Number(a.comments || 0) + Number(a.shares || 0)),
    )
  }
  return result.sort(
    (a, b) => Number(b.updatedAt || b.createdAt || b.id || 0) - Number(a.updatedAt || a.createdAt || a.id || 0),
  )
})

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
const recommendationModeLabel = computed(() =>
  recommendationMode.value === 'edit' ? '编辑推荐内容' : '新增推荐内容',
)
const communityModeLabel = computed(() => (communityMode.value === 'edit' ? '编辑社区帖子' : '新增社区帖子'))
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
  if (key === 'recommend') {
    Promise.all([refreshRecommendations(), refreshRecommendationStats()])
  }
  if (key === 'community') {
    Promise.all([refreshCommunityPosts(), refreshCommunityStats()])
  }
}

let accountRequestId = 0
let accountSearchTimer = null
let recommendationRequestId = 0
let recommendationSearchTimer = null
let communityRequestId = 0
let communitySearchTimer = null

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

const refreshRecommendations = async () => {
  const requestId = ++recommendationRequestId
  recommendationLoading.value = true
  try {
    const result = await fetchRecommendations({
      search: recommendationSearch.value,
      category: recommendationCategoryFilter.value,
      status: recommendationStatusFilter.value,
    })
    if (requestId === recommendationRequestId) {
      recommendations.value = result
      recommendationError.value = ''
    }
  } catch (error) {
    if (requestId === recommendationRequestId) {
      recommendationError.value = error.message || '推荐内容加载失败。'
    }
  } finally {
    if (requestId === recommendationRequestId) {
      recommendationLoading.value = false
    }
  }
}

const refreshRecommendationStats = async () => {
  try {
    Object.assign(recommendationStats, await fetchRecommendationStats())
  } catch (error) {
    recommendationError.value = error.message || '推荐统计加载失败。'
  }
}

const refreshCommunityPosts = async () => {
  const requestId = ++communityRequestId
  communityLoading.value = true
  try {
    const result = await fetchAdminCommunityPosts({
      search: communitySearch.value,
      category: communityCategoryFilter.value,
      sort: communitySort.value,
    })
    if (requestId === communityRequestId) {
      communityPosts.value = result
      communityError.value = ''
    }
  } catch (error) {
    if (requestId === communityRequestId) {
      communityError.value = error.message || '社区内容加载失败。'
    }
  } finally {
    if (requestId === communityRequestId) {
      communityLoading.value = false
    }
  }
}

const refreshCommunityStats = async () => {
  try {
    Object.assign(communityStats, await fetchCommunityStats())
  } catch (error) {
    communityError.value = error.message || '社区统计加载失败。'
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

const resetRecommendationForm = () => {
  recommendationMode.value = 'create'
  recommendationForm.id = ''
  recommendationForm.title = ''
  recommendationForm.category = '乡村趣事'
  recommendationForm.location = ''
  recommendationForm.excerpt = ''
  recommendationForm.imageData = ''
  recommendationForm.imageUrl = ''
  recommendationForm.imageName = ''
  recommendationForm.heat = 0
  recommendationForm.status = '待调整'
  recommendationError.value = ''
}

const openCreateRecommendationDialog = () => {
  resetRecommendationForm()
  recommendationFeedback.value = ''
  recommendationDialogOpen.value = true
}

const closeRecommendationDialog = () => {
  recommendationDialogOpen.value = false
  resetRecommendationForm()
}

const editRecommendation = (item) => {
  recommendationMode.value = 'edit'
  recommendationForm.id = item.id
  recommendationForm.title = item.title
  recommendationForm.category = item.category
  recommendationForm.location = item.location
  recommendationForm.excerpt = item.excerpt
  recommendationForm.imageData = ''
  recommendationForm.imageUrl = item.imageUrl || ''
  recommendationForm.imageName = item.hasImage ? '数据库现有图片' : ''
  recommendationForm.heat = item.heat
  recommendationForm.status = item.status
  recommendationFeedback.value = ''
  recommendationError.value = ''
  recommendationDialogOpen.value = true
}

const handleRecommendationImageSelect = (event) => {
  const file = event.target.files?.[0]
  event.target.value = ''
  if (!file) return
  if (!['image/jpeg', 'image/png', 'image/webp'].includes(file.type)) {
    recommendationError.value = '推荐图片仅支持 JPG、PNG 或 WebP 格式。'
    return
  }
  if (file.size > 8 * 1024 * 1024) {
    recommendationError.value = '推荐图片不能超过 8MB。'
    return
  }

  const reader = new FileReader()
  reader.onload = () => {
    recommendationForm.imageData = String(reader.result || '')
    recommendationForm.imageName = file.name
    recommendationError.value = ''
  }
  reader.onerror = () => {
    recommendationError.value = '图片读取失败，请重新选择。'
  }
  reader.readAsDataURL(file)
}

const clearSelectedRecommendationImage = () => {
  recommendationForm.imageData = ''
  recommendationForm.imageName = recommendationForm.imageUrl ? '数据库现有图片' : ''
}

const submitRecommendation = async () => {
  if (recommendationSubmitting.value) return
  const title = recommendationForm.title.trim()
  const category = recommendationForm.category.trim()
  const location = recommendationForm.location.trim()
  const excerpt = recommendationForm.excerpt.trim()
  const heat = Math.max(0, Number(recommendationForm.heat || 0))

  if (title.length < 6) {
    recommendationError.value = '推荐标题至少需要 6 个字。'
    return
  }
  if (!category || location.length < 2) {
    recommendationError.value = '请填写有效的场景分类和地点。'
    return
  }
  if (excerpt.length < 10) {
    recommendationError.value = '内容摘要至少需要 10 个字。'
    return
  }
  if (recommendationMode.value === 'create' && !recommendationForm.imageData) {
    recommendationError.value = '请上传推荐图片。'
    return
  }

  const payload = {
    title,
    category,
    location,
    excerpt,
    heat,
    status: recommendationForm.status,
  }
  if (recommendationForm.imageData) {
    payload.imageData = recommendationForm.imageData
  }
  recommendationSubmitting.value = true
  const result = await (
    recommendationMode.value === 'edit'
      ? updateRecommendation(recommendationForm.id, payload)
      : createRecommendation(payload)
  )
  recommendationSubmitting.value = false

  if (!result.ok) {
    recommendationError.value = result.message
    return
  }

  await Promise.all([refreshRecommendations(), refreshRecommendationStats()])
  recommendationFeedback.value = result.message
  recommendationDialogOpen.value = false
  resetRecommendationForm()
}

const removeRecommendation = (item) => {
  recommendationFeedback.value = ''
  recommendationError.value = ''
  recommendationDeleteDialog.item = item
  recommendationDeleteDialog.open = true
}

const closeRecommendationDeleteDialog = () => {
  recommendationDeleteDialog.open = false
  recommendationDeleteDialog.item = null
}

const confirmDeleteRecommendation = async () => {
  const target = recommendationDeleteDialog.item
  if (!target) return

  const result = await deleteRecommendation(target.id)
  if (!result.ok) {
    recommendationError.value = result.message
    closeRecommendationDeleteDialog()
    return
  }

  await Promise.all([refreshRecommendations(), refreshRecommendationStats()])
  recommendationFeedback.value = result.message
  closeRecommendationDeleteDialog()
}

const resetCommunityForm = () => {
  communityMode.value = 'create'
  communityForm.id = ''
  communityForm.title = ''
  communityForm.author = ''
  communityForm.category = '乡村趣事'
  communityForm.location = ''
  communityForm.excerpt = ''
  communityForm.likes = 0
  communityForm.comments = 0
  communityForm.shares = 0
  communityError.value = ''
}

const openCreateCommunityDialog = () => {
  resetCommunityForm()
  communityForm.author = adminName.value
  communityFeedback.value = ''
  communityDialogOpen.value = true
}

const closeCommunityDialog = () => {
  communityDialogOpen.value = false
  resetCommunityForm()
}

const editCommunityPost = (post) => {
  communityMode.value = 'edit'
  communityForm.id = post.id
  communityForm.title = post.title || ''
  communityForm.author = post.author || ''
  communityForm.category = post.category || '乡村趣事'
  communityForm.location = post.location || ''
  communityForm.excerpt = post.excerpt || post.content || ''
  communityForm.likes = Number(post.likes || 0)
  communityForm.comments = Number(post.comments || 0)
  communityForm.shares = Number(post.shares || 0)
  communityFeedback.value = ''
  communityError.value = ''
  communityDialogOpen.value = true
}

const submitCommunityPost = async () => {
  if (communitySubmitting.value) return
  const title = communityForm.title.trim()
  const author = communityForm.author.trim()
  const category = communityForm.category.trim()
  const location = communityForm.location.trim()
  const excerpt = communityForm.excerpt.trim()

  if (title.length < 6) {
    communityError.value = '帖子标题至少需要 6 个字。'
    return
  }
  if (author.length < 2 || !category) {
    communityError.value = '请填写有效的作者和内容分类。'
    return
  }
  if (excerpt.length < 10) {
    communityError.value = '帖子摘要至少需要 10 个字。'
    return
  }

  const payload = {
    title,
    author,
    category,
    location: location || '乡野社区',
    excerpt,
    likes: Math.max(0, Math.floor(Number(communityForm.likes || 0))),
    comments: Math.max(0, Math.floor(Number(communityForm.comments || 0))),
    shares: Math.max(0, Math.floor(Number(communityForm.shares || 0))),
    tags: [category, '社区内容'],
  }

  communitySubmitting.value = true
  const result = await (
    communityMode.value === 'edit'
      ? updateAdminCommunityPost(communityForm.id, payload)
      : createAdminCommunityPost(payload)
  )
  communitySubmitting.value = false

  if (!result.ok) {
    communityError.value = result.message
    communityFeedback.value = ''
    return
  }

  await Promise.all([refreshCommunityPosts(), refreshCommunityStats()])
  communityFeedback.value = result.message
  communityError.value = ''
  communityDialogOpen.value = false
  resetCommunityForm()
}

const removeCommunityPost = (post) => {
  communityFeedback.value = ''
  communityError.value = ''
  communityDeleteDialog.item = post
  communityDeleteDialog.open = true
}

const closeCommunityDeleteDialog = () => {
  communityDeleteDialog.open = false
  communityDeleteDialog.item = null
}

const confirmDeleteCommunityPost = async () => {
  const target = communityDeleteDialog.item
  if (!target) return

  const result = await deleteAdminCommunityPost(target.id)
  if (!result.ok) {
    communityError.value = result.message
    communityFeedback.value = ''
    closeCommunityDeleteDialog()
    return
  }

  await Promise.all([refreshCommunityPosts(), refreshCommunityStats()])
  communityFeedback.value = result.message
  communityError.value = ''
  closeCommunityDeleteDialog()
}

const formatCommunityTime = (post) => {
  if (post.updatedAt || post.createdAt) return formatDate(post.updatedAt || post.createdAt)
  return post.time || '历史内容'
}

const logout = () => {
  clearSession()
  router.push('/login')
}

watch([accountSearch, accountRoleFilter], () => {
  window.clearTimeout(accountSearchTimer)
  accountSearchTimer = window.setTimeout(refreshAccounts, 250)
})

watch([recommendationSearch, recommendationCategoryFilter, recommendationStatusFilter], () => {
  window.clearTimeout(recommendationSearchTimer)
  recommendationSearchTimer = window.setTimeout(refreshRecommendations, 250)
})

watch([communitySearch, communityCategoryFilter, communitySort], () => {
  window.clearTimeout(communitySearchTimer)
  communitySearchTimer = window.setTimeout(refreshCommunityPosts, 250)
})

onMounted(() => {
  Promise.all([
    refreshAccounts(),
    refreshAccountStats(),
    refreshRecommendations(),
    refreshRecommendationStats(),
    refreshCommunityPosts(),
    refreshCommunityStats(),
  ])
})

onBeforeUnmount(() => {
  window.clearTimeout(accountSearchTimer)
  window.clearTimeout(recommendationSearchTimer)
  window.clearTimeout(communitySearchTimer)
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

          <section class="admin-dashboard-visuals">
            <article class="admin-surface-panel admin-dashboard-chart-panel admin-dashboard-chart-panel--composition">
              <header class="admin-dashboard-chart-head">
                <div>
                  <strong>平台内容结构</strong>
                  <span>推荐、帖子与社区评论占比</span>
                </div>
                <i>实时</i>
              </header>
              <div class="admin-dashboard-donut-layout">
                <div class="admin-dashboard-donut" :style="dashboardCompositionStyle">
                  <div>
                    <span>内容总数</span>
                    <strong>{{ dashboardCompositionTotal }}</strong>
                  </div>
                </div>
                <div class="admin-dashboard-donut-legend">
                  <div v-for="item in dashboardComposition" :key="item.label">
                    <i :style="{ backgroundColor: item.color }"></i>
                    <span>{{ item.label }}</span>
                    <strong>{{ item.value }}</strong>
                    <small>
                      {{ dashboardCompositionTotal ? Math.round((item.value / dashboardCompositionTotal) * 100) : 0 }}%
                    </small>
                  </div>
                </div>
              </div>
              <div class="admin-dashboard-content-health">
                <div class="admin-dashboard-content-health__head">
                  <span>推荐内容状态</span>
                  <strong>{{ recommendationStats.total }} 条</strong>
                </div>
                <div class="admin-dashboard-content-health__track">
                  <i
                    v-for="item in dashboardRecommendationStatuses"
                    :key="item.label"
                    :style="{ width: item.width, backgroundColor: item.color }"
                  ></i>
                </div>
                <div class="admin-dashboard-content-health__legend">
                  <span v-for="item in dashboardRecommendationStatuses" :key="item.label">
                    <i :style="{ backgroundColor: item.color }"></i>{{ item.label }} {{ item.value }}
                  </span>
                </div>
                <div class="admin-dashboard-engagement-strip">
                  <div v-for="item in dashboardEngagementSummary" :key="item.label">
                    <i :style="{ backgroundColor: item.color }"></i>
                    <span>{{ item.label }}</span>
                    <strong>{{ item.value }}</strong>
                  </div>
                </div>
              </div>
            </article>

            <article class="admin-surface-panel admin-dashboard-chart-panel admin-dashboard-chart-panel--activity">
              <header class="admin-dashboard-chart-head">
                <div>
                  <strong>运营活跃度</strong>
                  <span>近7天新增用户、社区发帖与推荐更新</span>
                </div>
                <i>近7天</i>
              </header>
              <div class="admin-dashboard-highlight-row">
                <div v-for="item in dashboardHighlights" :key="item.label">
                  <span>{{ item.label }}</span>
                  <strong>{{ item.value }}</strong>
                  <small>{{ item.note }}</small>
                </div>
              </div>
              <div class="admin-dashboard-trend-chart">
                <svg viewBox="0 0 740 205" role="img" aria-label="最近7天平台运营趋势">
                  <g v-for="tick in dashboardTrend.ticks" :key="tick.y">
                    <line
                      :x1="dashboardTrend.left"
                      :x2="dashboardTrend.right"
                      :y1="tick.y"
                      :y2="tick.y"
                      class="admin-dashboard-chart-grid"
                    />
                    <text x="34" :y="tick.y + 4" text-anchor="end">{{ tick.label }}</text>
                  </g>
                  <g v-for="day in dashboardTrend.days" :key="day.key">
                    <line
                      :x1="day.x"
                      :x2="day.x"
                      y1="18"
                      :y2="dashboardTrend.bottom"
                      class="admin-dashboard-chart-grid admin-dashboard-chart-grid--vertical"
                    />
                    <text :x="day.x" y="188" text-anchor="middle">{{ day.label }}</text>
                  </g>
                  <g v-for="series in dashboardTrend.series" :key="series.label">
                    <path :d="series.path" :stroke="series.color" class="admin-dashboard-chart-line" />
                    <circle
                      v-for="point in series.points"
                      :key="`${series.label}-${point.x}`"
                      :cx="point.x"
                      :cy="point.y"
                      r="3"
                      :fill="series.color"
                    />
                  </g>
                </svg>
                <div class="admin-dashboard-chart-legend">
                  <span v-for="series in dashboardTrend.series" :key="series.label">
                    <i :style="{ backgroundColor: series.color }"></i>{{ series.label }} {{ series.total }}
                  </span>
                </div>
              </div>
            </article>
          </section>

          <section class="admin-dashboard-secondary-visuals">
            <article class="admin-surface-panel admin-dashboard-chart-panel admin-dashboard-chart-panel--categories">
              <header class="admin-dashboard-chart-head">
                <div>
                  <strong>分类内容分布</strong>
                  <span>推荐内容与社区帖子数量对比</span>
                </div>
                <div class="admin-dashboard-category-key">
                  <span><i></i>推荐</span>
                  <span><i></i>社区</span>
                </div>
              </header>
              <div v-if="dashboardCategoryRows.length" class="admin-dashboard-category-chart">
                <div v-for="item in dashboardCategoryRows" :key="item.label" class="admin-dashboard-category-row">
                  <span>{{ item.label }}</span>
                  <div class="admin-dashboard-category-bars">
                    <div>
                      <i class="admin-dashboard-category-row__recommend" :style="{ width: item.recommendationWidth }"></i>
                      <b>{{ item.recommendations }}</b>
                    </div>
                    <div>
                      <i class="admin-dashboard-category-row__post" :style="{ width: item.postWidth }"></i>
                      <b>{{ item.posts }}</b>
                    </div>
                  </div>
                  <strong>{{ item.total }}</strong>
                </div>
              </div>
              <p v-else class="admin-dashboard-chart-empty">暂无分类数据</p>
            </article>

            <article class="admin-surface-panel admin-dashboard-chart-panel">
              <header class="admin-dashboard-chart-head">
                <div>
                  <strong>用户增长趋势</strong>
                  <span>最近7天累计账号数量</span>
                </div>
                <i>{{ dashboardUserGrowth.lastValue }} 个</i>
              </header>
              <div class="admin-dashboard-user-summary">
                <div><span>普通用户</span><strong>{{ accountStats.users }}</strong></div>
                <div><span>管理员</span><strong>{{ accountStats.admins }}</strong></div>
                <div><span>活跃会话</span><strong>{{ accountStats.activeSessions }}</strong></div>
              </div>
              <div class="admin-dashboard-growth-chart">
                <svg viewBox="0 0 420 240" role="img" aria-label="最近7天用户增长趋势">
                  <line x1="34" x2="390" y1="202" y2="202" class="admin-dashboard-chart-grid" />
                  <line x1="34" x2="390" y1="110" y2="110" class="admin-dashboard-chart-grid" />
                  <path :d="dashboardUserGrowth.areaPath" class="admin-dashboard-growth-area" />
                  <path :d="dashboardUserGrowth.linePath" class="admin-dashboard-growth-line" />
                  <circle
                    v-for="point in dashboardUserGrowth.points"
                    :key="point.x"
                    :cx="point.x"
                    :cy="point.y"
                    r="3"
                    class="admin-dashboard-growth-dot"
                  />
                  <text
                    v-for="point in dashboardUserGrowth.points"
                    :key="`value-${point.x}`"
                    :x="point.x"
                    :y="Math.max(point.y - 10, 14)"
                    text-anchor="middle"
                    class="admin-dashboard-growth-value"
                  >{{ point.value }}</text>
                  <text
                    v-for="day in dashboardUserGrowth.days"
                    :key="day.label"
                    :x="day.x"
                    y="226"
                    text-anchor="middle"
                  >{{ day.label }}</text>
                </svg>
              </div>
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
          <section class="admin-card-grid admin-card-grid--compact admin-account-metrics admin-recommend-metrics">
            <article class="admin-metric-card admin-metric-card--total">
              <span class="admin-metric-card__icon">荐</span>
              <div>
                <strong>{{ recommendationStats.total }}</strong>
                <span>内容总量</span>
                <small>当前推荐内容池</small>
              </div>
            </article>
            <article class="admin-metric-card admin-metric-card--user">
              <span class="admin-metric-card__icon">上</span>
              <div>
                <strong>{{ recommendationStats.active }}</strong>
                <span>推荐中</span>
                <small>正在前台展示</small>
              </div>
            </article>
            <article class="admin-metric-card admin-metric-card--admin">
              <span class="admin-metric-card__icon">调</span>
              <div>
                <strong>{{ recommendationStats.pending }}</strong>
                <span>待调整</span>
                <small>等待内容优化</small>
              </div>
            </article>
            <article class="admin-metric-card admin-metric-card--chat">
              <span class="admin-metric-card__icon">停</span>
              <div>
                <strong>{{ recommendationStats.disabled }}</strong>
                <span>已停用</span>
                <small>暂不参与推荐</small>
              </div>
            </article>
          </section>

          <section class="admin-panel-grid admin-panel-grid--users">
            <article class="admin-surface-panel admin-surface-panel--wide admin-recommend-panel">
              <header class="admin-surface-panel__head admin-surface-panel__head--stack admin-account-list-head">
                <div>
                  <strong>推荐内容池</strong>
                  <span>支持查询、新增、编辑和删除，当前共 {{ filteredRecommendationRows.length }} 条结果</span>
                </div>
              </header>

              <p v-if="recommendationError" class="admin-account-message admin-account-message--error">
                {{ recommendationError }}
              </p>
              <p v-else-if="recommendationFeedback" class="admin-account-message admin-account-message--success">
                {{ recommendationFeedback }}
              </p>

              <div class="admin-account-toolbar">
                <div class="admin-account-tools admin-recommend-tools">
                  <label class="admin-account-search">
                    <span aria-hidden="true"></span>
                    <input
                      v-model.trim="recommendationSearch"
                      type="search"
                      placeholder="搜索标题、地点或摘要"
                      aria-label="搜索推荐内容"
                    />
                  </label>
                  <label class="admin-account-filter">
                    <select v-model="recommendationCategoryFilter" aria-label="筛选场景分类">
                      <option value="all">全部分类</option>
                      <option v-for="category in recommendationCategories" :key="category" :value="category">
                        {{ category }}
                      </option>
                    </select>
                  </label>
                  <label class="admin-account-filter">
                    <select v-model="recommendationStatusFilter" aria-label="筛选推荐状态">
                      <option value="all">全部状态</option>
                      <option value="推荐中">推荐中</option>
                      <option value="待调整">待调整</option>
                      <option value="已停用">已停用</option>
                    </select>
                  </label>
                  <button type="button" class="admin-add-account-btn" @click="openCreateRecommendationDialog">
                    <span aria-hidden="true">+</span>
                    新增推荐
                  </button>
                </div>
              </div>

              <div class="admin-table-grid admin-table-grid--recommend">
                <div class="admin-table-grid__head">
                  <span>推荐内容</span>
                  <span>场景分类</span>
                  <span>地点</span>
                  <span>热度</span>
                  <span>状态</span>
                  <span>操作</span>
                </div>
                <div v-for="item in filteredRecommendationRows" :key="item.id" class="admin-table-grid__row">
                  <span class="admin-recommend-title">
                    <img v-if="item.imageUrl" :src="item.imageUrl" :alt="item.title" />
                    <i v-else aria-hidden="true">图</i>
                    <span>
                      <b>{{ item.title }}</b>
                      <small>{{ item.excerpt }}</small>
                    </span>
                  </span>
                  <span>{{ item.category }}</span>
                  <span>{{ item.location }}</span>
                  <span class="admin-recommend-heat">{{ item.heat }}</span>
                  <span>
                    <b
                      :class="[
                        'admin-status-pill',
                        item.status === '推荐中' ? 'admin-status-pill--active' : '',
                        item.status === '已停用' ? 'admin-status-pill--disabled' : '',
                      ]"
                    >
                      {{ item.status }}
                    </b>
                  </span>
                  <span class="admin-row-actions">
                    <button type="button" @click="editRecommendation(item)">编辑</button>
                    <button
                      type="button"
                      class="admin-row-actions__danger"
                      @click.stop="removeRecommendation(item)"
                    >
                      删除
                    </button>
                  </span>
                </div>
                <div v-if="recommendationLoading" class="admin-table-grid__empty">正在加载推荐内容...</div>
                <div v-else-if="!filteredRecommendationRows.length" class="admin-table-grid__empty">
                  暂无匹配的推荐内容
                </div>
              </div>
            </article>
          </section>
        </template>

        <template v-else>
          <section class="admin-card-grid admin-card-grid--compact admin-account-metrics admin-community-metrics">
            <article class="admin-metric-card admin-metric-card--total">
              <span class="admin-metric-card__icon">帖</span>
              <div>
                <strong>{{ communityStats.posts }}</strong>
                <span>帖子总数</span>
                <small>当前社区内容量</small>
              </div>
            </article>
            <article class="admin-metric-card admin-metric-card--user">
              <span class="admin-metric-card__icon">评</span>
              <div>
                <strong>{{ communityStats.comments }}</strong>
                <span>评论总量</span>
                <small>用户讨论互动</small>
              </div>
            </article>
            <article class="admin-metric-card admin-metric-card--admin">
              <span class="admin-metric-card__icon">赞</span>
              <div>
                <strong>{{ communityStats.likes }}</strong>
                <span>累计点赞</span>
                <small>内容认可次数</small>
              </div>
            </article>
            <article class="admin-metric-card admin-metric-card--chat">
              <span class="admin-metric-card__icon">享</span>
              <div>
                <strong>{{ communityStats.shares }}</strong>
                <span>累计分享</span>
                <small>内容传播次数</small>
              </div>
            </article>
          </section>

          <section class="admin-panel-grid admin-panel-grid--users">
            <article class="admin-surface-panel admin-surface-panel--wide admin-community-panel">
              <header class="admin-surface-panel__head admin-surface-panel__head--stack admin-account-list-head">
                <div>
                  <strong>社区内容列表</strong>
                  <span>支持查询、新增、编辑和删除，当前共 {{ filteredCommunityPosts.length }} 条结果</span>
                </div>
              </header>

              <p v-if="communityError" class="admin-account-message admin-account-message--error">
                {{ communityError }}
              </p>
              <p v-else-if="communityFeedback" class="admin-account-message admin-account-message--success">
                {{ communityFeedback }}
              </p>

              <div class="admin-account-toolbar">
                <div class="admin-account-tools admin-community-tools">
                  <label class="admin-account-search">
                    <span aria-hidden="true"></span>
                    <input
                      v-model.trim="communitySearch"
                      type="search"
                      placeholder="搜索标题、作者、地点或摘要"
                      aria-label="搜索社区内容"
                    />
                  </label>
                  <label class="admin-account-filter">
                    <select v-model="communityCategoryFilter" aria-label="筛选社区分类">
                      <option value="all">全部分类</option>
                      <option v-for="category in recommendationCategories" :key="category" :value="category">
                        {{ category }}
                      </option>
                    </select>
                  </label>
                  <label class="admin-account-filter">
                    <select v-model="communitySort" aria-label="社区内容排序">
                      <option value="latest">最近更新</option>
                      <option value="popular">互动优先</option>
                    </select>
                  </label>
                  <button type="button" class="admin-add-account-btn" @click="openCreateCommunityDialog">
                    <span aria-hidden="true">+</span>
                    新增帖子
                  </button>
                </div>
              </div>

              <div class="admin-table-grid admin-table-grid--community">
                <div class="admin-table-grid__head">
                  <span>社区内容</span>
                  <span>作者</span>
                  <span>分类</span>
                  <span>互动数据</span>
                  <span>更新时间</span>
                  <span>操作</span>
                </div>
                <div v-if="communityLoading" class="admin-table-grid__empty">正在加载社区内容...</div>
                <div v-else v-for="post in filteredCommunityPosts" :key="post.id" class="admin-table-grid__row">
                  <span class="admin-recommend-title">
                    <b>{{ post.title }}</b>
                    <small>{{ post.excerpt || post.content || '暂无内容摘要' }}</small>
                  </span>
                  <span class="admin-community-author">
                    <i>{{ (post.author || '游').slice(0, 1) }}</i>
                    <b>{{ post.author || '游客用户' }}</b>
                  </span>
                  <span>{{ post.category || '未分类' }}</span>
                  <span class="admin-community-interactions">
                    <b>{{ post.likes || 0 }} 赞</b>
                    <small>{{ post.comments || 0 }} 评 · {{ post.shares || 0 }} 分享</small>
                  </span>
                  <span>{{ formatCommunityTime(post) }}</span>
                  <span class="admin-row-actions">
                    <button type="button" @click="editCommunityPost(post)">编辑</button>
                    <button
                      type="button"
                      class="admin-row-actions__danger"
                      @click.stop="removeCommunityPost(post)"
                    >
                      删除
                    </button>
                  </span>
                </div>
                <div v-if="!communityLoading && !filteredCommunityPosts.length" class="admin-table-grid__empty">
                  暂无匹配的社区内容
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
    <div
      v-if="recommendationDialogOpen"
      class="admin-dialog-backdrop"
      @click.self="closeRecommendationDialog"
    >
      <section
        class="admin-account-dialog admin-recommend-dialog"
        role="dialog"
        aria-modal="true"
        :aria-label="recommendationModeLabel"
      >
        <button
          type="button"
          class="admin-delete-dialog__close"
          aria-label="关闭弹窗"
          @click="closeRecommendationDialog"
        >
          <span aria-hidden="true">×</span>
        </button>

        <header class="admin-account-dialog__head">
          <div>
            <strong>{{ recommendationModeLabel }}</strong>
            <span>内容将由后端校验并保存到 MySQL 推荐内容表</span>
          </div>
          <i>{{ recommendationMode === 'edit' ? 'EDIT' : 'NEW' }}</i>
        </header>

        <form class="admin-account-form" @submit.prevent="submitRecommendation">
          <div class="admin-recommend-form-grid">
            <label class="admin-account-field admin-recommend-field--wide">
              <span>推荐标题</span>
              <input v-model.trim="recommendationForm.title" type="text" placeholder="至少 6 个字" />
            </label>

            <label class="admin-account-field">
              <span>场景分类</span>
              <select v-model="recommendationForm.category">
                <option v-for="category in recommendationCategories" :key="category" :value="category">
                  {{ category }}
                </option>
              </select>
            </label>

            <label class="admin-account-field">
              <span>地点</span>
              <input v-model.trim="recommendationForm.location" type="text" placeholder="例如 青石古巷" />
            </label>

            <label class="admin-account-field">
              <span>人工热度</span>
              <input v-model.number="recommendationForm.heat" type="number" min="0" step="1" />
            </label>

            <label class="admin-account-field">
              <span>推荐状态</span>
              <select v-model="recommendationForm.status">
                <option value="推荐中">推荐中</option>
                <option value="待调整">待调整</option>
                <option value="已停用">已停用</option>
              </select>
            </label>

            <label class="admin-account-field admin-recommend-field--wide">
              <span>内容摘要</span>
              <textarea
                v-model.trim="recommendationForm.excerpt"
                rows="4"
                placeholder="简要描述推荐理由、路线或体验亮点"
              ></textarea>
            </label>

            <div class="admin-account-field admin-recommend-field--wide">
              <span>推荐图片</span>
              <div class="admin-recommend-image-field">
                <img
                  v-if="recommendationForm.imageData || recommendationForm.imageUrl"
                  :src="recommendationForm.imageData || recommendationForm.imageUrl"
                  alt="推荐图片预览"
                />
                <div v-else class="admin-recommend-image-field__empty">暂无图片</div>
                <div class="admin-recommend-image-field__actions">
                  <label class="admin-recommend-image-button">
                    <span>{{ recommendationForm.imageUrl || recommendationForm.imageData ? '更换图片' : '选择图片' }}</span>
                    <input
                      type="file"
                      accept="image/jpeg,image/png,image/webp"
                      @change="handleRecommendationImageSelect"
                    />
                  </label>
                  <button
                    v-if="recommendationForm.imageData && recommendationForm.imageUrl"
                    type="button"
                    class="ghost-btn"
                    @click="clearSelectedRecommendationImage"
                  >
                    恢复原图
                  </button>
                  <small>{{ recommendationForm.imageName || '支持 JPG、PNG、WebP，最大 8MB' }}</small>
                </div>
              </div>
            </div>
          </div>

          <p v-if="recommendationError" class="admin-account-message admin-account-message--error">
            {{ recommendationError }}
          </p>

          <div class="admin-account-form__actions">
            <button type="submit" class="primary-btn" :disabled="recommendationSubmitting">
              {{ recommendationSubmitting ? '提交中...' : recommendationMode === 'edit' ? '保存修改' : '新增推荐' }}
            </button>
            <button type="button" class="ghost-btn" @click="closeRecommendationDialog">取消</button>
          </div>
        </form>
      </section>
    </div>
  </Teleport>

  <Teleport to="body">
    <div
      v-if="recommendationDeleteDialog.open"
      class="admin-dialog-backdrop"
      @click.self="closeRecommendationDeleteDialog"
    >
      <section class="admin-delete-dialog" role="dialog" aria-modal="true" aria-label="确认删除推荐内容">
        <button
          type="button"
          class="admin-delete-dialog__close"
          aria-label="关闭弹窗"
          @click="closeRecommendationDeleteDialog"
        >
          <span aria-hidden="true">×</span>
        </button>

        <header class="admin-delete-dialog__head">
          <span class="admin-delete-dialog__mark admin-delete-dialog__mark--danger">删</span>
          <div>
            <strong>确认删除推荐内容</strong>
            <p>删除后该内容会从 MySQL 推荐内容表中移除，且无法撤销。</p>
          </div>
        </header>

        <div v-if="recommendationDeleteDialog.item" class="admin-delete-dialog__account">
          <span>
            <small>标题</small>
            <b>{{ recommendationDeleteDialog.item.title }}</b>
          </span>
          <span>
            <small>分类</small>
            <b>{{ recommendationDeleteDialog.item.category }}</b>
          </span>
          <span>
            <small>状态</small>
            <b>{{ recommendationDeleteDialog.item.status }}</b>
          </span>
        </div>

        <footer class="admin-delete-dialog__actions">
          <button type="button" class="ghost-btn" @click="closeRecommendationDeleteDialog">取消</button>
          <button type="button" class="admin-delete-dialog__danger-btn" @click="confirmDeleteRecommendation">
            确认删除
          </button>
        </footer>
      </section>
    </div>
  </Teleport>

  <Teleport to="body">
    <div v-if="communityDialogOpen" class="admin-dialog-backdrop" @click.self="closeCommunityDialog">
      <section
        class="admin-account-dialog admin-recommend-dialog"
        role="dialog"
        aria-modal="true"
        :aria-label="communityModeLabel"
      >
        <button type="button" class="admin-delete-dialog__close" aria-label="关闭弹窗" @click="closeCommunityDialog">
          <span aria-hidden="true">×</span>
        </button>

        <header class="admin-account-dialog__head">
          <div>
            <strong>{{ communityModeLabel }}</strong>
            <span>提交后将写入数据库，并同步到乡野社区前台</span>
          </div>
          <i>{{ communityMode === 'edit' ? 'EDIT' : 'NEW' }}</i>
        </header>

        <form class="admin-account-form" @submit.prevent="submitCommunityPost">
          <div class="admin-recommend-form-grid">
            <label class="admin-account-field admin-recommend-field--wide">
              <span>帖子标题</span>
              <input v-model.trim="communityForm.title" type="text" placeholder="至少 6 个字" />
            </label>

            <label class="admin-account-field">
              <span>作者</span>
              <input v-model.trim="communityForm.author" type="text" placeholder="例如 乡野体验官" />
            </label>

            <label class="admin-account-field">
              <span>内容分类</span>
              <select v-model="communityForm.category">
                <option v-for="category in recommendationCategories" :key="category" :value="category">
                  {{ category }}
                </option>
              </select>
            </label>

            <label class="admin-account-field admin-recommend-field--wide">
              <span>地点</span>
              <input v-model.trim="communityForm.location" type="text" placeholder="例如 果香采摘园" />
            </label>

            <label class="admin-account-field">
              <span>点赞数</span>
              <input v-model.number="communityForm.likes" type="number" min="0" step="1" />
            </label>

            <label class="admin-account-field">
              <span>评论数</span>
              <input v-model.number="communityForm.comments" type="number" min="0" step="1" />
            </label>

            <label class="admin-account-field">
              <span>分享数</span>
              <input v-model.number="communityForm.shares" type="number" min="0" step="1" />
            </label>

            <label class="admin-account-field admin-recommend-field--wide">
              <span>内容摘要</span>
              <textarea
                v-model.trim="communityForm.excerpt"
                rows="4"
                placeholder="填写路线、体验过程或内容亮点"
              ></textarea>
            </label>
          </div>

          <p v-if="communityError" class="admin-account-message admin-account-message--error">
            {{ communityError }}
          </p>

          <div class="admin-account-form__actions">
            <button type="submit" class="primary-btn" :disabled="communitySubmitting">
              {{ communitySubmitting ? '提交中...' : communityMode === 'edit' ? '保存修改' : '新增帖子' }}
            </button>
            <button type="button" class="ghost-btn" @click="closeCommunityDialog">取消</button>
          </div>
        </form>
      </section>
    </div>
  </Teleport>

  <Teleport to="body">
    <div
      v-if="communityDeleteDialog.open"
      class="admin-dialog-backdrop"
      @click.self="closeCommunityDeleteDialog"
    >
      <section class="admin-delete-dialog" role="dialog" aria-modal="true" aria-label="确认删除社区帖子">
        <button
          type="button"
          class="admin-delete-dialog__close"
          aria-label="关闭弹窗"
          @click="closeCommunityDeleteDialog"
        >
          <span aria-hidden="true">×</span>
        </button>

        <header class="admin-delete-dialog__head">
          <span class="admin-delete-dialog__mark admin-delete-dialog__mark--danger">删</span>
          <div>
            <strong>确认删除社区帖子</strong>
            <p>删除后会从数据库和乡野社区前台同步移除，相关评论与互动记录也会删除。</p>
          </div>
        </header>

        <div v-if="communityDeleteDialog.item" class="admin-delete-dialog__account">
          <span>
            <small>标题</small>
            <b>{{ communityDeleteDialog.item.title }}</b>
          </span>
          <span>
            <small>作者</small>
            <b>{{ communityDeleteDialog.item.author || '游客用户' }}</b>
          </span>
          <span>
            <small>分类</small>
            <b>{{ communityDeleteDialog.item.category || '未分类' }}</b>
          </span>
        </div>

        <footer class="admin-delete-dialog__actions">
          <button type="button" class="ghost-btn" @click="closeCommunityDeleteDialog">取消</button>
          <button type="button" class="admin-delete-dialog__danger-btn" @click="confirmDeleteCommunityPost">
            确认删除
          </button>
        </footer>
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

.admin-dashboard-visuals,
.admin-dashboard-secondary-visuals {
  display: grid;
  gap: 1rem;
}

.admin-dashboard-visuals {
  grid-template-columns: minmax(340px, 0.8fr) minmax(520px, 1.4fr);
}

.admin-dashboard-secondary-visuals {
  grid-template-columns: minmax(480px, 1.15fr) minmax(340px, 0.85fr);
  align-items: stretch;
}

.admin-dashboard-chart-panel {
  min-width: 0;
  border-radius: 8px;
  background: rgba(255, 255, 255, 0.94);
  box-shadow: 0 12px 28px rgba(54, 83, 67, 0.07);
}

.admin-dashboard-chart-panel--composition {
  display: flex;
  flex-direction: column;
}

.admin-dashboard-chart-panel--categories {
  display: flex;
  flex-direction: column;
}

.admin-dashboard-chart-head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 1rem;
  margin-bottom: 1rem;
}

.admin-dashboard-chart-head > div:first-child {
  display: grid;
  gap: 0.25rem;
}

.admin-dashboard-chart-head strong {
  color: var(--title);
  font-size: 1.05rem;
  font-weight: 900;
}

.admin-dashboard-chart-head span {
  color: var(--text-soft);
  font-size: 0.82rem;
  font-weight: 700;
}

.admin-dashboard-chart-head > i {
  padding: 0.3rem 0.55rem;
  border-radius: 5px;
  background: rgba(86, 168, 111, 0.11);
  color: #43875a;
  font-size: 0.75rem;
  font-style: normal;
  font-weight: 900;
}

.admin-dashboard-donut-layout {
  display: grid;
  grid-template-columns: 180px minmax(0, 1fr);
  align-items: center;
  gap: 1.2rem;
  min-height: 220px;
}

.admin-dashboard-donut {
  position: relative;
  display: grid;
  place-items: center;
  width: 180px;
  aspect-ratio: 1;
  border-radius: 50%;
  overflow: hidden;
}

.admin-dashboard-donut > div {
  display: grid;
  place-items: center;
  width: 106px;
  aspect-ratio: 1;
  border-radius: 50%;
  background: #fff;
  box-shadow: 0 5px 18px rgba(54, 83, 67, 0.09);
}

.admin-dashboard-donut span {
  color: var(--text-soft);
  font-size: 0.76rem;
  font-weight: 800;
}

.admin-dashboard-donut strong {
  color: var(--title);
  font-size: 1.8rem;
  line-height: 1;
}

.admin-dashboard-donut-legend {
  display: grid;
}

.admin-dashboard-donut-legend > div {
  display: grid;
  grid-template-columns: 9px minmax(76px, 1fr) auto 38px;
  align-items: center;
  gap: 0.5rem;
  min-height: 50px;
  border-bottom: 1px solid rgba(220, 210, 191, 0.48);
}

.admin-dashboard-donut-legend > div:last-child {
  border-bottom: 0;
}

.admin-dashboard-donut-legend i,
.admin-dashboard-category-key i {
  width: 8px;
  height: 8px;
  border-radius: 2px;
}

.admin-dashboard-donut-legend span,
.admin-dashboard-donut-legend small {
  color: var(--text-soft);
  font-size: 0.78rem;
  font-weight: 800;
}

.admin-dashboard-donut-legend strong {
  color: var(--title);
  font-weight: 900;
}

.admin-dashboard-donut-legend small {
  text-align: right;
}

.admin-dashboard-content-health {
  margin-top: auto;
  padding-top: 1rem;
  border-top: 1px solid rgba(220, 210, 191, 0.55);
}

.admin-dashboard-content-health__head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 1rem;
  margin-bottom: 0.55rem;
  color: var(--text-soft);
  font-size: 0.78rem;
  font-weight: 800;
}

.admin-dashboard-content-health__head strong {
  color: var(--title);
}

.admin-dashboard-content-health__track {
  display: flex;
  overflow: hidden;
  height: 12px;
  border-radius: 3px;
  background: #edf0e9;
}

.admin-dashboard-content-health__track > i {
  display: block;
  height: 100%;
}

.admin-dashboard-content-health__legend {
  display: flex;
  flex-wrap: wrap;
  gap: 0.7rem;
  margin-top: 0.55rem;
}

.admin-dashboard-content-health__legend span {
  display: inline-flex;
  align-items: center;
  gap: 0.3rem;
  color: var(--text-soft);
  font-size: 0.72rem;
  font-weight: 800;
}

.admin-dashboard-content-health__legend i,
.admin-dashboard-engagement-strip i {
  width: 8px;
  height: 8px;
  border-radius: 2px;
}

.admin-dashboard-engagement-strip {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 0.55rem;
  margin-top: 0.85rem;
}

.admin-dashboard-engagement-strip > div {
  display: grid;
  grid-template-columns: 8px minmax(0, 1fr) auto;
  align-items: center;
  gap: 0.35rem;
  min-height: 42px;
  padding: 0.45rem 0.55rem;
  border: 1px solid rgba(220, 210, 191, 0.55);
  border-radius: 6px;
  background: #fafbf8;
}

.admin-dashboard-engagement-strip span {
  color: var(--text-soft);
  font-size: 0.72rem;
  font-weight: 800;
}

.admin-dashboard-engagement-strip strong {
  color: var(--title);
  font-size: 0.85rem;
  font-weight: 900;
}

.admin-dashboard-highlight-row {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  margin-bottom: 0.75rem;
  border: 1px solid rgba(220, 210, 191, 0.52);
  border-radius: 6px;
}

.admin-dashboard-highlight-row > div {
  display: grid;
  gap: 0.2rem;
  min-width: 0;
  padding: 0.75rem 0.9rem;
  border-right: 1px solid rgba(220, 210, 191, 0.52);
}

.admin-dashboard-highlight-row > div:last-child {
  border-right: 0;
}

.admin-dashboard-highlight-row span,
.admin-dashboard-highlight-row small {
  overflow: hidden;
  color: var(--text-soft);
  font-size: 0.75rem;
  font-weight: 700;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.admin-dashboard-highlight-row strong {
  color: #315f42;
  font-size: 1.4rem;
  font-weight: 900;
}

.admin-dashboard-trend-chart svg,
.admin-dashboard-growth-chart svg {
  display: block;
  width: 100%;
  height: auto;
}

.admin-dashboard-trend-chart {
  margin-top: 0.6rem;
  padding: 0.45rem 0.5rem 0.2rem;
  border-radius: 6px;
  background: #fbfcfa;
}

.admin-dashboard-trend-chart text,
.admin-dashboard-growth-chart text {
  fill: #7c887c;
  font-size: 10px;
  font-weight: 700;
}

.admin-dashboard-chart-grid {
  stroke: rgba(121, 137, 122, 0.18);
  stroke-width: 1;
  vector-effect: non-scaling-stroke;
}

.admin-dashboard-chart-grid--vertical {
  stroke-dasharray: 3 5;
}

.admin-dashboard-chart-line {
  fill: none;
  stroke-width: 2.5;
  stroke-linecap: round;
  stroke-linejoin: round;
  vector-effect: non-scaling-stroke;
}

.admin-dashboard-chart-legend {
  display: flex;
  justify-content: center;
  flex-wrap: wrap;
  gap: 1rem;
  margin-top: 0.2rem;
}

.admin-dashboard-chart-legend span {
  display: inline-flex;
  align-items: center;
  gap: 0.35rem;
  color: var(--text-soft);
  font-size: 0.75rem;
  font-weight: 800;
}

.admin-dashboard-chart-legend i {
  width: 18px;
  height: 3px;
  border-radius: 2px;
}

.admin-dashboard-category-key {
  display: flex;
  align-items: center;
  gap: 0.7rem;
}

.admin-dashboard-category-key span {
  display: inline-flex;
  align-items: center;
  gap: 0.3rem;
}

.admin-dashboard-category-key span:first-child i {
  background: #56a86f;
}

.admin-dashboard-category-key span:last-child i {
  background: #538bd1;
}

.admin-dashboard-category-chart {
  display: grid;
  flex: 1;
  grid-auto-rows: minmax(62px, 1fr);
  gap: 0.6rem;
}

.admin-dashboard-category-row {
  display: grid;
  grid-template-columns: 100px minmax(0, 1fr) 34px;
  align-items: center;
  gap: 0.8rem;
  min-height: 62px;
  padding: 0.55rem 0.65rem;
  border: 1px solid rgba(220, 210, 191, 0.52);
  border-radius: 6px;
  background: #fafbf8;
}

.admin-dashboard-category-row > span,
.admin-dashboard-category-row > strong {
  overflow: hidden;
  color: var(--text-soft);
  font-size: 0.8rem;
  font-weight: 900;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.admin-dashboard-category-row > strong {
  display: grid;
  place-items: center;
  width: 30px;
  height: 30px;
  border-radius: 5px;
  background: rgba(86, 168, 111, 0.11);
  color: var(--title);
  font-size: 0.85rem;
}

.admin-dashboard-category-bars {
  display: grid;
  gap: 6px;
}

.admin-dashboard-category-bars > div {
  position: relative;
  overflow: hidden;
  height: 17px;
  border-radius: 3px;
  background: #edf0e9;
}

.admin-dashboard-category-bars i {
  display: block;
  height: 100%;
  min-width: 0;
  border-radius: 3px;
  transition: width 0.35s ease;
}

.admin-dashboard-category-bars b {
  position: absolute;
  top: 50%;
  right: 6px;
  color: #536153;
  font-size: 0.66rem;
  font-weight: 900;
  line-height: 1;
  transform: translateY(-50%);
}

.admin-dashboard-category-row__recommend {
  background: #56a86f;
}

.admin-dashboard-category-row__post {
  background: #538bd1;
}

.admin-dashboard-chart-empty {
  padding: 2rem 0;
  color: var(--text-soft);
  text-align: center;
}

.admin-dashboard-growth-chart {
  min-height: 240px;
  display: grid;
  align-items: end;
  padding: 0.25rem 0.45rem 0;
  border-radius: 6px;
  background: #fbfcfa;
}

.admin-dashboard-user-summary {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  margin-bottom: 0.65rem;
  border: 1px solid rgba(220, 210, 191, 0.55);
  border-radius: 6px;
}

.admin-dashboard-user-summary > div {
  display: grid;
  gap: 0.15rem;
  padding: 0.55rem 0.65rem;
  border-right: 1px solid rgba(220, 210, 191, 0.55);
}

.admin-dashboard-user-summary > div:last-child {
  border-right: 0;
}

.admin-dashboard-user-summary span {
  overflow: hidden;
  color: var(--text-soft);
  font-size: 0.7rem;
  font-weight: 800;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.admin-dashboard-user-summary strong {
  color: var(--title);
  font-size: 1rem;
  font-weight: 900;
}

.admin-dashboard-growth-area {
  fill: rgba(86, 168, 111, 0.12);
}

.admin-dashboard-growth-line {
  fill: none;
  stroke: #56a86f;
  stroke-width: 2.5;
  stroke-linecap: round;
  stroke-linejoin: round;
  vector-effect: non-scaling-stroke;
}

.admin-dashboard-growth-dot {
  fill: #56a86f;
  stroke: #fff;
  stroke-width: 1.5;
  vector-effect: non-scaling-stroke;
}

.admin-dashboard-growth-value {
  fill: #3f7f55 !important;
  font-size: 9px !important;
  font-weight: 900 !important;
  paint-order: stroke;
  stroke: #fff;
  stroke-width: 3px;
  stroke-linejoin: round;
}

/* ========== 可视化动态效果 ========== */

/* 环形饼图旋转加载 + 呼吸动画 */
.admin-dashboard-donut {
  animation: donut-spin-in 0.8s ease-out forwards;
}

@keyframes donut-spin-in {
  from {
    transform: scale(0.6) rotate(-180deg);
    opacity: 0;
  }
  to {
    transform: scale(1) rotate(0);
    opacity: 1;
  }
}

.admin-dashboard-donut::before {
  content: '';
  position: absolute;
  inset: 8px;
  border-radius: 50%;
  background: conic-gradient(from 0deg, rgba(86, 168, 111, 0.15), transparent 60%, rgba(86, 168, 111, 0.15));
  opacity: 0;
  animation: donut-pulse 3s ease-in-out infinite 0.8s;
  pointer-events: none;
}

@keyframes donut-pulse {
  0%, 100% { opacity: 0.3; transform: scale(1); }
  50% { opacity: 0.6; transform: scale(1.05); }
}

/* 趋势折线图线条绘制动画 */
.admin-dashboard-chart-line {
  stroke-dasharray: 1000;
  stroke-dashoffset: 1000;
  animation: line-draw 1.2s ease-out forwards;
}

@keyframes line-draw {
  to {
    stroke-dashoffset: 0;
  }
}

/* 增长趋势线动画 */
.admin-dashboard-growth-line {
  stroke-dasharray: 1000;
  stroke-dashoffset: 1000;
  animation: growth-line-draw 1s ease-out forwards;
}

@keyframes growth-line-draw {
  to {
    stroke-dashoffset: 0;
  }
}

/* 填充区域渐入动画 */
.admin-dashboard-growth-area {
  opacity: 0;
  animation: area-fill 0.8s ease-out forwards 0.4s;
}

@keyframes area-fill {
  from { opacity: 0; }
  to { opacity: 1; }
}

/* 数据点脉动效果 */
.admin-dashboard-growth-dot {
  transform-origin: center;
  animation: dot-pulse 2s ease-in-out infinite;
}

.admin-dashboard-chart-line + circle {
  transform-origin: center;
  animation: data-dot-pulse 2.4s ease-in-out infinite;
}

@keyframes dot-pulse {
  0%, 100% { transform: scale(1); }
  50% { transform: scale(1.3); }
}

@keyframes data-dot-pulse {
  0%, 100% { transform: scale(1); opacity: 1; }
  50% { transform: scale(1.4); opacity: 0.8; }
}

/* 分类条形图增长动画 */
.admin-dashboard-category-bars i {
  display: block;
  height: 100%;
  min-width: 0;
  border-radius: 3px;
  transition: width 0.8s cubic-bezier(0.34, 1.56, 0.64, 1);
  transform-origin: left center;
}

/* 状态进度条动画 */
.admin-dashboard-content-health__track i {
  animation: progress-grow 0.7s ease-out forwards;
  transform-origin: left center;
}

@keyframes progress-grow {
  from { transform: scaleX(0); }
  to { transform: scaleX(1); }
}

/* 数据点数值标签淡入 */
.admin-dashboard-growth-value {
  opacity: 0;
  animation: value-fade-in 0.6s ease-out forwards 0.6s;
}

@keyframes value-fade-in {
  from { opacity: 0; transform: translateY(4px); }
  to { opacity: 1; transform: translateY(0); }
}

/* 统计卡片悬停上浮 + badge脉动 */
.admin-stat-card {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 1rem;
  min-height: 136px;
  padding: 1.2rem 1.25rem;
  transition:
    transform 0.3s cubic-bezier(0.34, 1.56, 0.64, 1),
    box-shadow 0.3s ease,
    background 0.3s ease;
}

.admin-stat-card:hover {
  transform: translateY(-6px);
  box-shadow: 0 22px 48px rgba(77, 92, 58, 0.14);
  background: rgba(255, 253, 249, 0.96);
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
  transition: transform 0.3s ease;
}

.admin-stat-card:hover .admin-stat-card__badge {
  transform: scale(1.05) rotate(5deg);
}

/* 数字跳动加载动画 */
.admin-stat-card strong {
  display: block;
  font-size: clamp(2rem, 3vw, 2.4rem);
  line-height: 1;
  animation: number-pop 0.5s cubic-bezier(0.34, 1.56, 0.64, 1) forwards;
}

@keyframes number-pop {
  from {
    opacity: 0;
    transform: scale(0.8) translateY(8px);
  }
  to {
    opacity: 1;
    transform: scale(1) translateY(0);
  }
}

/* 面板卡片入场动画 */
.admin-dashboard-chart-panel {
  min-width: 0;
  border-radius: 8px;
  background: rgba(255, 255, 255, 0.94);
  box-shadow: 0 12px 28px rgba(54, 83, 67, 0.07);
  opacity: 0;
  transform: translateY(12px);
  animation: panel-fade-in 0.6s ease-out forwards;
}

.admin-dashboard-chart-panel:nth-child(1) { animation-delay: 0.1s; }
.admin-dashboard-chart-panel:nth-child(2) { animation-delay: 0.2s; }
.admin-dashboard-chart-panel:nth-child(3) { animation-delay: 0.3s; }
.admin-dashboard-chart-panel:nth-child(4) { animation-delay: 0.4s; }

@keyframes panel-fade-in {
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.admin-dashboard-chart-panel:hover {
  box-shadow: 0 16px 42px rgba(54, 83, 67, 0.12);
  transform: translateY(-2px);
  transition: box-shadow 0.3s ease, transform 0.3s ease, opacity 0.6s ease;
}

/* 环形图例项悬停 */
.admin-dashboard-donut-legend > div {
  display: grid;
  grid-template-columns: 9px minmax(76px, 1fr) auto 38px;
  align-items: center;
  gap: 0.5rem;
  min-height: 50px;
  border-bottom: 1px solid rgba(220, 210, 191, 0.48);
  transition: background 0.2s ease, padding 0.2s ease;
}

.admin-dashboard-donut-legend > div:hover {
  background: rgba(86, 168, 111, 0.04);
  padding-left: 8px;
}

.admin-dashboard-donut-legend > div i {
  transition: transform 0.2s ease;
}

.admin-dashboard-donut-legend > div:hover i {
  transform: scale(1.4);
}

/*  engagement strip 悬停效果 */
.admin-dashboard-engagement-strip > div {
  display: grid;
  grid-template-columns: 8px minmax(0, 1fr) auto;
  align-items: center;
  gap: 0.35rem;
  min-height: 42px;
  padding: 0.45rem 0.55rem;
  border: 1px solid rgba(220, 210, 191, 0.55);
  border-radius: 6px;
  background: #fafbf8;
  transition: all 0.25s ease;
}

.admin-dashboard-engagement-strip > div:hover {
  border-color: rgba(86, 168, 111, 0.45);
  background: rgba(86, 168, 111, 0.05);
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(86, 168, 111, 0.12);
}

/* 分类分布行悬停 */
.admin-dashboard-category-row {
  display: grid;
  grid-template-columns: 100px minmax(0, 1fr) 34px;
  align-items: center;
  gap: 0.8rem;
  min-height: 62px;
  padding: 0.55rem 0.65rem;
  border: 1px solid rgba(220, 210, 191, 0.52);
  border-radius: 6px;
  background: #fafbf8;
  transition: all 0.25s ease;
}

.admin-dashboard-category-row:hover {
  border-color: rgba(86, 168, 111, 0.55);
  background: rgba(86, 168, 111, 0.03);
  transform: translateX(4px);
  box-shadow: 0 3px 10px rgba(54, 83, 67, 0.08);
}

/* 高亮数据框悬浮 */
.admin-dashboard-highlight-row > div {
  display: grid;
  gap: 0.2rem;
  min-width: 0;
  padding: 0.75rem 0.9rem;
  border-right: 1px solid rgba(220, 210, 191, 0.52);
  transition: background 0.25s ease, transform 0.25s ease;
}

.admin-dashboard-highlight-row > div:hover {
  background: rgba(86, 168, 111, 0.06);
  transform: translateY(-2px);
}

/* X轴刻度淡入 */
.admin-dashboard-trend-chart text,
.admin-dashboard-growth-chart text {
  fill: #7c887c;
  font-size: 10px;
  font-weight: 700;
  opacity: 0;
  animation: tick-fade-in 0.5s ease-out forwards 0.5s;
}

@keyframes tick-fade-in {
  to { opacity: 1; }
}

/* 网格线淡入 */
.admin-dashboard-chart-grid {
  stroke: rgba(121, 137, 122, 0.18);
  stroke-width: 1;
  vector-effect: non-scaling-stroke;
  opacity: 0;
  animation: grid-fade-in 0.4s ease-out forwards 0.2s;
}

@keyframes grid-fade-in {
  to { opacity: 1; }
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

.admin-recommend-tools {
  grid-template-columns: minmax(240px, 1fr) 180px 160px 150px;
}

.admin-community-tools {
  grid-template-columns: minmax(260px, 1fr) 180px 160px 150px;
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

.admin-status-pill--disabled {
  background: rgba(112, 117, 108, 0.12);
  color: #6d746b;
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
  grid-template-columns: minmax(220px, 1.45fr) 0.75fr 0.8fr 0.45fr 0.65fr 126px;
}

.admin-table-grid--recommend .admin-table-grid__row {
  min-height: 88px;
  transition: background-color 0.2s ease;
}

.admin-table-grid--recommend .admin-table-grid__row:hover {
  background: rgba(255, 253, 249, 0.98);
}

.admin-recommend-title {
  display: grid;
  grid-template-columns: 58px minmax(0, 1fr);
  align-items: center;
  gap: 0.75rem;
  min-width: 0;
}

.admin-recommend-title > img,
.admin-recommend-title > i {
  width: 58px;
  height: 48px;
  border-radius: 6px;
  object-fit: cover;
}

.admin-recommend-title > i {
  display: grid;
  place-items: center;
  background: rgba(229, 237, 216, 0.8);
  color: var(--primary-deep);
  font-style: normal;
  font-weight: 900;
}

.admin-recommend-title > span {
  display: grid;
  gap: 0.3rem;
  min-width: 0;
}

.admin-recommend-title b {
  overflow: hidden;
  color: var(--title);
  font-weight: 900;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.admin-recommend-title small {
  display: -webkit-box;
  overflow: hidden;
  color: var(--text-soft);
  font-size: 0.8rem;
  line-height: 1.45;
  -webkit-box-orient: vertical;
  -webkit-line-clamp: 2;
}

.admin-recommend-heat {
  color: #98681f;
  font-size: 1.05rem;
  font-weight: 900;
}

.admin-table-grid--community .admin-table-grid__head,
.admin-table-grid--community .admin-table-grid__row {
  grid-template-columns: minmax(220px, 1.4fr) 0.72fr 0.65fr 0.85fr 0.72fr 126px;
}

.admin-table-grid--community .admin-table-grid__row {
  min-height: 88px;
  transition: background-color 0.2s ease;
}

.admin-table-grid--community .admin-table-grid__row:hover {
  background: rgba(255, 253, 249, 0.98);
}

.admin-community-author {
  display: flex;
  align-items: center;
  gap: 0.55rem;
  min-width: 0;
}

.admin-community-author i {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 34px;
  height: 34px;
  flex: 0 0 34px;
  border-radius: 12px;
  background: rgba(122, 166, 173, 0.14);
  color: #426f72;
  font-style: normal;
  font-weight: 900;
}

.admin-community-author b {
  overflow: hidden;
  color: var(--title);
  font-weight: 800;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.admin-community-interactions {
  display: grid;
  gap: 0.2rem;
}

.admin-community-interactions b {
  color: var(--title);
  font-weight: 900;
}

.admin-community-interactions small {
  color: var(--text-soft);
  font-size: 0.78rem;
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

.admin-recommend-dialog {
  width: min(660px, 100%);
}

.admin-recommend-form-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 1rem;
}

.admin-recommend-field--wide {
  grid-column: 1 / -1;
}

.admin-recommend-dialog textarea {
  width: 100%;
  min-height: 112px;
  padding: 0.9rem 1.1rem;
  resize: vertical;
  border: 1px solid rgba(220, 210, 191, 0.88);
  border-radius: 18px;
  outline: none;
  background: rgba(255, 253, 249, 0.94);
  color: var(--text);
  font: inherit;
  font-weight: 700;
  line-height: 1.6;
  box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.72);
}

.admin-recommend-dialog textarea:focus {
  border-color: rgba(95, 127, 75, 0.62);
  box-shadow: 0 0 0 4px rgba(95, 127, 75, 0.12);
}

.admin-recommend-image-field {
  display: grid;
  grid-template-columns: 180px minmax(0, 1fr);
  gap: 1rem;
  align-items: center;
  padding: 0.8rem;
  border: 1px solid rgba(220, 210, 191, 0.88);
  border-radius: 8px;
  background: rgba(255, 253, 249, 0.72);
}

.admin-recommend-image-field > img,
.admin-recommend-image-field__empty {
  width: 180px;
  aspect-ratio: 16 / 10;
  border-radius: 6px;
  object-fit: cover;
}

.admin-recommend-image-field__empty {
  display: grid;
  place-items: center;
  background: rgba(229, 237, 216, 0.72);
  color: var(--text-soft);
  font-weight: 800;
}

.admin-recommend-image-field__actions {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.65rem;
  min-width: 0;
}

.admin-recommend-image-field__actions small {
  flex-basis: 100%;
  overflow-wrap: anywhere;
  color: var(--text-soft);
}

.admin-recommend-image-button {
  display: inline-flex;
  align-items: center;
  min-height: 40px;
  padding: 0.55rem 0.9rem;
  border-radius: 6px;
  background: var(--primary-deep);
  color: #fff;
  cursor: pointer;
  font-weight: 800;
}

.admin-recommend-image-button input {
  position: absolute;
  width: 1px;
  height: 1px;
  opacity: 0;
  pointer-events: none;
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
  .admin-dashboard-visuals,
  .admin-dashboard-secondary-visuals {
    grid-template-columns: 1fr;
  }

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

  .admin-dashboard-donut-layout {
    grid-template-columns: 1fr;
    justify-items: center;
  }

  .admin-dashboard-donut-legend {
    width: 100%;
  }

  .admin-dashboard-highlight-row {
    grid-template-columns: 1fr;
  }

  .admin-dashboard-highlight-row > div {
    border-right: 0;
    border-bottom: 1px solid rgba(220, 210, 191, 0.52);
  }

  .admin-dashboard-highlight-row > div:last-child {
    border-bottom: 0;
  }

  .admin-dashboard-chart-head {
    flex-wrap: wrap;
  }

  .admin-dashboard-category-row {
    grid-template-columns: 76px minmax(0, 1fr) 28px;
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

  .admin-recommend-tools {
    grid-template-columns: 1fr;
  }

  .admin-community-tools {
    grid-template-columns: 1fr;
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

  .admin-table-grid--recommend .admin-table-grid__head,
  .admin-table-grid--recommend .admin-table-grid__row {
    min-width: 980px;
  }

  .admin-table-grid--community .admin-table-grid__head,
  .admin-table-grid--community .admin-table-grid__row {
    min-width: 1040px;
  }

  .admin-account-dialog {
    padding: 1.1rem;
  }

  .admin-account-dialog__head {
    align-items: flex-start;
  }

  .admin-recommend-form-grid {
    grid-template-columns: 1fr;
  }

  .admin-recommend-field--wide {
    grid-column: auto;
  }

  .admin-recommend-image-field {
    grid-template-columns: 1fr;
  }

  .admin-recommend-image-field > img,
  .admin-recommend-image-field__empty {
    width: 100%;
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