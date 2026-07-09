<script setup>
import { computed } from 'vue'
import { useRouter } from 'vue-router'
import AppHeader from '../components/AppHeader.vue'

const router = useRouter()
const user = JSON.parse(localStorage.getItem('rural-tour-user') || '{}')

const welcomeName = computed(() => user.account || '游客')

const logout = () => {
  localStorage.removeItem('rural-tour-user')
  router.push('/login')
}
</script>

<template>
  <main class="home-shell">
    <AppHeader @logout="logout" />

    <section class="hero-section hero-section--only">
      <div class="hero-copy">
        <p class="hero-badge">欢迎你，{{ welcomeName }}</p>
        <h2>把乡村风景、民宿体验和本地活动整合进一个更好用的平台</h2>
        <div class="hero-actions">
          <button type="button" class="primary-btn" @click="router.push('/knowledge')">查看乡村推荐</button>
          <button type="button" class="ghost-btn" @click="router.push('/assistant')">打开AI问答界面</button>
        </div>
      </div>

      <aside class="hero-side">
        <div class="stat-card stat-card--main">
          <span>今日精选</span>
          <strong>周末近郊，优先看采摘、溪谷和古村慢游</strong>
          <p>平台会结合季节、路程和活动类型，优先推荐更适合家庭、亲子和短途出游的乡村目的地。</p>
        </div>
        <div class="stat-grid">
          <article>
            <strong>热门玩法</strong>
            <span>古村漫游 / 民宿体验 / 田园采摘</span>
          </article>
          <article>
            <strong>出游建议</strong>
            <span>周末短途、自驾优先、错峰预约更省心</span>
          </article>
        </div>
      </aside>
    </section>
  </main>
</template>
