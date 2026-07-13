﻿<script setup>
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import AppHeader from '../components/AppHeader.vue'
import { clearSession, fetchCommunityPosts, fetchPublicRecommendations, getSession } from '../utils/auth'
import defaultAvatar from '../assets/profile/default-avatar.svg'

const router = useRouter()
const session = getSession() || {}

const profileName = computed(() => session.displayName || session.account || 'traveler01')
const profileRole = computed(() => (session.role === 'admin' ? '平台管理员' : '乡野旅行探索者'))

const currentTab = ref('home')

const sideItems = [
  { key: 'home', label: '我的主页', icon: 'home' },
  { key: 'tags', label: '我的标签', icon: 'tag' },
  { key: 'favorites', label: '我的收藏', icon: 'star' },
  { key: 'community', label: '我的社区', icon: 'clover' },
  { key: 'settings', label: '设置', icon: 'gear' },
]

const switchTab = (key) => {
  currentTab.value = key
}

const FAVORITES_KEY = 'rural_tour_favorites'

const loadFavorites = () => {
  try {
    const saved = localStorage.getItem(FAVORITES_KEY)
    return saved ? JSON.parse(saved) : []
  } catch {
    return []
  }
}

const favoriteTitles = ref(loadFavorites())
const knowledgeCards = ref([])
const communityPosts = ref([])
const communityError = ref('')

const refreshFavorites = () => {
  favoriteTitles.value = loadFavorites()
}

const refreshCommunity = async () => {
  try {
    communityPosts.value = await fetchCommunityPosts()
    communityError.value = ''
  } catch (error) {
    communityError.value = error.message || '社区数据加载失败。'
  }
}

const favoriteCards = computed(() => {
  return knowledgeCards.value.filter((card) => favoriteTitles.value.includes(card.title))
})

const favoriteCount = computed(() => favoriteCards.value.length)

const myLikedPosts = computed(() => {
  return communityPosts.value.filter((post) => post.liked)
})

const myLikedCount = computed(() => myLikedPosts.value.length)

const mySharedPosts = computed(() => {
  return communityPosts.value.filter((post) => post.shared)
})

const mySharedCount = computed(() => mySharedPosts.value.length)

const myComments = computed(() => {
  const result = []
  communityPosts.value.forEach((post) => {
    if (Array.isArray(post.commentEntries)) {
      post.commentEntries.forEach((comment) => {
        if (comment.authorId === session.id) {
          result.push({ ...comment, postTitle: post.title, postId: post.id })
        }
      })
    }
  })
  return result
})

const myCommentCount = computed(() => myComments.value.length)

const myPosts = computed(() => {
  return communityPosts.value.filter((post) => post.authorId === session.id)
})

const myPostCount = computed(() => myPosts.value.length)

const userTags = ref(['自然风光爱好者', '美食探索者', '摄影记录控', '民宿体验派'])
const newTagInput = ref('')
const tagEditNotice = ref('')

const addTag = () => {
  const tag = newTagInput.value.trim()
  if (!tag) {
    tagEditNotice.value = '请输入标签内容。'
    return
  }
  if (userTags.value.includes(tag)) {
    tagEditNotice.value = '该标签已存在。'
    return
  }
  userTags.value.push(tag)
  newTagInput.value = ''
  tagEditNotice.value = '标签已添加。'
}

const removeTag = (tag) => {
  userTags.value = userTags.value.filter((t) => t !== tag)
  tagEditNotice.value = '标签已删除。'
}

const recommendedTags = ['古村探访', '茶园漫步', '亲子露营', '非遗体验', '田园摄影', '溪流徒步', '星空观测', '乡村美食']

const addRecommendedTag = (tag) => {
  if (userTags.value.includes(tag)) {
    tagEditNotice.value = '该标签已存在。'
    return
  }
  userTags.value.push(tag)
  tagEditNotice.value = `已添加标签「${tag}」。`
}

const settingsForm = ref({
  displayName: session.displayName || '',
  email: '',
  bio: '',
})
const settingsNotice = ref('')

const saveSettings = () => {
  settingsNotice.value = '设置已保存。'
}

const logout = () => {
  clearSession()
  router.push('/login')
}

// ===== 收藏筛选与分页 =====
const filterCategory = ref('全部')
const searchQuery = ref('')
const currentPage = ref(1)
const pageSize = 6

const categoryOptions = ['全部', '古村漫游', '山野休闲', '民宿度假', '亲子采摘', '水岸慢游', '乡创集市']

const filteredFavorites = computed(() => {
  let cards = favoriteCards.value
  if (filterCategory.value !== '全部') {
    cards = cards.filter((card) => card.tag === filterCategory.value)
  }
  if (searchQuery.value.trim()) {
    const query = searchQuery.value.trim().toLowerCase()
    cards = cards.filter((card) => card.title.toLowerCase().includes(query))
  }
  return cards
})

const totalPages = computed(() => Math.max(1, Math.ceil(filteredFavorites.value.length / pageSize)))

const paginatedFavorites = computed(() => {
  const start = (currentPage.value - 1) * pageSize
  return filteredFavorites.value.slice(start, start + pageSize)
})

const changePage = (page) => {
  if (page >= 1 && page <= totalPages.value) {
    currentPage.value = page
  }
}

const goToPage = (event) => {
  const page = parseInt(event.target.value, 10)
  if (!isNaN(page) && page >= 1 && page <= totalPages.value) {
    currentPage.value = page
  }
}

// ===== 社区详情切换 =====
const activeCommunityTab = ref('like')

const communityStatCards = [
  { key: 'like', label: '我的点赞', count: myLikedCount, iconClass: 'community-stat-icon--like' },
  { key: 'share', label: '我的分享', count: mySharedCount, iconClass: 'community-stat-icon--share' },
  { key: 'comment', label: '我的评论', count: myCommentCount, iconClass: 'community-stat-icon--comment' },
  { key: 'post', label: '我发布的帖子', count: myPostCount, iconClass: 'community-stat-icon--post' },
]

const communityDetailTitle = computed(() => {
  const map = { like: '我的点赞', share: '我的分享', comment: '我的评论', post: '我发布的帖子' }
  return map[activeCommunityTab.value] || '详情'
})

const communityDetailList = computed(() => {
  switch (activeCommunityTab.value) {
    case 'like':
      return myLikedPosts.value.map((post) => ({
        id: post.id,
        title: post.title,
        subtitle: post.author,
        meta: post.time,
        cover: post.cover,
        type: 'like',
      }))
    case 'share':
      return mySharedPosts.value.map((post) => ({
        id: post.id,
        title: post.title,
        subtitle: post.author,
        meta: post.time,
        cover: post.cover,
        type: 'share',
      }))
    case 'comment':
      return myComments.value.map((comment) => ({
        id: comment.postId,
        title: comment.postTitle,
        content: comment.content,
        meta: comment.time || '',
        type: 'comment',
      }))
    case 'post':
      return myPosts.value.map((post) => ({
        id: post.id,
        title: post.title,
        subtitle: post.category,
        excerpt: post.excerpt,
        meta: post.time,
        cover: post.cover,
        likes: post.likes,
        comments: post.comments,
        shares: post.shares,
        type: 'post',
      }))
    default:
      return []
  }
})

const switchCommunityTab = (key) => {
  activeCommunityTab.value = key
}

onMounted(() => {
  refreshCommunity()
  fetchPublicRecommendations()
    .then((items) => {
      knowledgeCards.value = items
    })
    .catch(() => {
      knowledgeCards.value = []
    })
})
</script>

<template>
  <main class="profile-shell">
    <AppHeader @logout="logout" />

    <section class="profile-layout">
      <aside class="profile-sidebar profile-card">
        <div class="profile-user">
          <div class="profile-avatar">
            <img :src="defaultAvatar" alt="用户头像" />
          </div>
          <div>
            <h3>{{ profileName }}</h3>
            <p>{{ profileRole }}</p>
            <strong>Lv.3</strong>
          </div>
        </div>

        <nav class="profile-menu" aria-label="个人中心导航">
          <button
            v-for="item in sideItems"
            :key="item.key"
            type="button"
            :class="{ 'profile-menu__item--active': currentTab === item.key }"
            class="profile-menu__item"
            @click="switchTab(item.key)"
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
        <section v-if="currentTab === 'home'" class="profile-home-tab">
          <section class="profile-card profile-tags">
            <h3>我的标签</h3>
            <div>
              <span v-for="tag in userTags" :key="tag">{{ tag }}</span>
            </div>
          </section>

          <div class="profile-main-grid">
            <section class="profile-card insight-card insight-card--full">
              <h3>AI 推荐洞察</h3>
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
                  <circle class="radar-dot" cx="130" cy="48" r="4" />
                  <circle class="radar-dot" cx="198" cy="92" r="4" />
                  <circle class="radar-dot" cx="169" cy="171" r="4" />
                  <circle class="radar-dot" cx="90" cy="164" r="4" />
                  <circle class="radar-dot" cx="62" cy="93" r="4" />
                  <text class="radar-num" x="130" y="40" text-anchor="middle">85</text>
                  <text class="radar-num" x="206" y="88" text-anchor="start">72</text>
                  <text class="radar-num" x="177" y="183" text-anchor="start">65</text>
                  <text class="radar-num" x="78" y="176" text-anchor="end">78</text>
                  <text class="radar-num" x="50" y="88" text-anchor="end">80</text>
                </svg>
                <span class="radar-label radar-label--top">自然景观</span>
                <span class="radar-label radar-label--right">文化体验</span>
                <span class="radar-label radar-label--bottom-right">户外活动</span>
                <span class="radar-label radar-label--bottom-left">放松休闲</span>
                <span class="radar-label radar-label--left">美食探索</span>
              </div>
            </section>

            <section class="profile-card quick-actions-card">
              <h3>快捷入口</h3>
              <div class="quick-actions-grid">
                <button type="button" class="quick-action-item" @click="switchTab('favorites')">
                  <span class="profile-menu__icon profile-menu__icon--star"></span>
                  <strong>我的收藏</strong>
                  <span>已收藏 {{ favoriteCount }} 个目的地</span>
                </button>
                <button type="button" class="quick-action-item" @click="switchTab('community')">
                  <span class="profile-menu__icon profile-menu__icon--clover"></span>
                  <strong>我的社区</strong>
                  <span>{{ myPostCount }} 帖 · {{ myLikedCount }} 赞</span>
                </button>
                <button type="button" class="quick-action-item" @click="router.push('/knowledge')">
                  <span class="profile-menu__icon profile-menu__icon--target"></span>
                  <strong>乡村推荐</strong>
                  <span>探索旅行目的地</span>
                </button>
                <button type="button" class="quick-action-item" @click="router.push('/community')">
                  <span class="profile-menu__icon profile-menu__icon--ticket"></span>
                  <strong>社区广场</strong>
                  <span>参与话题讨论</span>
                </button>
              </div>
            </section>
          </div>
        </section>

        <section v-if="currentTab === 'tags'" class="profile-tags-tab">
          <div class="profile-section-title">
            <h3>我的标签</h3>
            <span class="tags-count-badge">{{ userTags.length }} 个标签</span>
          </div>
          <div class="profile-card tag-manager-card">
            <div class="tag-manager-input">
              <input
                v-model="newTagInput"
                type="text"
                class="tag-manager-field"
                placeholder="输入新标签名称（如：日出爱好者）"
                @keyup.enter="addTag"
              />
              <button type="button" class="primary-btn" @click="addTag">添加标签</button>
            </div>
            <p v-if="tagEditNotice" class="tag-manager-notice">{{ tagEditNotice }}</p>
            <div class="tag-manager-list">
              <article v-for="tag in userTags" :key="tag" class="tag-manager-item">
                <span>{{ tag }}</span>
                <button type="button" class="tag-manager-remove" @click="removeTag(tag)" aria-label="删除标签">×</button>
              </article>
              <p v-if="!userTags.length" class="tag-manager-empty">暂无标签，添加一个吧。</p>
            </div>
          </div>

          <div class="profile-card tag-recommend-card">
            <div class="tag-recommend-header">
              <h4>推荐标签</h4>
              <span class="tag-recommend-hint">点击即可快速添加</span>
            </div>
            <div class="tag-recommend-list">
              <button
                v-for="rtag in recommendedTags"
                :key="rtag"
                type="button"
                class="tag-recommend-item"
                :class="{ 'tag-recommend-item--added': userTags.includes(rtag) }"
                :disabled="userTags.includes(rtag)"
                @click="addRecommendedTag(rtag)"
              >
                <span class="tag-recommend-plus">+</span>
                {{ rtag }}
              </button>
            </div>
          </div>
        </section>

        <section v-if="currentTab === 'favorites'" class="profile-favorites-tab">
          <div class="profile-section-title">
            <h3>我的收藏</h3>
            <button type="button" @click="refreshFavorites">刷新</button>
          </div>
          <p class="profile-section-sub">
            共收藏 <strong>{{ favoriteCount }}</strong> 个乡村推荐目的地
          </p>

          <div class="favorites-toolbar">
            <div class="favorites-toolbar__left">
              <label class="favorites-filter-label">分类：</label>
              <select v-model="filterCategory" class="favorites-filter-select">
                <option v-for="opt in categoryOptions" :key="opt" :value="opt">{{ opt }}</option>
              </select>
            </div>
            <div class="favorites-toolbar__right">
              <input
                v-model="searchQuery"
                type="text"
                class="favorites-search-input"
                placeholder="搜索目的地名称..."
              />
            </div>
          </div>

          <div v-if="paginatedFavorites.length" class="favorites-grid">
            <article
              v-for="card in paginatedFavorites"
              :key="card.title"
              class="profile-card favorites-grid-card"
            >
              <img :src="card.image" :alt="card.title" class="favorites-grid-card__img" />
              <div class="favorites-grid-card__body">
                <h4>{{ card.title }}</h4>
                <div class="favorites-grid-card__tags">
                  <span class="favorite-scenic-tag">{{ card.tag }}</span>
                  <span class="favorite-scenic-level">{{ card.level }}</span>
                </div>
                <p class="favorites-grid-card__desc">{{ card.caseText }}</p>
              </div>
            </article>
          </div>

          <div v-if="!paginatedFavorites.length && favoriteCards.length" class="profile-card profile-empty-card">
            <p>没有匹配的收藏内容。</p>
          </div>
          <div v-else-if="!favoriteCards.length" class="profile-card profile-empty-card">
            <p>还没有收藏任何乡村推荐内容。</p>
            <button type="button" class="primary-btn" @click="router.push('/knowledge')">去乡村推荐看看</button>
          </div>

          <div v-if="totalPages > 1" class="favorites-pagination">
            <button
              type="button"
              class="favorites-pagination__btn"
              :disabled="currentPage === 1"
              @click="changePage(currentPage - 1)"
            >
              ‹ 上一页
            </button>
            <div class="favorites-pagination__pages">
              <button
                v-for="page in totalPages"
                :key="page"
                type="button"
                class="favorites-pagination__num"
                :class="{ 'favorites-pagination__num--active': page === currentPage }"
                @click="changePage(page)"
              >
                {{ page }}
              </button>
            </div>
            <button
              type="button"
              class="favorites-pagination__btn"
              :disabled="currentPage === totalPages"
              @click="changePage(currentPage + 1)"
            >
              下一页 ›
            </button>
            <div class="favorites-pagination__jump">
              <span>跳至</span>
              <input
                type="number"
                class="favorites-pagination__jump-input"
                :min="1"
                :max="totalPages"
                :value="currentPage"
                @change="goToPage"
              />
              <span>页</span>
            </div>
          </div>
        </section>

        <section v-if="currentTab === 'community'" class="profile-community-tab">
          <div class="profile-section-title">
            <h3>我的社区</h3>
            <button type="button" @click="refreshCommunity">刷新</button>
          </div>
          <p v-if="communityError" class="profile-section-sub">{{ communityError }}</p>

          <div class="community-stats-row">
            <article
              v-for="card in communityStatCards"
              :key="card.key"
              class="profile-card community-stat-card-h"
              :class="{ 'community-stat-card-h--active': activeCommunityTab === card.key }"
              @click="switchCommunityTab(card.key)"
            >
              <span class="community-stat-icon" :class="card.iconClass"></span>
              <div class="community-stat-card-h__info">
                <strong>{{ card.count }}</strong>
                <p>{{ card.label }}</p>
              </div>
            </article>
          </div>

          <div class="profile-section-divider">
            <h3>{{ communityDetailTitle }}</h3>
          </div>

          <div v-if="communityDetailList.length" class="community-detail-list">
            <article
              v-for="(item, idx) in communityDetailList"
              :key="item.id + '-' + idx"
              class="profile-card community-detail-item"
            >
              <template v-if="item.type === 'comment'">
                <div class="community-detail-item__body community-detail-item__body--comment">
                  <h4>{{ item.title }}</h4>
                  <p class="community-detail-comment-text">“{{ item.content }}”</p>
                  <span class="community-detail-meta">{{ item.meta }}</span>
                </div>
              </template>
              <template v-else>
                <img v-if="item.cover" :src="item.cover" :alt="item.title" class="community-detail-thumb" />
                <div class="community-detail-item__body">
                  <h4>{{ item.title }}</h4>
                  <p v-if="item.excerpt">{{ item.excerpt }}</p>
                  <div class="community-detail-meta-row">
                    <span v-if="item.subtitle">{{ item.subtitle }}</span>
                    <span>{{ item.meta }}</span>
                    <template v-if="item.type === 'post'">
                      <span>♥ {{ item.likes }}</span>
                      <span>✎ {{ item.comments }}</span>
                      <span>↗ {{ item.shares }}</span>
                    </template>
                  </div>
                </div>
              </template>
            </article>
          </div>
          <div v-else class="profile-card profile-empty-card">
            <p>暂无{{ communityDetailTitle }}内容。</p>
            <button type="button" class="primary-btn" @click="router.push('/community')">去社区看看</button>
          </div>
        </section>

        <section v-if="currentTab === 'settings'" class="profile-settings-tab">
          <div class="profile-section-title">
            <h3>设置</h3>
          </div>
          <div class="profile-card settings-card">
            <div class="settings-group">
              <label>账号</label>
              <p class="settings-value">{{ session.account || '未设置' }}</p>
            </div>
            <div class="settings-group">
              <label>昵称</label>
              <input
                v-model="settingsForm.displayName"
                type="text"
                class="settings-input"
                placeholder="输入昵称"
              />
            </div>
            <div class="settings-group">
              <label>邮箱</label>
              <input
                v-model="settingsForm.email"
                type="email"
                class="settings-input"
                placeholder="输入邮箱"
              />
            </div>
            <div class="settings-group">
              <label>个人简介</label>
              <textarea
                v-model="settingsForm.bio"
                class="settings-textarea"
                rows="4"
                placeholder="写一段自我介绍..."
              ></textarea>
            </div>
            <p v-if="settingsNotice" class="settings-notice">{{ settingsNotice }}</p>
            <button type="button" class="primary-btn" @click="saveSettings">保存设置</button>
          </div>
        </section>
      </div>
    </section>
  </main>
</template>
