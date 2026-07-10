<script setup>
import { useRouter, useRoute } from 'vue-router'

const router = useRouter()
const route = useRoute()

const emit = defineEmits(['logout'])

const navItems = [
  { label: '首页', icon: 'home', path: '/home' },
  { label: '乡村推荐', icon: 'book', path: '/knowledge' },
  { label: '乡野社区', icon: 'community', path: '/community' },
  { label: 'AI问答界面', icon: 'chat', path: '/assistant' },
  { label: '个人中心', icon: 'user', path: '/profile' },
]

const goTo = (path) => {
  if (route.path !== path) {
    router.push(path)
  }
}

const isActive = (path) => route.path === path
</script>

<template>
  <header class="site-header site-header--shared">
    <div>
      <p class="eyebrow">Rural Smart Travel</p>
      <h1>乡村旅游智慧推荐平台</h1>
    </div>

    <nav class="site-nav">
      <button
        v-for="item in navItems"
        :key="item.label"
        type="button"
        class="nav-link"
        :class="{ 'nav-link--active': isActive(item.path) }"
        @click="goTo(item.path)"
      >
        <span :class="['nav-icon', `nav-icon--${item.icon}`]"></span>
        {{ item.label }}
      </button>
      <button class="ghost-btn ghost-btn--small" @click="emit('logout')">退出登录</button>
    </nav>
  </header>
</template>
