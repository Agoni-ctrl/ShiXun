<script setup>
import { computed, ref } from 'vue'
import { useRouter } from 'vue-router'
import { clearSession, getAccounts, getSession } from '../utils/auth'

const router = useRouter()

const COMMUNITY_STORAGE_KEY = 'rural_tour_community_posts'
const CHAT_HISTORY_KEY = 'rural_tour_chat_history'

const adminSession = getSession() || {}
const accounts = getAccounts()
const communityPosts = JSON.parse(localStorage.getItem(COMMUNITY_STORAGE_KEY) || '[]')
const chatHistory = JSON.parse(localStorage.getItem(CHAT_HISTORY_KEY) || '[]')

const activeSection = ref('dashboard')

const navItems = [
  { key: 'dashboard', label: '仪表盘' },
  { key: 'users', label: '用户管理' },
  { key: 'recommend', label: '乡村推荐管理' },
  { key: 'community', label: '乡野社区管理' },
]

const adminName = computed(() => adminSession.displayName || adminSession.account || '平台管理员')
const adminAccount = computed(() => adminSession.account || 'admin01')
const allPosts = computed(() => [...communityPosts])
const userAccounts = computed(() => accounts.filter((item) => item.role === 'user'))
const adminAccounts = computed(() => accounts.filter((item) => item.role === 'admin'))
const latestAccounts = computed(() => [...accounts].sort((a, b) => (b.createdAt || 0) - (a.createdAt || 0)))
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
  { label: '用户总数', value: `${userAccounts.value.length}`, note: '前台访问账号', accent: 'sky' },
  { label: '管理员账号', value: `${adminAccounts.value.length}`, note: '后台可登录角色', accent: 'leaf' },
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

const accountStats = computed(() => ({
  total: accounts.length,
  users: userAccounts.value.length,
  admins: adminAccounts.value.length,
  chats: chatHistory.length,
}))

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

const logout = () => {
  clearSession()
  router.push('/login')
}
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
          <section class="admin-card-grid admin-card-grid--compact">
            <article class="admin-metric-card">
              <strong>{{ accountStats.total }}</strong>
              <span>账号总量</span>
            </article>
            <article class="admin-metric-card">
              <strong>{{ accountStats.users }}</strong>
              <span>用户账号</span>
            </article>
            <article class="admin-metric-card">
              <strong>{{ accountStats.admins }}</strong>
              <span>管理员账号</span>
            </article>
            <article class="admin-metric-card">
              <strong>{{ accountStats.chats }}</strong>
              <span>AI 会话</span>
            </article>
          </section>

          <section class="admin-surface-panel">
            <header class="admin-surface-panel__head">
              <div>
                <strong>账号列表</strong>
                <span>保留现有角色分流逻辑，仅做管理视图重组</span>
              </div>
            </header>

            <div class="admin-table-grid admin-table-grid--accounts">
              <div class="admin-table-grid__head">
                <span>账号</span>
                <span>昵称</span>
                <span>角色</span>
                <span>创建时间</span>
              </div>
              <div v-for="item in latestAccounts" :key="item.id" class="admin-table-grid__row">
                <span>{{ item.account }}</span>
                <span>{{ item.displayName || item.account }}</span>
                <span>
                  <i :class="['admin-role-dot', `admin-role-dot--${item.role}`]"></i>
                  {{ roleLabel(item.role) }}
                </span>
                <span>{{ formatDate(item.createdAt) }}</span>
              </div>
            </div>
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
  border-radius: 18px;
}

.admin-table-grid__head,
.admin-table-grid__row {
  display: grid;
  align-items: center;
  gap: 1rem;
  padding: 0.95rem 1rem;
}

.admin-table-grid__head {
  background: rgba(229, 237, 216, 0.64);
}

.admin-table-grid__row {
  color: var(--text-soft);
  border-top: 1px solid rgba(220, 210, 191, 0.5);
  background: rgba(255, 253, 249, 0.88);
}

.admin-table-grid--accounts .admin-table-grid__head,
.admin-table-grid--accounts .admin-table-grid__row {
  grid-template-columns: 1.1fr 1fr 0.8fr 1fr;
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

  .admin-list-table__row,
  .admin-tag-stack__row {
    border-radius: 14px;
  }
}
</style>
