<script setup>
import { computed } from 'vue'
import { useRouter } from 'vue-router'
import { clearSession, getSession } from '../utils/auth'

const router = useRouter()
const user = getSession() || {}

const welcomeName = computed(() => user.displayName || user.account || '游客')

const quickTags = ['图像', '音频', '视频', '多维校验']
const capabilityChips = [
  { label: 'AI 合成内容鉴别', path: '/knowledge' },
  { label: '乡野社区内容分析', path: '/community' },
  { label: '个性路线智能规划', path: '/assistant' },
]
const navLinks = [
  { label: '乡村推荐', path: '/knowledge' },
  { label: '乡野社区', path: '/community' },
  { label: 'AI 问答', path: '/assistant' },
]

const logout = () => {
  clearSession()
  router.push('/login')
}

const goTo = (path) => {
  router.push(path)
}
</script>

<template>
  <main class="home-shell home-shell--conceptual">
    <section class="home-concept-hero" aria-label="首页主视觉">
      <div class="home-concept-hero__bg home-concept-hero__bg--circle-left"></div>
      <div class="home-concept-hero__bg home-concept-hero__bg--circle-right"></div>
      <div class="home-concept-hero__bg home-concept-hero__bg--rect-top"></div>
      <div class="home-concept-hero__bg home-concept-hero__bg--rect-bottom"></div>
      <div class="home-concept-hero__bg home-concept-hero__bg--triangle"></div>
      <div class="home-concept-hero__line"></div>

      <header class="home-concept-topbar">
        <div class="home-concept-topbar__brand">
          <span>Rural Smart Travel</span>
          <strong>乡村旅游智慧推荐平台</strong>
        </div>
        <div class="home-concept-topbar__actions">
          <button v-for="item in navLinks" :key="item.label" type="button" class="home-concept-nav" @click="goTo(item.path)">{{ item.label }}</button>
          <button type="button" class="ghost-btn ghost-btn--small" @click="logout">退出登录</button>
        </div>
      </header>

      <div class="home-concept-grid">
        <section class="home-concept-stage" aria-hidden="true">
          <div class="home-stage-orb home-stage-orb--top"></div>
          <div class="home-stage-orb home-stage-orb--bottom"></div>
          <div class="home-stage-backdrop"></div>
          <div class="home-stage-screen">
            <div class="home-stage-screen__frame"></div>
            <div class="home-stage-screen__base"></div>
            <article class="home-stage-card home-stage-card--left">
              <span class="home-stage-card__avatar"></span>
              <strong></strong>
              <i></i>
              <i></i>
              <i></i>
            </article>
            <article class="home-stage-card home-stage-card--mid">
              <span class="home-stage-card__avatar"></span>
              <strong></strong>
              <i></i>
              <i></i>
              <i></i>
            </article>
            <article class="home-stage-card home-stage-card--right">
              <span class="home-stage-card__avatar home-stage-card__avatar--accent"></span>
              <strong></strong>
              <i></i>
              <i></i>
              <i></i>
            </article>
            <div class="home-stage-lens">
              <span></span>
            </div>
          </div>
          <div class="home-stage-person home-stage-person--left"></div>
          <div class="home-stage-person home-stage-person--right"></div>

          <div class="home-stage-note">
            <strong>多模态乡旅识别</strong>
            <p>
              <span v-for="item in quickTags" :key="item">{{ item }}</span>
            </p>
            <div class="home-stage-dots"><i></i><i></i><i></i><i></i></div>
          </div>
        </section>

        <section class="home-concept-copy">
          <p class="home-concept-copy__eyebrow">发现乡村之美，体验智慧旅行</p>
          <h1>把乡村风景、民宿体验和本地活动整合进一个更好用的平台</h1>
          <p class="home-concept-copy__summary">
            智能整合文旅目的地、图文资讯、社区经验与 AI 问答，把一次出发前的筛选、比较和判断压缩成更清晰的路径，让每一次乡村旅行都更稳妥、更省心。
          </p>

          <div class="home-concept-copy__actions">
            <button type="button" class="primary-btn home-concept-copy__primary" @click="goTo('/knowledge')">开始使用</button>
          </div>

          <div class="home-capability-row">
            <button
              v-for="item in capabilityChips"
              :key="item.label"
              type="button"
              class="home-capability-chip"
              @click="goTo(item.path)"
            >
              {{ item.label }}
            </button>
          </div>

          <div class="home-user-badge">当前欢迎：{{ welcomeName }}</div>
        </section>
      </div>
    </section>
  </main>
</template>

<style scoped>
.home-shell--conceptual {
  width: min(1480px, calc(100% - 32px));
  padding: 24px 0 72px;
}

.home-concept-hero {
  position: relative;
  overflow: hidden;
  min-height: calc(100vh - 48px);
  padding: 28px 34px 40px;
  border: 1px solid rgba(220, 210, 191, 0.72);
  border-radius: 34px;
  background:
    radial-gradient(circle at 50% 12%, rgba(255, 253, 249, 0.9), rgba(241, 245, 231, 0.92) 55%, rgba(235, 242, 226, 0.95) 100%);
  box-shadow: 0 28px 62px rgba(77, 92, 58, 0.12);
}

.home-concept-hero__bg,
.home-concept-hero__line {
  position: absolute;
  pointer-events: none;
}

.home-concept-hero__bg--circle-left {
  left: -160px;
  top: 160px;
  width: 380px;
  height: 380px;
  border-radius: 50%;
  background: rgba(122, 166, 173, 0.12);
}

.home-concept-hero__bg--circle-right {
  right: -90px;
  top: -80px;
  width: 430px;
  height: 430px;
  border-radius: 50%;
  background: rgba(122, 166, 173, 0.16);
}

.home-concept-hero__bg--rect-top {
  left: 302px;
  top: 108px;
  width: 420px;
  height: 210px;
  background: rgba(122, 166, 173, 0.1);
}

.home-concept-hero__bg--rect-bottom {
  left: 248px;
  bottom: 102px;
  width: 234px;
  height: 240px;
  background: rgba(122, 166, 173, 0.08);
}

.home-concept-hero__bg--triangle {
  right: 170px;
  bottom: 70px;
  width: 280px;
  height: 320px;
  background: rgba(122, 166, 173, 0.12);
  clip-path: polygon(50% 0, 100% 100%, 0 100%);
}

.home-concept-hero__line {
  left: -2%;
  right: -2%;
  bottom: 250px;
  height: 2px;
  background: rgba(122, 166, 173, 0.18);
  transform: rotate(-6deg);
}

.home-concept-topbar,
.home-concept-grid {
  position: relative;
  z-index: 1;
}

.home-concept-topbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 1rem;
}

.home-concept-topbar__brand {
  display: grid;
  gap: 0.24rem;
}

.home-concept-topbar__brand span {
  color: var(--primary);
  font-size: 0.82rem;
  font-weight: 800;
  letter-spacing: 0.12em;
  text-transform: uppercase;
}

.home-concept-topbar__brand strong {
  color: var(--title);
  font-size: 1.08rem;
  font-weight: 900;
}

.home-concept-topbar__actions {
  display: flex;
  flex-wrap: wrap;
  justify-content: flex-end;
  gap: 0.7rem;
}

.home-concept-nav {
  min-height: 40px;
  padding: 0.45rem 0.88rem;
  border-radius: 999px;
  background: rgba(255, 253, 249, 0.62);
  color: var(--primary-deep);
  font-weight: 700;
}

.home-concept-grid {
  display: grid;
  grid-template-columns: minmax(520px, 0.95fr) minmax(0, 1.05fr);
  gap: 40px;
  align-items: center;
  min-height: calc(100vh - 180px);
}

.home-concept-stage,
.home-concept-copy {
  position: relative;
}

.home-concept-stage {
  min-height: 680px;
}

.home-stage-orb {
  position: absolute;
  border-radius: 50%;
}

.home-stage-orb--top {
  left: 172px;
  top: 48px;
  width: 54px;
  height: 54px;
  background: rgba(122, 166, 173, 0.38);
}

.home-stage-orb--bottom {
  left: 54px;
  top: 526px;
  width: 28px;
  height: 28px;
  background: rgba(122, 166, 173, 0.34);
}

.home-stage-backdrop {
  position: absolute;
  left: 86px;
  top: 186px;
  width: 700px;
  height: 2px;
  background: rgba(122, 166, 173, 0.18);
}

.home-stage-screen {
  position: absolute;
  left: 228px;
  top: 130px;
  width: 520px;
  height: 420px;
}

.home-stage-screen__frame {
  position: absolute;
  left: 110px;
  top: 168px;
  width: 250px;
  height: 176px;
  background: rgba(163, 196, 223, 0.42);
  border: 1px solid rgba(122, 166, 173, 0.2);
  border-bottom: 14px solid var(--title);
}

.home-stage-screen__base {
  position: absolute;
  left: 164px;
  top: 344px;
  width: 140px;
  height: 38px;
  background: rgba(163, 196, 223, 0.48);
  clip-path: polygon(18% 0, 82% 0, 100% 100%, 0 100%);
}

.home-stage-card {
  position: absolute;
  top: 134px;
  width: 138px;
  height: 176px;
  padding: 14px 14px 12px;
  border: 1px solid rgba(220, 210, 191, 0.6);
  border-radius: 6px;
  background: rgba(255, 253, 249, 0.76);
  box-shadow: 0 16px 32px rgba(77, 92, 58, 0.08);
}

.home-stage-card--left {
  left: 32px;
}

.home-stage-card--mid {
  left: 166px;
}

.home-stage-card--right {
  left: 300px;
}

.home-stage-card__avatar {
  display: block;
  width: 34px;
  height: 34px;
  border-radius: 50%;
  background: rgba(122, 166, 173, 0.34);
}

.home-stage-card__avatar--accent {
  background: rgba(217, 137, 91, 0.46);
}

.home-stage-card strong,
.home-stage-card i {
  display: block;
  border-radius: 999px;
  background: rgba(122, 166, 173, 0.22);
}

.home-stage-card strong {
  width: 62px;
  height: 6px;
  margin: -22px 0 18px 46px;
}

.home-stage-card i {
  width: 90px;
  height: 5px;
  margin-top: 12px;
}

.home-stage-card i:nth-child(4) {
  width: 78px;
}

.home-stage-card i:nth-child(5) {
  width: 56px;
}

.home-stage-lens {
  position: absolute;
  left: 308px;
  top: 138px;
  width: 122px;
  height: 122px;
  border: 10px solid #102216;
  border-radius: 50%;
  transform: rotate(6deg);
}

.home-stage-lens span {
  position: absolute;
  right: -48px;
  bottom: 10px;
  width: 70px;
  height: 12px;
  border-radius: 999px;
  background: #102216;
  transform: rotate(38deg);
}

.home-stage-person {
  position: absolute;
  bottom: 118px;
  width: 44px;
  border-radius: 18px 18px 8px 8px;
}

.home-stage-person::before {
  content: '';
  position: absolute;
  left: 10px;
  top: -22px;
  width: 22px;
  height: 22px;
  border-radius: 50%;
  background: #f0d1b8;
}

.home-stage-person::after {
  content: '';
  position: absolute;
  left: 6px;
  bottom: -12px;
  width: 32px;
  height: 6px;
  border-radius: 999px;
  background: #1e2d24;
}

.home-stage-person--left {
  left: 188px;
  height: 136px;
  background: linear-gradient(180deg, #d9895b 0 36%, rgba(255, 82, 82, 0.92) 36% 100%);
}

.home-stage-person--right {
  left: 580px;
  height: 156px;
  background: linear-gradient(180deg, #203328 0 34%, rgba(255, 110, 96, 0.9) 34% 100%);
}

.home-stage-note {
  position: absolute;
  left: 324px;
  bottom: 36px;
  display: grid;
  justify-items: center;
  gap: 0.3rem;
  color: var(--primary);
  text-align: center;
}

.home-stage-note strong {
  font-size: 1.95rem;
  font-weight: 900;
}

.home-stage-note p {
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: 0.65rem;
  color: var(--primary-deep);
  font-size: 1rem;
  font-weight: 700;
}

.home-stage-dots {
  display: flex;
  gap: 0.5rem;
  margin-top: 0.35rem;
}

.home-stage-dots i {
  width: 10px;
  height: 10px;
  border-radius: 50%;
  background: rgba(122, 166, 173, 0.3);
}

.home-stage-dots i:first-child {
  width: 34px;
  border-radius: 999px;
  background: var(--primary);
}

.home-concept-copy {
  padding: 28px 0 0;
}

.home-concept-copy__eyebrow {
  color: var(--primary-deep);
  font-size: 0.98rem;
  font-weight: 700;
  letter-spacing: 0.08em;
}

.home-concept-copy h1 {
  max-width: 7ch;
  margin-top: 1rem;
  color: var(--primary);
  font-size: clamp(3.6rem, 5.8vw, 6rem);
  font-weight: 900;
  line-height: 1.06;
}

.home-concept-copy__summary {
  max-width: 36rem;
  margin-top: 1.4rem;
  color: var(--primary-deep);
  font-size: 1.18rem;
  font-weight: 700;
  line-height: 1.85;
}

.home-concept-copy__actions {
  margin-top: 2rem;
}

.home-concept-copy__primary {
  min-width: 224px;
  min-height: 68px;
  border-radius: 999px;
  font-size: 1.22rem;
}

.home-capability-row {
  display: flex;
  flex-wrap: wrap;
  gap: 0.95rem;
  margin-top: 2.3rem;
  padding-top: 1.5rem;
  border-top: 1px solid rgba(220, 210, 191, 0.78);
}

.home-capability-chip {
  min-height: 56px;
  padding: 0.75rem 1.3rem;
  border: 1px solid rgba(122, 166, 173, 0.28);
  border-radius: 999px;
  background: rgba(229, 237, 216, 0.26);
  color: var(--primary-deep);
  font-size: 1rem;
  font-weight: 800;
  box-shadow: 0 14px 28px rgba(77, 92, 58, 0.06);
}

.home-user-badge {
  margin-top: 1.3rem;
  color: var(--text-soft);
  font-size: 0.96rem;
  font-weight: 700;
}

@media (max-width: 1260px) {
  .home-concept-grid {
    grid-template-columns: 1fr;
    gap: 16px;
  }

  .home-concept-copy h1 {
    max-width: none;
  }
}

@media (max-width: 980px) {
  .home-shell--conceptual {
    width: min(100% - 24px, 1480px);
  }

  .home-concept-hero {
    min-height: auto;
    padding: 18px 18px 28px;
    border-radius: 24px;
  }

  .home-concept-topbar {
    flex-direction: column;
    align-items: flex-start;
  }

  .home-concept-topbar__actions {
    width: 100%;
    justify-content: flex-start;
  }

  .home-concept-stage {
    min-height: 520px;
    transform: scale(0.82);
    transform-origin: top left;
  }

  .home-concept-copy {
    padding-top: 0;
  }

  .home-concept-copy h1 {
    font-size: clamp(2.6rem, 9vw, 4rem);
  }
}

@media (max-width: 640px) {
  .home-concept-stage {
    min-height: 390px;
    transform: scale(0.56);
  }

  .home-concept-topbar__actions,
  .home-capability-row {
    width: 100%;
    align-items: stretch;
  }

  .home-concept-nav,
  .home-concept-topbar__actions .ghost-btn,
  .home-capability-chip,
  .home-concept-copy__primary {
    width: 100%;
  }

  .home-concept-copy__summary {
    font-size: 1rem;
  }
}
</style>
