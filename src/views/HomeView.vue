﻿<script setup>
import { computed } from 'vue'
import { useRouter } from 'vue-router'
import AppHeader from '../components/AppHeader.vue'
import { clearSession, getSession } from '../utils/auth'

const router = useRouter()
const user = getSession() || {}

const welcomeName = computed(() => user.displayName || user.account || '游客')

const capabilityChips = [
  { label: '精选村落', path: '/knowledge' },
  { label: '旅记分享', path: '/community' },
  { label: '定制路线', path: '/assistant' },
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
      <!-- 背景装饰 -->
      <div class="home-concept-hero__bg home-concept-hero__bg--circle-left"></div>
      <div class="home-concept-hero__bg home-concept-hero__bg--circle-right"></div>
      <div class="home-concept-hero__bg home-concept-hero__bg--rect-top"></div>
      <div class="home-concept-hero__bg home-concept-hero__bg--rect-bottom"></div>
      <div class="home-concept-hero__bg home-concept-hero__bg--triangle"></div>
      <div class="home-concept-hero__line"></div>

      <!-- 顶部导航 -->
      <AppHeader @logout="logout" />

      <!-- 主体内容：左右分栏 -->
      <div class="home-concept-grid">
        <!-- 左侧：乡村田园插画区 -->
        <section class="home-concept-stage" aria-hidden="true">
          <!-- 太阳 -->
          <div class="scene-sun"></div>

          <!-- 远处青山 -->
          <div class="scene-mountain scene-mountain--far"></div>
          <div class="scene-mountain scene-mountain--mid"></div>
          <div class="scene-mountain scene-mountain--near"></div>

          <!-- 稻田/田野 -->
          <div class="scene-field scene-field--back"></div>
          <div class="scene-field scene-field--front"></div>

          <!-- 村落房屋 -->
          <div class="scene-house scene-house--left">
            <div class="scene-house__roof"></div>
            <div class="scene-house__body"></div>
            <div class="scene-house__door"></div>
            <div class="scene-house__window"></div>
          </div>
          <div class="scene-house scene-house--right">
            <div class="scene-house__roof"></div>
            <div class="scene-house__body"></div>
            <div class="scene-house__door"></div>
            <div class="scene-house__window"></div>
          </div>

          <!-- 树木 -->
          <div class="scene-tree scene-tree--one">
            <div class="scene-tree__crown"></div>
            <div class="scene-tree__trunk"></div>
          </div>
          <div class="scene-tree scene-tree--two">
            <div class="scene-tree__crown"></div>
            <div class="scene-tree__trunk"></div>
          </div>
          <div class="scene-tree scene-tree--three">
            <div class="scene-tree__crown"></div>
            <div class="scene-tree__trunk"></div>
          </div>

          <!-- 小路 -->
          <div class="scene-path"></div>

          <!-- 漫步旅人 -->
          <div class="scene-walker">
            <div class="scene-walker__head"></div>
            <div class="scene-walker__body"></div>
          </div>

          <!-- 小鸟 -->
          <div class="scene-bird scene-bird--one"></div>
          <div class="scene-bird scene-bird--two"></div>
        </section>

        <!-- 右侧：文案与转化区 -->
        <section class="home-concept-copy">
          <h1>
            <span class="line1">寻山野乡居</span>
            <span class="line2">遇美好村落</span>
          </h1>
          <p class="home-concept-copy__summary">
            甄选全国优质乡村目的地，为你定制专属旅行方案。
          </p>

          <div class="home-concept-copy__actions">
            <button type="button" class="primary-btn home-concept-copy__primary" @click="goTo('/knowledge')">
              开始使用 →
            </button>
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
        </section>
      </div>
    </section>
  </main>
</template>

<style scoped>
/* ========== 整体容器 ========== */
.home-shell--conceptual {
  width: min(1480px, calc(100% - 32px));
  padding: 24px 0 72px;
}

/* ========== Hero 主区域 ========== */
.home-concept-hero {
  position: relative;
  overflow: hidden;
  min-height: calc(100vh - 64px);
  padding: 32px 48px 48px;
  border: 1px solid rgba(220, 210, 191, 0.72);
  border-radius: 34px;
  background:
    radial-gradient(circle at 50% 12%, rgba(255, 253, 249, 0.9), rgba(241, 245, 231, 0.92) 55%, rgba(235, 242, 226, 0.95) 100%);
  box-shadow: 0 28px 62px rgba(77, 92, 58, 0.12);
}

/* ========== 背景装饰元素 ========== */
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
  background: rgba(145, 170, 128, 0.16);
}

.home-concept-hero__bg--circle-right {
  right: -90px;
  top: -80px;
  width: 430px;
  height: 430px;
  border-radius: 50%;
  background: rgba(145, 170, 128, 0.2);
}

.home-concept-hero__bg--rect-top {
  left: 302px;
  top: 108px;
  width: 420px;
  height: 210px;
  background: rgba(145, 170, 128, 0.1);
}

.home-concept-hero__bg--rect-bottom {
  left: 248px;
  bottom: 102px;
  width: 234px;
  height: 240px;
  background: rgba(145, 170, 128, 0.08);
}

.home-concept-hero__bg--triangle {
  right: 170px;
  bottom: 70px;
  width: 280px;
  height: 320px;
  background: rgba(145, 170, 128, 0.14);
  clip-path: polygon(50% 0, 100% 100%, 0 100%);
}

.home-concept-hero__line {
  left: -2%;
  right: -2%;
  bottom: 250px;
  height: 2px;
  background: rgba(145, 170, 128, 0.2);
  transform: rotate(-6deg);
}

/* ========== 顶部导航栏 ========== */
.home-concept-grid {
  position: relative;
  z-index: 1;
}

/* ========== 主体网格布局（左55% / 右45%） ========== */
.home-concept-grid {
  display: grid;
  grid-template-columns: 11fr 9fr;
  gap: 48px;
  align-items: center;
  min-height: calc(100vh - 200px);
  padding: 20px 40px 40px 80px;
}

/* ========== 左侧乡村田园插画区 ========== */
.home-concept-stage {
  position: relative;
  min-height: 620px;
}

/* 太阳 */
.scene-sun {
  position: absolute;
  left: 80px;
  top: 60px;
  width: 80px;
  height: 80px;
  border-radius: 50%;
  background: radial-gradient(circle, #f5d68a 0%, #e8c068 60%, rgba(232, 192, 104, 0.3) 100%);
  box-shadow: 0 0 40px rgba(245, 214, 138, 0.5);
}

/* 远山（三层远近感） */
.scene-mountain {
  position: absolute;
  bottom: 280px;
  left: -20px;
  right: -20px;
  height: 180px;
  clip-path: polygon(0% 100%, 10% 50%, 20% 70%, 32% 35%, 45% 60%, 58% 25%, 72% 55%, 85% 40%, 100% 65%, 100% 100%);
}

.scene-mountain--far {
  background: rgba(145, 170, 128, 0.18);
  bottom: 320px;
  height: 140px;
}

.scene-mountain--mid {
  background: rgba(145, 170, 128, 0.28);
  bottom: 300px;
  height: 160px;
  clip-path: polygon(0% 100%, 15% 45%, 28% 65%, 42% 30%, 55% 55%, 70% 35%, 82% 58%, 100% 40%, 100% 100%);
}

.scene-mountain--near {
  background: rgba(145, 170, 128, 0.38);
  bottom: 260px;
  height: 170px;
  clip-path: polygon(0% 100%, 8% 60%, 22% 40%, 38% 70%, 52% 45%, 68% 62%, 82% 48%, 100% 58%, 100% 100%);
}

/* 田野 */
.scene-field {
  position: absolute;
  left: -40px;
  right: -40px;
  height: 100px;
  border-radius: 50% 50% 0 0 / 30% 30% 0 0;
}

.scene-field--back {
  bottom: 180px;
  background: linear-gradient(180deg, rgba(181, 197, 158, 0.5) 0%, rgba(165, 185, 140, 0.55) 100%);
  height: 120px;
}

.scene-field--front {
  bottom: 80px;
  background: linear-gradient(180deg, rgba(157, 180, 130, 0.45) 0%, rgba(145, 170, 128, 0.5) 100%);
  height: 150px;
}

/* 村落房屋 */
.scene-house {
  position: absolute;
  bottom: 200px;
  width: 110px;
  height: 110px;
}

.scene-house--left {
  left: 120px;
}

.scene-house--right {
  left: 280px;
  bottom: 180px;
  width: 95px;
  height: 95px;
}

.scene-house__roof {
  position: absolute;
  top: 0;
  left: -10px;
  right: -10px;
  height: 45px;
  background: var(--primary-deep);
  clip-path: polygon(50% 0%, 100% 100%, 0% 100%);
  opacity: 0.85;
}

.scene-house__body {
  position: absolute;
  top: 38px;
  left: 5px;
  right: 5px;
  bottom: 0;
  background: #fff8e8;
  border: 1px solid rgba(145, 170, 128, 0.4);
  border-radius: 2px;
}

.scene-house__door {
  position: absolute;
  bottom: 0;
  left: 50%;
  transform: translateX(-50%);
  width: 22px;
  height: 36px;
  background: var(--primary-deep);
  border-radius: 11px 11px 0 0;
  opacity: 0.7;
}

.scene-house__window {
  position: absolute;
  top: 52px;
  right: 12px;
  width: 18px;
  height: 18px;
  background: rgba(145, 170, 128, 0.5);
  border: 2px solid #fff8e8;
  border-radius: 2px;
}

/* 树木 */
.scene-tree {
  position: absolute;
  width: 60px;
  height: 90px;
}

.scene-tree--one {
  left: 50px;
  bottom: 130px;
}

.scene-tree--two {
  left: 400px;
  bottom: 150px;
  width: 50px;
  height: 75px;
}

.scene-tree--three {
  left: 480px;
  bottom: 120px;
  width: 55px;
  height: 80px;
}

.scene-tree__crown {
  position: absolute;
  top: 0;
  left: 50%;
  transform: translateX(-50%);
  width: 55px;
  height: 55px;
  background: var(--primary);
  border-radius: 50% 50% 45% 45%;
  opacity: 0.78;
}

.scene-tree__trunk {
  position: absolute;
  bottom: 0;
  left: 50%;
  transform: translateX(-50%);
  width: 10px;
  height: 40px;
  background: rgba(120, 85, 55, 0.5);
  border-radius: 2px;
}

/* 小路 */
.scene-path {
  position: absolute;
  bottom: 40px;
  left: 50%;
  transform: translateX(-50%);
  width: 120px;
  height: 80px;
  background: rgba(210, 190, 160, 0.35);
  clip-path: polygon(35% 0%, 65% 0%, 95% 100%, 5% 100%);
  border-radius: 4px;
}

/* 漫步旅人 */
.scene-walker {
  position: absolute;
  bottom: 100px;
  left: 50%;
  transform: translateX(-50%);
  width: 30px;
  height: 60px;
}

.scene-walker__head {
  position: absolute;
  top: 0;
  left: 50%;
  transform: translateX(-50%);
  width: 16px;
  height: 16px;
  border-radius: 50%;
  background: #f0d1b8;
}

.scene-walker__body {
  position: absolute;
  top: 16px;
  left: 50%;
  transform: translateX(-50%);
  width: 22px;
  height: 40px;
  background: linear-gradient(180deg, var(--primary) 0 55%, var(--primary-deep) 55% 100%);
  border-radius: 8px 8px 4px 4px;
  opacity: 0.85;
}

/* 小鸟 */
.scene-bird {
  position: absolute;
  width: 16px;
  height: 6px;
  background: transparent;
  border-top: 2px solid var(--primary-deep);
  border-radius: 50% 50% 0 0;
  opacity: 0.5;
}

.scene-bird::after {
  content: '';
  position: absolute;
  right: -12px;
  top: 0;
  width: 12px;
  height: 5px;
  border-top: 2px solid var(--primary-deep);
  border-radius: 50% 50% 0 0;
  opacity: 0.6;
}

.scene-bird--one {
  left: 220px;
  top: 90px;
}

.scene-bird--two {
  left: 320px;
  top: 130px;
  transform: scale(0.8);
}

/* ========== 右侧文案与转化区 ========== */
.home-concept-copy {
  display: flex;
  flex-direction: column;
  justify-content: center;
  padding: 32px 12px;
}

.home-concept-copy h1 {
  max-width: 10ch;
  color: var(--primary);
  font-size: clamp(2.4rem, 3.8vw, 3.8rem);
  font-weight: 900;
  line-height: 1.15;
}

.home-concept-copy h1 span {
  display: block;
}

.home-concept-copy h1 .line1,
.home-concept-copy h1 .line2 {
  color: var(--primary);
}

.home-concept-copy__summary {
  max-width: 32rem;
  margin-top: 2.5rem;
  color: var(--primary-deep);
  font-size: 1.05rem;
  font-weight: 500;
  line-height: 1.85;
}

/* CTA 按钮 */
.home-concept-copy__actions {
  margin-top: 2.8rem;
}

.home-concept-copy__primary {
  min-width: 180px;
  min-height: 54px;
  padding: 0 2rem;
  border-radius: 999px;
  font-size: 1rem;
  font-weight: 700;
}

/* 能力标签入口 */
.home-capability-row {
  display: flex;
  flex-wrap: wrap;
  gap: 0.85rem;
  margin-top: 2.8rem;
}

.home-capability-chip {
  min-height: 42px;
  padding: 0.65rem 1.1rem;
  border: 1px solid rgba(220, 210, 191, 0.68);
  border-radius: 999px;
  background: rgba(255, 253, 249, 0.72);
  color: var(--primary-deep);
  font-size: 0.95rem;
  font-weight: 700;
  box-shadow: 0 10px 20px rgba(77, 92, 58, 0.05);
  transition: transform 0.2s ease, box-shadow 0.2s ease, background 0.2s ease;
}

.home-capability-chip:hover {
  background: rgba(229, 237, 216, 0.48);
  transform: translateY(-1px);
  box-shadow: 0 14px 26px rgba(77, 92, 58, 0.08);
}

/* ========== 响应式适配 ========== */
@media (max-width: 1260px) {
  .home-concept-grid {
    grid-template-columns: 1fr;
    gap: 32px;
  }

  .home-concept-stage {
    min-height: 520px;
    transform: scale(0.85);
    transform-origin: top left;
    order: 2;
  }

  .home-concept-copy {
    order: 1;
    padding: 0;
  }

  .home-concept-copy h1 {
    max-width: none;
  }

  .home-concept-copy__summary {
    max-width: none;
    margin-left: auto;
    margin-right: auto;
  }
}

@media (max-width: 980px) {
  .home-shell--conceptual {
    width: min(100% - 24px, 1480px);
    padding: 24px 0 72px;
  }

  .home-concept-hero {
    min-height: auto;
    padding: 28px 34px 40px;
    border-radius: 34px;
  }

  .home-concept-stage {
    min-height: 500px;
    transform: scale(0.8);
    transform-origin: top left;
  }

  .home-concept-copy h1 {
    font-size: clamp(2.2rem, 8vw, 3.4rem);
  }

  .home-concept-copy__summary {
    font-size: 0.98rem;
  }
}

@media (max-width: 640px) {
  .home-concept-hero {
    padding: 18px 18px 28px;
    border-radius: 24px;
  }

  .home-concept-stage {
    min-height: 360px;
    transform: scale(0.55);
  }

  .home-capability-row {
    width: 100%;
    align-items: stretch;
  }

  .home-capability-chip,
  .home-concept-copy__primary {
    width: 100%;
    justify-content: center;
  }

  .home-concept-copy h1 {
    font-size: clamp(2rem, 9vw, 3.2rem);
  }

  .home-concept-copy__summary {
    font-size: 0.95rem;
  }
}
</style>