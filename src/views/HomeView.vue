﻿﻿﻿﻿﻿﻿﻿﻿﻿﻿<script setup>
import { computed } from 'vue'
import { useRouter } from 'vue-router'
import AppHeader from '../components/AppHeader.vue'
import { clearSession, getSession } from '../utils/auth'

const router = useRouter()
const user = getSession() || {}

const welcomeName = computed(() => user.displayName || user.account || '游客')

const quickLinks = [
  { label: '精选村落', desc: '发现优质目的地', path: '/knowledge' },
  { label: '旅记分享', desc: '看真实游记攻略', path: '/community' },
  { label: '定制路线', desc: 'AI 智能规划行程', path: '/assistant' },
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
  <main class="home">
    <AppHeader @logout="logout" />

    <section class="hero">
      <div class="hero__ornament hero__ornament--circle"></div>
      <div class="hero__ornament hero__ornament--ring"></div>
      <div class="hero__ornament hero__ornament--dot hero__ornament--dot-1"></div>
      <div class="hero__ornament hero__ornament--dot hero__ornament--dot-2"></div>
      <div class="hero__ornament hero__ornament--dot hero__ornament--dot-3"></div>

      <div class="hero__inner">
        <p class="hero__kicker">乡村旅行指南</p>
        <h1 class="hero__title">
          寻<span class="hero__title--accent">山野</span>乡居<br />
          遇<span class="hero__title--accent2">美好</span>村落
        </h1>
        <p class="hero__sub">
          甄选全国优质乡村目的地，为你定制专属旅行方案
        </p>
        <div class="hero__actions">
          <button class="hero__btn" @click="goTo('/knowledge')">
            开始探索
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><line x1="5" y1="12" x2="19" y2="12"/><polyline points="12 5 19 12 12 19"/></svg>
          </button>
          <button class="hero__btn hero__btn--ghost" @click="goTo('/community')">
            看看游记
          </button>
        </div>

        <div class="hero__links">
          <button
            v-for="link in quickLinks"
            :key="link.label"
            class="hero__link"
            @click="goTo(link.path)"
          >
            <span class="hero__link-icon">
              <svg v-if="link.label === '精选村落'" width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
                <path d="M3 9.5L12 3l9 6.5V20a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1V9.5z"/>
                <polyline points="9 21 9 12 15 12 15 21"/>
              </svg>
              <svg v-else-if="link.label === '旅记分享'" width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
                <path d="M4 19.5V4.5A2.5 2.5 0 0 1 6.5 2H18a2.5 2.5 0 0 1 2.5 2.5v14.5"/>
                <path d="M4 19.5A2.5 2.5 0 0 0 6.5 22H18a2.5 2.5 0 0 0 2.5-2.5"/>
                <line x1="8" y1="7" x2="16" y2="7"/>
                <line x1="8" y1="11" x2="16" y2="11"/>
                <line x1="8" y1="15" x2="12" y2="15"/>
              </svg>
              <svg v-else-if="link.label === '定制路线'" width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
                <circle cx="12" cy="10" r="3"/>
                <path d="M12 2a8 8 0 0 0-8 8c0 5.4 8 12 8 12s8-6.6 8-12a8 8 0 0 0-8-8z"/>
                <polyline points="9 14 6 18 10 18"/>
              </svg>
            </span>
            <span class="hero__link-text">
              <strong>{{ link.label }}</strong>
              <small>{{ link.desc }}</small>
            </span>
          </button>
        </div>
      </div>
    </section>
  </main>
</template>

<style scoped>
.home {
  width: min(1200px, 100%);
  margin: 0 auto;
  padding: 20px 16px 80px;
  display: grid;
  gap: 0;
}

/* ========== Hero ========== */
.hero {
  position: relative;
  overflow: hidden;
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: 520px;
  margin-top: 40px;
  padding: 64px 48px 72px;
  border-radius: 28px;
  background: radial-gradient(ellipse 80% 60% at 50% 0%, #f5f0e8 0%, #edead5 40%, #e6e8d8 100%);
}

.hero__ornament {
  position: absolute;
  pointer-events: none;
}

.hero__ornament--circle {
  left: -80px;
  top: -60px;
  width: 260px;
  height: 260px;
  border-radius: 50%;
  background: rgba(154, 81, 57, 0.06);
}

.hero__ornament--ring {
  right: -60px;
  bottom: -40px;
  width: 200px;
  height: 200px;
  border-radius: 50%;
  border: 2px solid rgba(200, 133, 48, 0.12);
}

.hero__ornament--dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: rgba(95, 127, 75, 0.2);
}

.hero__ornament--dot-1 { right: 100px; top: 80px; width: 6px; height: 6px; }
.hero__ornament--dot-2 { right: 160px; top: 120px; }
.hero__ornament--dot-3 { right: 80px; top: 160px; width: 5px; height: 5px; }

.hero__inner {
  position: relative;
  z-index: 1;
  display: grid;
  justify-items: center;
  gap: 1rem;
  text-align: center;
}

.hero__kicker {
  font-size: 0.82rem;
  font-weight: 700;
  letter-spacing: 0.22em;
  color: #9a5139;
  padding: 0.35rem 1rem;
  background: rgba(154, 81, 57, 0.08);
  border-radius: 999px;
}

.hero__title {
  font-family: 'STKaiti', 'KaiTi', 'Noto Serif SC', 'Source Han Serif SC', serif;
  font-size: clamp(2.8rem, 5vw, 4.2rem);
  font-weight: 800;
  line-height: 1.25;
  color: #2c3a24;
  letter-spacing: 0.06em;
}

.hero__title--accent {
  color: #9a5139;
}

.hero__title--accent2 {
  color: #c88530;
}

.hero__sub {
  font-size: 1.05rem;
  color: #5c6b4e;
  max-width: 480px;
  line-height: 1.8;
}

.hero__actions {
  display: flex;
  gap: 0.8rem;
  flex-wrap: wrap;
  justify-content: center;
  margin-top: 0.5rem;
}

.hero__btn {
  display: inline-flex;
  align-items: center;
  gap: 0.5rem;
  min-height: 48px;
  padding: 0 1.8rem;
  border-radius: 999px;
  font-size: 0.95rem;
  font-weight: 700;
  background: #5f7f4b;
  color: #fffdf9;
  border: none;
  cursor: pointer;
  transition: background 0.2s, transform 0.2s, box-shadow 0.2s;
  box-shadow: 0 4px 16px rgba(95, 127, 75, 0.25);
}

.hero__btn:hover {
  background: #4a6339;
  transform: translateY(-1px);
  box-shadow: 0 6px 20px rgba(95, 127, 75, 0.35);
}

.hero__btn--ghost {
  background: rgba(255, 253, 249, 0.7);
  color: #4a6339;
  border: 1.5px solid rgba(95, 127, 75, 0.25);
  box-shadow: none;
}

.hero__btn--ghost:hover {
  background: rgba(255, 253, 249, 0.95);
  border-color: rgba(95, 127, 75, 0.4);
  box-shadow: 0 4px 16px rgba(95, 127, 75, 0.1);
}

.hero__links {
  display: flex;
  flex-wrap: wrap;
  gap: 0.75rem;
  justify-content: center;
  margin-top: 1.5rem;
}

.hero__link {
  display: flex;
  align-items: center;
  gap: 0.6rem;
  min-height: 52px;
  padding: 0.5rem 1rem;
  border: 1px solid rgba(92, 107, 78, 0.15);
  border-radius: 14px;
  background: rgba(255, 253, 249, 0.65);
  color: #2c3a24;
  cursor: pointer;
  transition: background 0.2s, transform 0.2s, box-shadow 0.2s;
}

.hero__link:hover {
  background: rgba(255, 253, 249, 0.95);
  transform: translateY(-2px);
  box-shadow: 0 8px 20px rgba(95, 127, 75, 0.08);
}

.hero__link-icon {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 36px;
  height: 36px;
  border-radius: 10px;
  background: rgba(95, 127, 75, 0.08);
  color: #5f7f4b;
  flex-shrink: 0;
}

.hero__link-text {
  display: grid;
  gap: 0.1rem;
  text-align: left;
}

.hero__link-text strong {
  font-size: 0.9rem;
  font-weight: 700;
}

.hero__link-text small {
  font-size: 0.75rem;
  color: #7a8a6a;
}

/* ========== Responsive ========== */
@media (max-width: 900px) {
  .hero {
    padding: 40px 24px 48px;
    border-radius: 20px;
  }

  .hero__title {
    font-size: clamp(2.2rem, 8vw, 3.2rem);
  }
}

@media (max-width: 540px) {
  .home {
    padding: 12px 12px 60px;
  }

  .hero {
    padding: 32px 16px 36px;
  }

  .hero__links {
    flex-direction: column;
    width: 100%;
  }

  .hero__link {
    width: 100%;
    justify-content: center;
  }

  .hero__actions {
    flex-direction: column;
    width: 100%;
  }

  .hero__btn {
    width: 100%;
    justify-content: center;
  }
}
</style>