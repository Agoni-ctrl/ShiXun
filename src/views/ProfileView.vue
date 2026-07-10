<script setup>
import { computed } from 'vue'
import { useRouter } from 'vue-router'
import AppHeader from '../components/AppHeader.vue'

const router = useRouter()
const savedUser = JSON.parse(localStorage.getItem('rural-tour-user') || '{}')

const qingshiImage = new URL('../../归档/闈掔煶鍙ゅ贩/寰俊鍥剧墖_20260708110740_509_53.jpg', import.meta.url).href
const teaImage = new URL(
  '../../归档/浜戞邯鑼惰胺/ddoGwZJqs51uN_nmWZEB-G5TPJ8AjSz803UFlwWHer7mmGE1UOehrdzlEycIXDBHZd3F1DZ9LzA6T1Atw836vvD0uEuYL5ChtWg3yvv9As1VIEfrOeklc09sJ6BijZQOa6OU4vuwU7-uzWJNgvzlcLwKuyBypSmdr3z-q5EDGu0AsmBCBpmjNCegkwcc32Pr.jpeg',
  import.meta.url,
).href
const valleyImage = new URL(
  '../../归档/浜戞邯鑼惰胺/k4ur1c3yO082CSdhts23La7fYLCZovd-Qd3ao1dfhVUOUcKwOR25AfBBVDnOXwiCOJmevHXgvV5KPIKwWFhjhIfZsj8430fXpRlZzZnhvq-l1jTSNxyS9GIAHCxi-13tjBm6LxOnlDa2auKlDlHavIr0ZB_M70FEnWSog3P3ZfMbtSjB0SPkAFHcfACvla9V.jpeg',
  import.meta.url,
).href
const orchardImage = new URL('../../归档/鏋滃洯/9cde8828a935c0c1957dbe2497114774.jpg', import.meta.url).href

const profileName = computed(() => savedUser.account || 'traveler01')

const stats = [
  { value: 12, label: '旅行足迹' },
  { value: 36, label: '收藏内容' },
  { value: 8, label: '游记发布' },
]

const sideItems = [
  { label: '我的主页', icon: 'home', active: true },
  { label: '我的旅行', icon: 'ticket' },
  { label: 'AI推荐中心', icon: 'target' },
  { label: '我的收藏', icon: 'star' },
  { label: '我的社区', icon: 'clover' },
  { label: '订单管理', icon: 'calendar' },
  { label: '设置', icon: 'gear' },
]

const tags = ['自然风光爱好者', '美食探索者', '摄影达人', '民宿体验者']

const travelDays = [
  'Day1: 武汉 → 恩施女儿城',
  'Day2: 乡村民宿 → 土家文化体验',
  'Day3: 生态农业园 → 返回',
]

const historyTrips = [
  { title: '浙江莫干山乡村游', date: '2026.5', price: '¥1200', image: qingshiImage },
  { title: '湖南凤凰古村游', date: '2026.4', price: '¥980', image: teaImage },
  { title: '云南大理乡村游', date: '2026.3', price: '¥1500', image: valleyImage },
]

const favoriteTypes = [
  { label: '景点收藏', value: 18, icon: 'pin' },
  { label: '民宿收藏', value: 12, icon: 'home' },
  { label: '美食收藏', value: 8, icon: 'food' },
  { label: '路线收藏', value: 6, icon: 'route' },
  { label: '游记收藏', value: 10, icon: 'note' },
]

const logout = () => {
  localStorage.removeItem('rural-tour-user')
  router.push('/login')
}
</script>

<template>
  <main class="profile-shell">
    <AppHeader @logout="logout" />

    <section class="profile-layout">
      <aside class="profile-sidebar profile-card">
        <div class="profile-user">
          <div class="profile-avatar">
            <span>{{ profileName.slice(0, 1).toUpperCase() }}</span>
          </div>
          <div>
            <h3>{{ profileName }}</h3>
            <p>乡村旅行探索者</p>
            <strong>Lv.3</strong>
          </div>
        </div>

        <div class="profile-stats">
          <article v-for="stat in stats" :key="stat.label">
            <strong>{{ stat.value }}</strong>
            <span>{{ stat.label }}</span>
          </article>
        </div>

        <nav class="profile-menu" aria-label="个人中心导航">
          <button
            v-for="item in sideItems"
            :key="item.label"
            type="button"
            :class="{ 'profile-menu__item--active': item.active }"
            class="profile-menu__item"
          >
            <span :class="['profile-menu__icon', `profile-menu__icon--${item.icon}`]"></span>
            {{ item.label }}
          </button>
        </nav>

        <div class="profile-illustration" aria-hidden="true">
          <div class="profile-illustration__sun"></div>
          <div class="profile-illustration__hill profile-illustration__hill--back"></div>
          <div class="profile-illustration__hill"></div>
          <div class="profile-illustration__house"></div>
          <div class="profile-illustration__tree profile-illustration__tree--left"></div>
          <div class="profile-illustration__tree profile-illustration__tree--right"></div>
        </div>
      </aside>

      <div class="profile-content">
        <section class="profile-card profile-tags">
          <h3>我的标签</h3>
          <div>
            <span v-for="tag in tags" :key="tag">{{ tag }}</span>
          </div>
        </section>

        <div class="profile-main-grid">
          <section class="profile-card travel-plan-card">
            <h3>当前旅行计划</h3>
            <div class="travel-plan-card__body">
              <img :src="teaImage" alt="湖北恩施乡村三日游" />
              <div>
                <h4>湖北恩施乡村三日游</h4>
                <p>2026.8.10 - 2026.8.12</p>
                <ul>
                  <li v-for="day in travelDays" :key="day">{{ day }}</li>
                </ul>
                <div class="travel-plan-card__actions">
                  <button type="button" class="primary-btn">继续规划</button>
                  <button type="button" class="ghost-btn">修改路线</button>
                </div>
              </div>
            </div>
          </section>

          <section class="profile-card insight-card">
            <h3>AI推荐洞察</h3>
            <div class="radar-chart" aria-label="AI 推荐偏好雷达图">
              <svg viewBox="0 0 260 220" role="img">
                <polygon class="radar-grid" points="130,22 220,86 186,194 74,194 40,86" />
                <polygon class="radar-grid" points="130,55 186,96 165,162 95,162 74,96" />
                <polygon class="radar-grid" points="130,88 153,105 144,132 116,132 107,105" />
                <line x1="130" y1="22" x2="130" y2="194" />
                <line x1="220" y1="86" x2="74" y2="194" />
                <line x1="186" y1="194" x2="40" y2="86" />
                <line x1="40" y1="86" x2="220" y2="86" />
                <line x1="74" y1="194" x2="130" y2="22" />
                <polygon class="radar-value" points="130,48 198,92 169,171 90,164 62,93" />
              </svg>
              <span class="radar-label radar-label--top">自然景观</span>
              <span class="radar-label radar-label--right">文化体验</span>
              <span class="radar-label radar-label--bottom-right">户外运动</span>
              <span class="radar-label radar-label--bottom-left">放松休闲</span>
              <span class="radar-label radar-label--left">美食探索</span>
            </div>
          </section>
        </div>

        <section class="profile-card trip-history-card">
          <div class="profile-section-title">
            <h3>历史旅行记录</h3>
            <button type="button">查看全部</button>
          </div>
          <div class="trip-history-grid">
            <article v-for="trip in historyTrips" :key="trip.title" class="trip-history-item">
              <img :src="trip.image" :alt="trip.title" />
              <div>
                <h4>{{ trip.title }}</h4>
                <p>{{ trip.date }}</p>
                <div>
                  <span>★★★★★</span>
                  <strong>{{ trip.price }}</strong>
                </div>
              </div>
            </article>
          </div>
        </section>

        <div class="profile-bottom-grid">
          <section class="profile-card favorites-card">
            <div class="profile-section-title">
              <h3>收藏内容</h3>
              <button type="button">查看全部</button>
            </div>
            <div class="favorite-list">
              <article v-for="favorite in favoriteTypes" :key="favorite.label">
                <span :class="['favorite-icon', `favorite-icon--${favorite.icon}`]"></span>
                <p>{{ favorite.label }}</p>
                <strong>{{ favorite.value }}</strong>
              </article>
            </div>
          </section>

          <section class="profile-card journal-card">
            <div class="profile-section-title">
              <h3>我的游记</h3>
              <button type="button">查看全部</button>
            </div>
            <article class="journal-preview">
              <img :src="orchardImage" alt="三天走进湘西古村" />
              <div>
                <h4>《三天走进湘西古村》</h4>
                <p>2026.5.12</p>
                <div class="journal-meta">
                  <span>浏览 1250</span>
                  <span>点赞 238</span>
                  <span>评论 42</span>
                </div>
              </div>
              <button type="button" class="ghost-btn ghost-btn--small">编辑</button>
            </article>
          </section>
        </div>
      </div>
    </section>
  </main>
</template>
