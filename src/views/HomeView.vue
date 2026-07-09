<script setup>
import { computed } from 'vue'
import { useRouter } from 'vue-router'
import AppHeader from '../components/AppHeader.vue'
import { clearSession, getSession } from '../utils/auth'

const router = useRouter()
const user = getSession() || {}

const welcomeName = computed(() => user.account || '游客')

const signalCards = [
  { label: '目的地筛选', value: '古村 / 茶谷 / 果园', tone: 'warm' },
  { label: '行程组合', value: '民宿 + 活动 + 路线', tone: 'sky' },
  { label: '快速确认', value: '预算 / 时长 / 偏好', tone: 'gold' },
]

const routeSteps = [
  { step: '01', title: '先看推荐', text: '快速筛掉不合适的地方' },
  { step: '02', title: '再看社区', text: '看看别人怎么走更真实' },
  { step: '03', title: '最后问 AI', text: '把路线收成可执行行程' },
]

const portalCards = [
  {
    title: '核心功能',
    subtitle: '先把路线看明白',
    text: '目的地、民宿、活动都在这里集中筛。',
    action: '进入推荐',
    path: '/knowledge',
    tone: 'primary',
    stats: ['古村目的地', '民宿组合', '短途路线'],
  },
  {
    title: '乡野社区',
    subtitle: '再看真实分享',
    text: '看见闻、找灵感、收有用经验。',
    action: '进入社区',
    path: '/community',
    tone: 'warm',
    stats: ['有图帖子', '路线经验', '互动收藏'],
  },
  {
    title: 'AI 对话',
    subtitle: '最后快速确认',
    text: '把预算、时间和偏好丢给 AI。',
    action: '打开对话',
    path: '/assistant',
    tone: 'sky',
    stats: ['快速问答', '路线整理', '出行建议'],
  },
]

const logout = () => {
  clearSession()
  router.push('/login')
}

const goTo = (path) => router.push(path)
</script>

<template>
  <main class="home-shell">
    <AppHeader @logout="logout" />

    <section class="home-hero">
      <div class="home-hero__intro home-surface">
        <p class="home-hero__badge">欢迎你，{{ welcomeName }}</p>
        <h2>先把想去哪里和怎么去，理顺</h2>
        <p class="home-hero__summary">首页不堆信息，只帮你先定方向，再去看真实分享，最后用 AI 收成一条可走的路线。</p>

        <div class="home-hero__actions">
          <button type="button" class="primary-btn" @click="goTo('/knowledge')">进入核心功能</button>
          <button type="button" class="ghost-btn" @click="goTo('/community')">先逛乡野社区</button>
          <button type="button" class="ghost-btn ghost-btn--soft" @click="goTo('/assistant')">直接问 AI</button>
        </div>

        <div class="home-signal-grid">
          <article v-for="item in signalCards" :key="item.label" class="home-signal-card" :class="`home-signal-card--${item.tone}`">
            <span>{{ item.label }}</span>
            <strong>{{ item.value }}</strong>
          </article>
        </div>
      </div>

      <div class="home-hero__board home-surface" aria-label="首页路线看板">
        <div class="home-board__glow home-board__glow--warm"></div>
        <div class="home-board__glow home-board__glow--sky"></div>

        <div class="home-board__header">
          <span>路线看板</span>
          <strong>首页只做三步</strong>
        </div>

        <div class="home-board__track">
          <article v-for="item in routeSteps" :key="item.step" class="home-board__step">
            <span class="home-board__index">{{ item.step }}</span>
            <div>
              <strong>{{ item.title }}</strong>
              <p>{{ item.text }}</p>
            </div>
          </article>
        </div>

        <div class="home-board__footer">
          <div class="home-board__pill">少废话</div>
          <div class="home-board__pill">先筛选</div>
          <div class="home-board__pill">再确认</div>
        </div>
      </div>
    </section>

    <section class="home-portal-grid">
      <article class="home-portal-card home-portal-card--lead">
        <div>
          <span class="home-portal-card__eyebrow">首选入口</span>
          <h3>先看推荐，不先被信息淹没</h3>
          <p>把目的地、民宿和短途组合先筛一轮，再决定值不值得深入看。</p>
        </div>
        <div class="home-portal-card__stats home-portal-card__stats--lead">
          <span>古村漫游</span>
          <span>山野慢住</span>
          <span>亲子采摘</span>
        </div>
        <button type="button" class="primary-btn" @click="goTo('/knowledge')">去看推荐</button>
      </article>

      <div class="home-portal-stack">
        <article
          v-for="card in portalCards.slice(1)"
          :key="card.title"
          class="home-portal-card"
          :class="`home-portal-card--${card.tone}`"
        >
          <div>
            <span class="home-portal-card__eyebrow">{{ card.subtitle }}</span>
            <h3>{{ card.title }}</h3>
            <p>{{ card.text }}</p>
          </div>
          <div class="home-portal-card__stats">
            <span v-for="item in card.stats" :key="item">{{ item }}</span>
          </div>
          <button type="button" class="ghost-btn" @click="goTo(card.path)">{{ card.action }}</button>
        </article>
      </div>
    </section>
  </main>
</template>

<style scoped>
.home-hero,
.home-portal-grid,
.home-signal-grid,
.home-board__track,
.home-portal-stack,
.home-portal-card__stats {
  display: grid;
}

.home-hero {
  grid-template-columns: minmax(0, 1.02fr) minmax(320px, 0.98fr);
  gap: 18px;
}

.home-surface,
.home-portal-card {
  position: relative;
  overflow: hidden;
  border: 1px solid rgba(220, 210, 191, 0.88);
  border-radius: 30px;
  background: rgba(255, 252, 247, 0.94);
  box-shadow: var(--shadow);
}

.home-surface::before,
.home-portal-card::before {
  content: '';
  position: absolute;
  inset: auto -38px -72px auto;
  width: 180px;
  height: 180px;
  border-radius: 50%;
  pointer-events: none;
}

.home-surface::before {
  background: radial-gradient(circle, rgba(122, 166, 173, 0.14), transparent 70%);
}

.home-hero__intro,
.home-hero__board,
.home-portal-card {
  padding: 1.55rem;
}

.home-hero__intro {
  background:
    radial-gradient(circle at top left, rgba(217, 137, 91, 0.12), transparent 26%),
    linear-gradient(180deg, rgba(255, 252, 247, 0.98) 0%, rgba(241, 245, 231, 0.95) 100%);
}

.home-hero__badge {
  display: inline-flex;
  min-height: 36px;
  padding: 0.45rem 0.85rem;
  border-radius: 999px;
  border: 1px solid var(--line-soft);
  background: rgba(255, 253, 249, 0.86);
  color: var(--primary-deep);
}

.home-hero__intro h2 {
  max-width: 8ch;
  margin-top: 1rem;
  color: var(--title);
  font-size: clamp(2.7rem, 4.8vw, 4.7rem);
  line-height: 0.98;
}

.home-hero__summary {
  max-width: 34rem;
  margin-top: 1rem;
  color: var(--text-soft);
  font-size: 1.04rem;
}

.home-hero__actions {
  display: flex;
  flex-wrap: wrap;
  gap: 0.85rem;
  margin-top: 1.5rem;
}

.ghost-btn--soft {
  border-color: rgba(122, 166, 173, 0.32);
  background: rgba(122, 166, 173, 0.08);
}

.home-signal-grid {
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 14px;
  margin-top: 1.6rem;
}

.home-signal-card {
  display: grid;
  gap: 0.32rem;
  min-height: 92px;
  padding: 1rem;
  border: 1px solid var(--line-soft);
  border-radius: 20px;
  background: rgba(255, 253, 249, 0.82);
}

.home-signal-card span,
.home-board__header span,
.home-board__step p,
.home-portal-card__eyebrow,
.home-portal-card p,
.home-portal-card__stats span {
  color: var(--text-soft);
}

.home-signal-card strong,
.home-board__header strong,
.home-board__step strong,
.home-portal-card h3 {
  color: var(--title);
}

.home-signal-card--warm {
  background: linear-gradient(180deg, rgba(255, 246, 240, 0.95), rgba(255, 253, 249, 0.82));
}

.home-signal-card--sky {
  background: linear-gradient(180deg, rgba(236, 246, 247, 0.95), rgba(255, 253, 249, 0.82));
}

.home-signal-card--gold {
  background: linear-gradient(180deg, rgba(248, 241, 224, 0.95), rgba(255, 253, 249, 0.82));
}

.home-hero__board {
  min-height: 100%;
  background:
    radial-gradient(circle at right top, rgba(122, 166, 173, 0.14), transparent 24%),
    radial-gradient(circle at left bottom, rgba(191, 154, 73, 0.14), transparent 28%),
    linear-gradient(180deg, rgba(255, 252, 247, 0.98) 0%, rgba(245, 239, 228, 0.94) 100%);
}

.home-board__glow {
  position: absolute;
  border-radius: 50%;
  filter: blur(10px);
}

.home-board__glow--warm {
  right: 22px;
  top: 24px;
  width: 130px;
  height: 130px;
  background: rgba(217, 137, 91, 0.14);
}

.home-board__glow--sky {
  left: 18px;
  bottom: 28px;
  width: 150px;
  height: 150px;
  background: rgba(122, 166, 173, 0.14);
}

.home-board__header,
.home-board__step {
  position: relative;
  z-index: 1;
}

.home-board__header {
  display: grid;
  gap: 0.35rem;
}

.home-board__track {
  gap: 12px;
  margin-top: 1.35rem;
}

.home-board__step {
  display: grid;
  grid-template-columns: 58px minmax(0, 1fr);
  gap: 14px;
  align-items: start;
  padding: 1rem;
  border: 1px solid rgba(220, 210, 191, 0.84);
  border-radius: 22px;
  background: rgba(255, 253, 249, 0.82);
}

.home-board__index {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 58px;
  height: 58px;
  border-radius: 18px;
  background: rgba(229, 237, 216, 0.9);
  color: var(--primary-deep);
  font-size: 1.1rem;
  font-weight: 700;
}

.home-board__step strong {
  display: block;
  font-size: 1.08rem;
}

.home-board__step p {
  margin-top: 0.35rem;
}

.home-board__footer {
  position: relative;
  z-index: 1;
  display: flex;
  flex-wrap: wrap;
  gap: 0.7rem;
  margin-top: 1.25rem;
}

.home-board__pill,
.home-portal-card__stats span {
  min-height: 38px;
  padding: 0.48rem 0.8rem;
  border: 1px solid var(--line-soft);
  border-radius: 999px;
  background: rgba(255, 253, 249, 0.82);
}

.home-portal-grid {
  grid-template-columns: minmax(0, 1.08fr) minmax(320px, 0.92fr);
  gap: 18px;
  margin-top: 1.4rem;
}

.home-portal-card {
  display: grid;
  gap: 1rem;
}

.home-portal-card--lead {
  min-height: 248px;
  background:
    radial-gradient(circle at top right, rgba(122, 166, 173, 0.12), transparent 26%),
    linear-gradient(180deg, rgba(255, 252, 247, 0.98) 0%, rgba(241, 245, 231, 0.94) 100%);
}

.home-portal-card--lead::before {
  background: radial-gradient(circle, rgba(122, 166, 173, 0.18), transparent 70%);
}

.home-portal-card--warm::before {
  background: radial-gradient(circle, rgba(217, 137, 91, 0.18), transparent 70%);
}

.home-portal-card--sky::before {
  background: radial-gradient(circle, rgba(122, 166, 173, 0.18), transparent 70%);
}

.home-portal-card h3 {
  margin-top: 0.25rem;
  font-size: 1.6rem;
}

.home-portal-card__stats {
  grid-template-columns: repeat(3, max-content);
  gap: 0.7rem;
}

.home-portal-card__stats--lead {
  margin-top: auto;
}

.home-portal-stack {
  gap: 18px;
}

@media (max-width: 1100px) {
  .home-hero,
  .home-portal-grid {
    grid-template-columns: 1fr;
  }

  .home-hero__intro h2 {
    max-width: none;
  }
}

@media (max-width: 960px) {
  .home-signal-grid,
  .home-portal-card__stats {
    grid-template-columns: 1fr 1fr;
  }
}

@media (max-width: 640px) {
  .home-surface,
  .home-portal-card,
  .home-board__step,
  .home-signal-card {
    border-radius: 20px;
  }

  .home-hero__intro,
  .home-hero__board,
  .home-portal-card {
    padding: 1.1rem;
  }

  .home-hero__actions,
  .home-signal-grid,
  .home-portal-card__stats {
    width: 100%;
  }

  .home-hero__actions button,
  .home-portal-card button {
    width: 100%;
  }

  .home-signal-grid,
  .home-portal-card__stats {
    grid-template-columns: 1fr;
  }

  .home-board__step {
    grid-template-columns: 1fr;
  }
}
</style>
