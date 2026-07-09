<script setup>
import { computed } from 'vue'
import { useRouter } from 'vue-router'
import { clearSession, getAccounts, getSession } from '../utils/auth'

const router = useRouter()

const COMMUNITY_STORAGE_KEY = 'rural_tour_community_posts'
const chatHistoryKey = 'rural_tour_chat_history'

const adminSession = getSession() || {}
const accounts = getAccounts()
const communityPosts = JSON.parse(localStorage.getItem(COMMUNITY_STORAGE_KEY) || '[]')
const chatHistory = JSON.parse(localStorage.getItem(chatHistoryKey) || '[]')

const adminName = computed(() => adminSession.displayName || adminSession.account || '管理员')
const userAccounts = computed(() => accounts.filter((item) => item.role === 'user'))
const adminAccounts = computed(() => accounts.filter((item) => item.role === 'admin'))
const latestAccounts = computed(() => [...accounts].sort((a, b) => b.createdAt - a.createdAt).slice(0, 5))
const topPosts = computed(() => [...communityPosts].sort((a, b) => (b.likes || 0) - (a.likes || 0)).slice(0, 4))

const overviewCards = computed(() => [
  { label: '用户账号', value: `${userAccounts.value.length}`, note: '可进入前台项目' },
  { label: '管理员账号', value: `${adminAccounts.value.length}`, note: '可进入后台' },
  { label: '社区内容', value: `${communityPosts.length}`, note: '来自乡野社区' },
  { label: 'AI 会话', value: `${chatHistory.length}`, note: '累计聊天记录' },
])

const actionCards = [
  {
    title: '切换用户入口',
    text: '返回登录页，用用户身份进入现有乡村旅游项目。',
    action: '回登录页',
    handler: () => router.push('/login'),
  },
  {
    title: '账号分流检查',
    text: '确认注册时是否选择了正确角色，避免用户误入后台。',
    action: '查看登录页',
    handler: () => router.push('/login'),
  },
  {
    title: '内容巡检',
    text: '优先检查点赞高、传播快的社区内容，便于演示运营视角。',
    action: '查看热帖',
    handler: () => window.scrollTo({ top: document.body.scrollHeight * 0.45, behavior: 'smooth' }),
  },
]

const formatDate = (value) => {
  if (!value) return '刚刚创建'
  return new Date(value).toLocaleString('zh-CN', {
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit',
  })
}

const logout = () => {
  clearSession()
  router.push('/login')
}
</script>

<template>
  <main class="admin-shell">
    <section class="admin-hero admin-panel">
      <div class="admin-hero__content">
        <div>
          <p class="admin-badge">Admin Console</p>
          <h1>管理员后台已接入角色登录分流。</h1>
          <p class="admin-summary">
            这里是给管理员看的演示后台。现在用户登录会进入原有乡村旅游项目，管理员登录会直接落到这个后台看板。
          </p>
        </div>

        <div class="admin-hero__actions">
          <button type="button" class="primary-btn" @click="router.push('/login')">切换到用户入口</button>
          <button type="button" class="ghost-btn" @click="router.push('/login')">返回登录页</button>
          <button type="button" class="ghost-btn ghost-btn--danger" @click="logout">退出管理员</button>
        </div>
      </div>

      <div class="admin-hero__side">
        <article class="admin-profile-card">
          <span>当前身份</span>
          <strong>{{ adminName }}</strong>
          <small>{{ adminSession.account || 'admin' }} · 管理员</small>
        </article>
        <div class="admin-overview-grid">
          <article v-for="card in overviewCards" :key="card.label" class="admin-overview-card">
            <span>{{ card.label }}</span>
            <strong>{{ card.value }}</strong>
            <small>{{ card.note }}</small>
          </article>
        </div>
      </div>
    </section>

    <section class="admin-layout">
      <div class="admin-main">
        <section class="admin-panel admin-section">
          <div class="admin-section__head">
            <div>
              <span>运营动作</span>
              <h2>后台演示入口</h2>
            </div>
          </div>

          <div class="admin-action-grid">
            <article v-for="card in actionCards" :key="card.title" class="admin-action-card">
              <strong>{{ card.title }}</strong>
              <p>{{ card.text }}</p>
              <button type="button" class="ghost-btn" @click="card.handler">{{ card.action }}</button>
            </article>
          </div>
        </section>

        <section class="admin-panel admin-section">
          <div class="admin-section__head">
            <div>
              <span>最近账号</span>
              <h2>注册与角色概览</h2>
            </div>
          </div>

          <div class="admin-table">
            <div class="admin-table__row admin-table__row--head">
              <span>账号</span>
              <span>昵称</span>
              <span>角色</span>
              <span>创建时间</span>
            </div>
            <div v-for="item in latestAccounts" :key="item.id" class="admin-table__row">
              <span>{{ item.account }}</span>
              <span>{{ item.displayName || item.account }}</span>
              <span>
                <i :class="['admin-role-dot', `admin-role-dot--${item.role}`]"></i>
                {{ item.role === 'admin' ? '管理员' : '用户' }}
              </span>
              <span>{{ formatDate(item.createdAt) }}</span>
            </div>
          </div>
        </section>
      </div>

      <aside class="admin-side">
        <section class="admin-panel admin-section">
          <div class="admin-section__head">
            <div>
              <span>社区热度</span>
              <h2>点赞较高内容</h2>
            </div>
          </div>

          <div v-if="topPosts.length" class="admin-post-list">
            <article v-for="post in topPosts" :key="post.id" class="admin-post-card">
              <strong>{{ post.title }}</strong>
              <p>{{ post.author || '匿名用户' }} · {{ post.category || '乡野社区' }}</p>
              <small>{{ post.likes || 0 }} 赞 · {{ post.favorites || 0 }} 收藏 · {{ post.shares || 0 }} 分享</small>
            </article>
          </div>
          <p v-else class="admin-empty">社区还没有新内容，去前台发几条就会同步显示在这里。</p>
        </section>

        <section class="admin-panel admin-section admin-section--soft">
          <div class="admin-section__head">
            <div>
              <span>说明</span>
              <h2>这版后台已具备</h2>
            </div>
          </div>
          <ul class="admin-checklist">
            <li>支持管理员账号注册与登录</li>
            <li>支持用户与管理员角色分流</li>
            <li>支持前后台跳转与独立守卫</li>
            <li>支持读取现有社区和 AI 会话数据做展示</li>
          </ul>
        </section>
      </aside>
    </section>
  </main>
</template>

<style scoped>
.admin-shell {
  width: min(1240px, calc(100% - 32px));
  margin: 0 auto;
  padding: 28px 0 56px;
}

.admin-panel {
  position: relative;
  overflow: hidden;
  border: 1px solid rgba(220, 210, 191, 0.88);
  border-radius: 30px;
  background: rgba(255, 252, 247, 0.94);
  box-shadow: var(--shadow);
}

.admin-panel::before {
  content: '';
  position: absolute;
  inset: auto -48px -72px auto;
  width: 200px;
  height: 200px;
  border-radius: 50%;
  background: radial-gradient(circle, rgba(122, 166, 173, 0.16), transparent 70%);
  pointer-events: none;
}

.admin-hero,
.admin-layout,
.admin-overview-grid,
.admin-action-grid,
.admin-table,
.admin-post-list {
  display: grid;
}

.admin-hero {
  grid-template-columns: minmax(0, 1.08fr) minmax(320px, 0.92fr);
  gap: 18px;
  padding: 1.6rem;
  background:
    radial-gradient(circle at top right, rgba(122, 166, 173, 0.16), transparent 24%),
    radial-gradient(circle at left bottom, rgba(217, 137, 91, 0.14), transparent 30%),
    linear-gradient(180deg, rgba(255, 252, 247, 0.98) 0%, rgba(240, 245, 234, 0.95) 100%);
}

.admin-hero__content,
.admin-hero__side,
.admin-section {
  position: relative;
  z-index: 1;
}

.admin-badge,
.admin-section__head span,
.admin-overview-card span,
.admin-profile-card span,
.admin-post-card p,
.admin-empty,
.admin-checklist {
  color: var(--text-soft);
}

.admin-badge {
  display: inline-flex;
  min-height: 38px;
  padding: 0.5rem 0.9rem;
  border-radius: 999px;
  border: 1px solid rgba(220, 210, 191, 0.9);
  background: rgba(255, 253, 249, 0.82);
}

.admin-hero h1,
.admin-section__head h2,
.admin-profile-card strong,
.admin-overview-card strong,
.admin-action-card strong,
.admin-post-card strong,
.admin-table__row--head {
  color: var(--title);
}

.admin-hero h1 {
  max-width: 10ch;
  margin-top: 0.95rem;
  font-size: clamp(2.8rem, 4.8vw, 4.8rem);
  line-height: 0.98;
}

.admin-summary {
  max-width: 36rem;
  margin-top: 1rem;
  color: var(--text-soft);
  font-size: 1.04rem;
}

.admin-hero__actions {
  display: flex;
  flex-wrap: wrap;
  gap: 0.8rem;
  margin-top: 1.5rem;
}

.ghost-btn--danger {
  border-color: rgba(182, 94, 79, 0.24);
  background: rgba(182, 94, 79, 0.08);
  color: #9d4a3a;
}

.admin-hero__side {
  display: grid;
  gap: 14px;
}

.admin-profile-card,
.admin-overview-card,
.admin-action-card,
.admin-post-card,
.admin-table__row {
  border: 1px solid var(--line-soft);
  border-radius: 22px;
  background: rgba(255, 253, 249, 0.82);
}

.admin-profile-card {
  display: grid;
  gap: 0.3rem;
  padding: 1.1rem;
}

.admin-profile-card strong {
  font-size: 1.55rem;
}

.admin-profile-card small,
.admin-overview-card small,
.admin-action-card p,
.admin-post-card small,
.admin-table__row {
  color: var(--text-soft);
}

.admin-overview-grid {
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 12px;
}

.admin-overview-card {
  display: grid;
  gap: 0.25rem;
  min-height: 116px;
  padding: 1rem;
}

.admin-overview-card strong {
  font-size: 1.8rem;
  line-height: 1;
}

.admin-layout {
  grid-template-columns: minmax(0, 1.08fr) 340px;
  gap: 18px;
  align-items: start;
  margin-top: 18px;
}

.admin-main,
.admin-side {
  display: grid;
  gap: 18px;
}

.admin-section {
  padding: 1.4rem;
}

.admin-section--soft {
  background: linear-gradient(180deg, rgba(255, 252, 247, 0.98) 0%, rgba(245, 237, 226, 0.95) 100%);
}

.admin-action-grid {
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 12px;
  margin-top: 1rem;
}

.admin-action-card {
  display: grid;
  gap: 0.7rem;
  padding: 1rem;
}

.admin-table {
  gap: 10px;
  margin-top: 1rem;
}

.admin-table__row {
  display: grid;
  grid-template-columns: 1.1fr 1fr 0.8fr 1fr;
  gap: 12px;
  align-items: center;
  padding: 0.95rem 1rem;
}

.admin-table__row--head {
  background: rgba(229, 237, 216, 0.46);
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
  background: #7aa6ad;
}

.admin-post-list {
  gap: 12px;
  margin-top: 1rem;
}

.admin-post-card {
  display: grid;
  gap: 0.35rem;
  padding: 1rem;
}

.admin-checklist {
  margin-top: 1rem;
  padding-left: 1.1rem;
}

.admin-checklist li + li {
  margin-top: 0.45rem;
}

@media (max-width: 1100px) {
  .admin-hero,
  .admin-layout {
    grid-template-columns: 1fr;
  }

  .admin-hero h1 {
    max-width: none;
  }
}

@media (max-width: 760px) {
  .admin-shell {
    width: min(100% - 24px, 1240px);
  }

  .admin-panel,
  .admin-profile-card,
  .admin-overview-card,
  .admin-action-card,
  .admin-post-card,
  .admin-table__row {
    border-radius: 20px;
  }

  .admin-hero,
  .admin-section,
  .admin-action-grid,
  .admin-overview-grid,
  .admin-table__row {
    grid-template-columns: 1fr;
  }

  .admin-hero,
  .admin-section {
    padding: 1.1rem;
  }

  .admin-hero__actions,
  .admin-hero__actions button,
  .admin-action-card button {
    width: 100%;
  }
}
</style>
