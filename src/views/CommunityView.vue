
<script setup>
import { computed, ref } from 'vue'
import { useRouter } from 'vue-router'
import AppHeader from '../components/AppHeader.vue'
import { clearSession, getSession } from '../utils/auth'
import qingshiImage from '../assets/community/qingshi.jpg'
import yunxiImage from '../assets/community/yunxi.jpeg'
import orchardImage from '../assets/community/orchard.jpg'

const router = useRouter()


const STORAGE_KEY = 'rural_tour_community_posts'
const routerUser = getSession() || {}
const scenicImages = [qingshiImage, yunxiImage, orchardImage]
const categoryOptions = ['全部', '乡村趣事', '路线分享', '民宿体验', '活动见闻']
const categoryCoverMap = {
  '乡村趣事': qingshiImage,
  '路线分享': orchardImage,
  '民宿体验': yunxiImage,
  '活动见闻': qingshiImage,
}
const categoryToneMap = {
  '乡村趣事': 'warm',
  '路线分享': 'sky',
  '民宿体验': 'gold',
  '活动见闻': 'berry',
}
const toneLabelMap = {
  warm: '暖调',
  sky: '清透',
  gold: '丰收',
  berry: '晚霞',
}
const getStableCover = (post, index = 0) => {
  if (scenicImages.includes(post.cover)) return post.cover
  if (post.cover) return post.cover
  return categoryCoverMap[post.category] || scenicImages[index % scenicImages.length]
}

const handleImageError = (event, post, index = 0) => {
  const fallbackCover = getStableCover(post, index)
  if (event.target.src !== fallbackCover) {
    event.target.src = fallbackCover
  }
}
const seedPosts = [
  {
    id: 101,
    title: '傍晚的青石古巷，比白天更值得慢慢逛',
    author: '山风慢慢',
    role: '周末体验官',
    location: '青石古巷',
    category: '乡村趣事',
    excerpt: '刚好碰到村口的小型即兴表演，游客不多，整条巷子都很松弛。',
    tags: ['古村漫游', '傍晚氛围', '轻松治愈'],
    likes: 86,
    favorites: 34,
    shares: 12,
    comments: 18,
    liked: false,
    favorited: false,
    time: '2小时前',
    featured: true,
    cover: qingshiImage,
    tone: 'warm',
  },
  {
    id: 102,
    title: '带小朋友去采摘，半天这样排刚刚好',
    author: '田田周末记',
    role: '亲子出行用户',
    location: '果香采摘园',
    category: '路线分享',
    excerpt: '上午采摘，午后溪边休息，路线不累，也方便拍照和补给。',
    tags: ['亲子周末', '采摘', '半日路线'],
    likes: 61,
    favorites: 40,
    shares: 20,
    comments: 11,
    liked: false,
    favorited: false,
    time: '今天 09:20',
    featured: false,
    cover: orchardImage,
    tone: 'sky',
  },
  {
    id: 103,
    title: '这家田野民宿适合安静住一晚，清晨视野很值',
    author: '住进风景里',
    role: '民宿爱好者',
    location: '稻田栖居',
    category: '民宿体验',
    excerpt: '不是花哨路线，但窗外田景和清晨雾气真的会让人想多待一会。',
    tags: ['精品民宿', '田园清晨', '慢旅行'],
    likes: 49,
    favorites: 29,
    shares: 9,
    comments: 7,
    liked: false,
    favorited: false,
    time: '昨天',
    featured: false,
    cover: yunxiImage,
    tone: 'gold',
  },
  {
    id: 104,
    title: '赶上晒秋活动，半小时就拍满了相册',
    author: '阿满在路上',
    role: '摄影爱好者',
    location: '云溪晒场',
    category: '活动见闻',
    excerpt: '现场有手作摊和小型演出，色彩层次很满，适合边逛边拍。',
    tags: ['晒秋活动', '出片点', '周末集市'],
    likes: 73,
    favorites: 25,
    shares: 15,
    comments: 10,
    liked: false,
    favorited: false,
    time: '昨天 16:30',
    featured: false,
    cover: qingshiImage,
    tone: 'berry',
  },
]

const quickBoards = [
  { title: '短途路线', value: '12 条', note: '轻松半日', tone: 'sky' },
  { title: '民宿收藏', value: '28 家', note: '本周热度高', tone: 'gold' },
  { title: '热门话题', value: '07 个', note: '大家正在聊', tone: 'warm' },
]

const recommendBoards = [
  {
    id: 'rec-1',
    title: '雨后古村拍照位',
    note: '推荐从西口进',
    image: qingshiImage,
    tone: 'warm',
  },
  {
    id: 'rec-2',
    title: '果园亲子半日线',
    note: '采摘 + 小溪歇脚',
    image: orchardImage,
    tone: 'sky',
  },
  {
    id: 'rec-3',
    title: '适合安静住一晚',
    note: '清晨景色很稳',
    image: yunxiImage,
    tone: 'gold',
  },
]

const normalizePost = (post, index = 0) => ({
  ...post,
  cover: getStableCover(post, index),
  tone: post.tone || categoryToneMap[post.category] || ['warm', 'sky', 'gold'][index % 3],
  tags: Array.isArray(post.tags) && post.tags.length ? post.tags : ['乡野分享'],
  excerpt: post.excerpt || post.content || '',
  likes: Number(post.likes || 0),
  favorites: Number(post.favorites || 0),
  shares: Number(post.shares || 0),
  comments: Number(post.comments || 0),
  liked: Boolean(post.liked),
  favorited: Boolean(post.favorited),
  commentEntries: Array.isArray(post.commentEntries) ? post.commentEntries : [],
  commentDraft: post.commentDraft || '',
})

const loadPosts = () => {
  const saved = localStorage.getItem(STORAGE_KEY)
  if (!saved) return seedPosts.map(normalizePost)

  try {
    const parsed = JSON.parse(saved)
    if (!Array.isArray(parsed) || !parsed.length) {
      return seedPosts.map(normalizePost)
    }
    return parsed.map(normalizePost)
  } catch {
    return seedPosts.map(normalizePost)
  }
}

const posts = ref(loadPosts())
const activeCategory = ref('全部')
const searchKeyword = ref('')
const newPostTitle = ref('')
const newPostContent = ref('')
const newPostCategory = ref('乡村趣事')
const newPostImages = ref([])
const MAX_IMAGES = 6
const composerNotice = ref('')
const sharePulseId = ref(null)
const expandedCommentId = ref(null)

const userName = computed(() => routerUser.account || '游客用户')
const featuredPost = computed(() => posts.value.find((post) => post.featured) || posts.value[0])
const filteredPosts = computed(() => {
  const keyword = searchKeyword.value.trim().toLowerCase()
  return posts.value.filter((post) => {
    const matchCategory = activeCategory.value === '全部' || post.category === activeCategory.value
    const haystack = `${post.title} ${post.excerpt} ${post.location} ${post.author} ${post.tags.join(' ')}`.toLowerCase()
    const matchKeyword = !keyword || haystack.includes(keyword)
    return matchCategory && matchKeyword
  })
})
const hotTopics = computed(() => {
  const topicMap = new Map()
  posts.value.forEach((post) => {
    post.tags.forEach((tag) => topicMap.set(tag, (topicMap.get(tag) || 0) + 1))
  })
  return [...topicMap.entries()]
    .sort((a, b) => b[1] - a[1])
    .slice(0, 6)
    .map(([label, count]) => ({ label, count }))
})
const recommendedPosts = computed(() => [...posts.value].sort((a, b) => b.favorites - a.favorites).slice(0, 3))
const recentBrowsed = computed(() => posts.value.slice(0, 3))
const hotRank = computed(() => [...posts.value].sort((a, b) => (b.likes + b.favorites + b.shares) - (a.likes + a.favorites + a.shares)).slice(0, 5))
const communityStats = computed(() => ({
  posts: posts.value.length,
  likes: posts.value.reduce((sum, post) => sum + post.likes, 0),
  shares: posts.value.reduce((sum, post) => sum + post.shares, 0),
}))

const persistPosts = () => {
  localStorage.setItem(STORAGE_KEY, JSON.stringify(posts.value))
}

const selectCategory = (category) => {
  activeCategory.value = category
}

const toggleLike = (postId) => {
  const target = posts.value.find((post) => post.id === postId)
  if (!target) return
  target.liked = !target.liked
  target.likes = Math.max(0, target.likes + (target.liked ? 1 : -1))
  composerNotice.value = target.liked ? '已点赞这条分享。' : '已取消点赞。'
  persistPosts()
}

const toggleFavorite = (postId) => {
  const target = posts.value.find((post) => post.id === postId)
  if (!target) return
  target.favorited = !target.favorited
  target.favorites += target.favorited ? 1 : -1
  composerNotice.value = target.favorited ? '已加入收藏。' : '已取消收藏。'
  persistPosts()
}
const toggleCommentPanel = (postId) => {
  expandedCommentId.value = expandedCommentId.value === postId ? null : postId
}

const buildShareText = (post) => `${post.title}\n${post.excerpt}\n地点：${post.location}`

const sharePost = async (postId) => {
  const target = posts.value.find((post) => post.id === postId)
  if (!target) return

  const shareText = buildShareText(target)

  try {
    if (navigator.share) {
      await navigator.share({
        title: target.title,
        text: shareText,
      })
    } else if (navigator.clipboard?.writeText) {
      await navigator.clipboard.writeText(shareText)
    }
  } catch {
    composerNotice.value = '分享已取消。'
    return
  }

  if (!target.shared) {
    target.shared = true
    target.shares += 1
  }

  sharePulseId.value = postId
  composerNotice.value = navigator.share ? '已调起分享。' : '分享文案已复制，可直接转发。'
  window.setTimeout(() => {
    if (sharePulseId.value === postId) {
      sharePulseId.value = null
    }
  }, 1400)
  persistPosts()
}

const submitComment = (postId) => {
  const target = posts.value.find((post) => post.id === postId)
  if (!target) return

  const content = target.commentDraft.trim()
  if (content.length < 2) {
    composerNotice.value = '评论至少输入 2 个字。'
    expandedCommentId.value = postId
    return
  }

  target.commentEntries.unshift({
    id: `comment-${Date.now()}`,
    author: userName.value,
    content,
    time: '刚刚',
  })
  target.commentDraft = ''
  target.comments += 1
  expandedCommentId.value = postId
  composerNotice.value = '评论已发布。'
  persistPosts()
}

const removeComment = (postId, commentId) => {
  const target = posts.value.find((post) => post.id === postId)
  if (!target) return

  const nextComments = target.commentEntries.filter((comment) => comment.id !== commentId)
  if (nextComments.length === target.commentEntries.length) return

  target.commentEntries = nextComments
  target.comments = Math.max(0, target.comments - 1)
  composerNotice.value = '评论已删除。'
  persistPosts()
}

const handleImageSelect = (event) => {
  const files = Array.from(event.target.files)
  if (!files.length) return

  const remaining = MAX_IMAGES - newPostImages.value.length
  if (remaining <= 0) {
    composerNotice.value = `最多只能上传 ${MAX_IMAGES} 张图片。`
    event.target.value = ''
    return
  }

  const selectedFiles = files.slice(0, remaining)
  let loadedCount = 0

  selectedFiles.forEach((file) => {
    if (!file.type.startsWith('image/')) {
      composerNotice.value = '只支持上传图片文件。'
      return
    }
    if (file.size > 5 * 1024 * 1024) {
      composerNotice.value = '单张图片不能超过 5MB。'
      return
    }

    const reader = new FileReader()
    reader.onload = (e) => {
      newPostImages.value.push(e.target.result)
      loadedCount++
      if (loadedCount === selectedFiles.length) {
        composerNotice.value = `已选择 ${newPostImages.value.length} 张图片。`
      }
    }
    reader.readAsDataURL(file)
  })

  event.target.value = ''
}

const removeImage = (index) => {
  newPostImages.value.splice(index, 1)
  composerNotice.value = newPostImages.value.length
    ? `已选择 ${newPostImages.value.length} 张图片。`
    : ''
}

const submitPost = () => {
  const title = newPostTitle.value.trim()
  const content = newPostContent.value.trim()

  if (title.length < 6 || content.length < 20) {
    composerNotice.value = '标题至少 6 个字，内容至少 20 个字。'
    return
  }

  const category = newPostCategory.value
  posts.value.unshift(
    normalizePost({
      id: Date.now(),
      title,
      author: userName.value,
      role: '刚刚发布',
      location: '乡野社区',
      category,
      excerpt: content,
      images: [...newPostImages.value],
      likes: 0,
      favorites: 0,
      shares: 0,
      comments: 0,
      liked: false,
      favorited: false,
      time: '刚刚',
      featured: false,
      tags: [category, '用户分享'],
      cover: newPostImages.value.length ? newPostImages.value[0] : categoryCoverMap[category],
      tone: categoryToneMap[category],
    }),
  )

  newPostTitle.value = ''
  newPostContent.value = ''
  newPostCategory.value = '乡村趣事'
  newPostImages.value = []
  composerNotice.value = '发布成功，已进入内容流顶部。'
  activeCategory.value = '全部'
  persistPosts()
}

const logout = () => {
  clearSession()
  router.push('/login')
}
</script>

<template>
  <main class="community-shell community-news-shell">
    <AppHeader @logout="logout" />

    <section class="community-search-panel">
      <div class="community-search-row">
        <input v-model="searchKeyword" type="search" class="community-search-input" placeholder="搜索目的地、路线、民宿、活动..." />
        <button type="button" class="primary-btn community-search-btn" @click="selectCategory('全部')">搜索</button>
      </div>
      <div class="community-hot-searches">
        <span>热门搜索：</span>
        <button
          v-for="category in categoryOptions.slice(1)"
          :key="category"
          type="button"
          class="community-search-chip"
          :class="{ 'community-search-chip--active': activeCategory === category }"
          @click="selectCategory(category)"
        >
          {{ category }}
        </button>
      </div>
    </section>

    <section class="community-news-layout">
      <div class="community-news-main">
        <section class="community-alert-section">
          <div class="community-section-title">
            <h2>精选看点</h2>
            <span>{{ filteredPosts.length }} 条内容</span>
          </div>

          <div class="community-alert-grid">
            <article
              v-for="post in filteredPosts.slice(0, 3)"
              :key="post.id"
              class="community-alert-card"
              :class="`community-alert-card--${post.tone}`"
            >
              <div class="community-alert-card__image">
                <img :src="post.cover" :alt="post.title" loading="lazy" @error="handleImageError($event, post)" />
                <span>{{ post.category }}</span>
              </div>
              <div class="community-alert-card__body">
                <h3>{{ post.title }}</h3>
                <p>{{ post.excerpt }}</p>
                <span class="community-alert-card__tag">{{ post.tags[0] }}</span>
              </div>
            </article>
          </div>
        </section>

        <section class="community-feed-section">
          <div class="community-section-title community-section-title--feed">
            <h2>最新动态</h2>
            <div class="community-filter-group" role="tablist" aria-label="帖子分类筛选">
              <button
                v-for="category in categoryOptions"
                :key="category"
                type="button"
                class="community-filter-chip"
                :class="{ 'community-filter-chip--active': activeCategory === category }"
                @click="selectCategory(category)"
              >
                {{ category }}
              </button>
            </div>
          </div>

          <div class="community-news-list">
            <article
              v-for="post in filteredPosts"
              :key="post.id"
              class="community-news-item"
              :class="`community-news-item--${post.tone}`"
            >
              <div class="community-news-item__thumb">
                <img :src="post.cover" :alt="post.title" loading="lazy" @error="handleImageError($event, post)" />
                <span>{{ toneLabelMap[post.tone] }}</span>
              </div>

              <div class="community-news-item__content">
                <div class="community-news-item__meta">
                  <strong>{{ post.author }}</strong>
                  <span>{{ post.role }}</span>
                  <i></i>
                  <span>{{ post.time }}</span>
                </div>
                <h3>{{ post.title }}</h3>
                <p>{{ post.excerpt }}</p>
                <div class="community-news-item__tags">
                  <span v-for="tag in post.tags" :key="tag"># {{ tag }}</span>
                </div>
              </div>

              <div class="community-news-item__actions">
                <button
                  type="button"
                  class="community-icon-action community-icon-action--like"
                  :class="{ 'community-icon-action--active': post.liked }"
                  :aria-pressed="post.liked"
                  @click="toggleLike(post.id)"
                >
                  <span>♥</span>{{ post.likes }}
                </button>
                <button
                  type="button"
                  class="community-icon-action community-icon-action--comment"
                  :class="{ 'community-icon-action--active': expandedCommentId === post.id }"
                  :aria-expanded="expandedCommentId === post.id"
                  @click="toggleCommentPanel(post.id)"
                >
                  <span>✎</span>{{ post.comments }}
                </button>
                <button
                  type="button"
                  class="community-icon-action community-icon-action--share"
                  :class="{ 'community-icon-action--active': sharePulseId === post.id || post.shared }"
                  @click="sharePost(post.id)"
                >
                  <span>↗</span>{{ post.shares }}
                </button>
              </div>

              <div v-if="expandedCommentId === post.id" class="community-comment-panel">
                <div class="community-comment-composer">
                  <textarea
                    v-model="post.commentDraft"
                    class="community-comment-textarea"
                    rows="3"
                    placeholder="写下你的看法、路线建议或补充体验"
                  ></textarea>
                  <button type="button" class="primary-btn" @click="submitComment(post.id)">发布评论</button>
                </div>

                <div v-if="post.commentEntries.length" class="community-comment-list">
                  <article v-for="comment in post.commentEntries" :key="comment.id" class="community-comment-item">
                    <div class="community-comment-item__meta">
                      <strong>{{ comment.author }}</strong>
                      <span>{{ comment.time }}</span>
                    </div>
                    <p>{{ comment.content }}</p>
                    <button
                      v-if="comment.author === userName"
                      type="button"
                      class="community-comment-delete"
                      @click="removeComment(post.id, comment.id)"
                    >
                      删除
                    </button>
                  </article>
                </div>
                <p v-else class="community-comment-empty">还没有新评论，来做第一个留言的人。</p>
              </div>
            </article>
          </div>
        </section>
      </div>

      <aside class="community-news-sidebar">
        <section class="community-side-panel">
          <header>
            <h3>最近浏览</h3>
          </header>
          <div class="community-side-list">
            <button v-for="post in recentBrowsed" :key="post.id" type="button" class="community-side-row" @click="selectCategory(post.category)">
              <span>{{ post.title }}</span>
              <small>{{ post.time }}</small>
            </button>
          </div>
          <button type="button" class="community-clear-btn" @click="searchKeyword = ''">清除记录</button>
        </section>

        <section class="community-side-panel">
          <header>
            <h3>热门推荐</h3>
          </header>
          <div class="community-rank-list">
            <button v-for="(post, index) in hotRank" :key="post.id" type="button" class="community-rank-row" @click="selectCategory(post.category)">
              <span>{{ index + 1 }}</span>
              <strong>{{ post.title }}</strong>
              <small>{{ (post.likes + post.favorites + post.shares) }} 热度</small>
            </button>
          </div>
        </section>

        <section class="community-action-panel community-action-panel--contact">
          <strong>乡旅咨询</strong>
          <span>{{ communityStats.posts }} 条内容正在更新</span>
          <button type="button" class="ghost-btn" @click="selectCategory('路线分享')">查看路线分享</button>
        </section>

        <section class="community-action-panel community-action-panel--publish">
          <strong>发布分享</strong>
          <input v-model="newPostTitle" type="text" class="community-input" placeholder="标题：比如雨后古村路线" />
          <select v-model="newPostCategory" class="community-select" aria-label="选择帖子分类">
            <option v-for="item in categoryOptions.slice(1)" :key="item" :value="item">{{ item }}</option>
          </select>
          <textarea v-model="newPostContent" class="community-textarea" rows="4" placeholder="写清路线、时间或体验。"></textarea>

          <div class="community-image-upload">
            <label class="community-image-upload__btn">
              <span>+</span> 添加图片
              <input
                type="file"
                accept="image/*"
                multiple
                class="community-image-upload__input"
                @change="handleImageSelect"
              />
            </label>
            <span class="community-image-upload__hint">最多 {{ MAX_IMAGES }} 张，单张不超过 5MB</span>
          </div>

          <div v-if="newPostImages.length" class="community-image-preview">
            <div v-for="(img, idx) in newPostImages" :key="idx" class="community-image-preview__item">
              <img :src="img" alt="预览图片" />
              <button type="button" class="community-image-preview__remove" @click="removeImage(idx)">✕</button>
            </div>
          </div>

          <p :class="['community-notice', { 'community-notice--active': composerNotice }]">
            {{ composerNotice || `${userName}，分享一条真实体验。` }}
          </p>
          <button type="button" class="primary-btn" @click="submitPost">发布分享</button>
        </section>
      </aside>
    </section>
  </main>
</template>

<style scoped>
.community-news-shell {
  width: min(1240px, calc(100% - 32px));
  margin: 0 auto;
  padding: 28px 0 56px;
}

.community-search-panel,
.community-side-panel,
.community-action-panel,
.community-alert-card,
.community-news-item {
  border: 1px solid rgba(220, 210, 191, 0.78);
  border-radius: 24px;
  background: rgba(255, 253, 249, 0.9);
  box-shadow: 0 18px 38px rgba(77, 92, 58, 0.08);
}

.community-search-panel {
  display: grid;
  gap: 1rem;
  padding: 1.25rem;
  margin-bottom: 24px;
}

.community-search-row {
  display: grid;
  grid-template-columns: minmax(0, 1fr) 132px;
  gap: 12px;
}

.community-search-input {
  width: 100%;
  min-height: 54px;
  padding: 0 1.35rem;
  border: 1px solid var(--line);
  border-radius: 999px;
  background: rgba(241, 245, 231, 0.52);
  color: var(--title);
  outline: none;
  font: inherit;
}

.community-search-input:focus {
  border-color: rgba(95, 127, 75, 0.48);
  box-shadow: 0 0 0 4px rgba(95, 127, 75, 0.1);
}

.community-search-btn {
  min-height: 54px;
  border-radius: 999px;
}

.community-hot-searches {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 0.75rem;
  color: var(--text-soft);
}

.community-search-chip,
.community-filter-chip {
  min-height: 34px;
  padding: 0.38rem 0.82rem;
  border: 1px solid var(--line-soft);
  border-radius: 999px;
  background: rgba(229, 237, 216, 0.46);
  color: var(--primary-deep);
  font-weight: 700;
}

.community-search-chip--active,
.community-filter-chip--active,
.community-search-chip:hover,
.community-filter-chip:hover {
  border-color: rgba(95, 127, 75, 0.35);
  background: rgba(95, 127, 75, 0.12);
}

.community-news-layout {
  display: grid;
  grid-template-columns: minmax(0, 1fr) 360px;
  gap: 24px;
  align-items: start;
}

.community-news-main,
.community-news-sidebar,
.community-news-list,
.community-rank-list,
.community-side-list {
  display: grid;
  gap: 18px;
}

.community-news-sidebar {
  position: sticky;
  top: 22px;
}

.community-section-title {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 1rem;
  margin-bottom: 14px;
}

.community-section-title h2,
.community-side-panel h3,
.community-action-panel strong,
.community-alert-card h3,
.community-news-item h3 {
  color: var(--title);
  font-weight: 900;
}

.community-section-title h2 {
  font-size: 1.45rem;
}

.community-section-title span {
  color: var(--text-soft);
}

.community-alert-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 18px;
}

.community-alert-card {
  overflow: hidden;
  transition: transform 0.2s ease, box-shadow 0.2s ease;
}

.community-alert-card:hover,
.community-news-item:hover {
  transform: translateY(-2px);
  box-shadow: 0 22px 44px rgba(77, 92, 58, 0.11);
}

.community-alert-card__image {
  position: relative;
  height: 150px;
  overflow: hidden;
  background: rgba(241, 245, 231, 0.82);
}

.community-alert-card__image img,
.community-news-item__thumb img {
  width: 100%;
  height: 100%;
  display: block;
  object-fit: cover;
}

.community-alert-card__image span,
.community-news-item__thumb span {
  position: absolute;
  left: 12px;
  top: 12px;
  z-index: 1;
  min-height: 28px;
  padding: 0.34rem 0.7rem;
  border-radius: 999px;
  background: rgba(255, 253, 249, 0.92);
  color: var(--primary-deep);
  font-size: 0.82rem;
  font-weight: 800;
}

.community-alert-card__body {
  display: grid;
  gap: 0.7rem;
  padding: 1.05rem;
}

.community-alert-card h3 {
  font-size: 1.08rem;
  line-height: 1.38;
}

.community-alert-card p,
.community-news-item p,
.community-news-item__meta,
.community-side-row small,
.community-rank-row small,
.community-action-panel span,
.community-notice {
  color: var(--text-soft);
}

.community-alert-card__tag {
  width: fit-content;
  padding: 0.28rem 0.65rem;
  border-radius: 999px;
  background: rgba(217, 137, 91, 0.12);
  color: #9a5139;
  font-size: 0.82rem;
  font-weight: 800;
}

.community-alert-card--warm {
  border-color: rgba(217, 137, 91, 0.22);
}

.community-alert-card--sky {
  border-color: rgba(91, 142, 201, 0.22);
}

.community-alert-card--gold {
  border-color: rgba(232, 166, 80, 0.25);
}

.community-alert-card--berry {
  border-color: rgba(192, 112, 140, 0.22);
}

.community-section-title--feed {
  align-items: flex-start;
}

.community-filter-group {
  display: flex;
  flex-wrap: wrap;
  justify-content: flex-end;
  gap: 0.55rem;
}

.community-news-item {
  display: grid;
  grid-template-columns: 132px minmax(0, 1fr) auto;
  gap: 18px;
  align-items: center;
  min-height: 132px;
  padding: 1rem;
  border-left: 3px solid transparent;
  transition: transform 0.2s ease, box-shadow 0.2s ease, border-color 0.2s ease;
}

.community-news-item--warm {
  border-left-color: rgba(217, 137, 91, 0.35);
}

.community-news-item--sky {
  border-left-color: rgba(91, 142, 201, 0.35);
}

.community-news-item--gold {
  border-left-color: rgba(232, 166, 80, 0.4);
}

.community-news-item--berry {
  border-left-color: rgba(192, 112, 140, 0.35);
}

.community-news-item__thumb {
  position: relative;
  overflow: hidden;
  height: 96px;
  border-radius: 18px;
  background: rgba(241, 245, 231, 0.86);
}

.community-news-item__content {
  min-width: 0;
}

.community-news-item__meta {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 0.5rem;
  font-size: 0.9rem;
}

.community-news-item__meta strong {
  color: var(--title);
}

.community-news-item__meta i {
  width: 4px;
  height: 4px;
  border-radius: 50%;
  background: var(--line);
}

.community-news-item h3 {
  margin-top: 0.35rem;
  font-size: 1.14rem;
  line-height: 1.35;
}

.community-news-item p {
  margin-top: 0.35rem;
  line-height: 1.65;
}

.community-news-item__tags {
  display: flex;
  flex-wrap: wrap;
  gap: 0.45rem;
  margin-top: 0.65rem;
}

.community-news-item__tags span {
  color: var(--text-soft);
  font-size: 0.86rem;
}

.community-news-item__actions {
  display: flex;
  align-items: center;
  gap: 0.7rem;
  color: var(--text-soft);
}

.community-icon-action {
  display: inline-flex;
  align-items: center;
  gap: 0.34rem;
  min-height: 36px;
  padding: 0.4rem 0.55rem;
  border-radius: 999px;
  color: var(--text-soft);
  font-weight: 700;
}

.community-icon-action span {
  color: var(--primary-deep);
  transition: color 0.2s ease, transform 0.2s ease;
}

.community-icon-action--like span {
  color: #e07080;
}

.community-icon-action--like:hover {
  background: rgba(224, 112, 128, 0.1);
  color: #e07080;
}

.community-icon-action--like.community-icon-action--active {
  background: rgba(224, 112, 128, 0.14);
  color: #d44a5e;
}

.community-icon-action--like.community-icon-action--active span {
  color: #d44a5e;
}

.community-icon-action--comment span {
  color: #5b8ec9;
}

.community-icon-action--comment:hover {
  background: rgba(91, 142, 201, 0.1);
  color: #5b8ec9;
}

.community-icon-action--comment.community-icon-action--active {
  background: rgba(91, 142, 201, 0.14);
  color: #3d72b0;
}

.community-icon-action--comment.community-icon-action--active span {
  color: #3d72b0;
}

.community-icon-action--share span {
  color: #e8a650;
}

.community-icon-action--share:hover {
  background: rgba(232, 166, 80, 0.1);
  color: #e8a650;
}

.community-icon-action--share.community-icon-action--active {
  background: rgba(232, 166, 80, 0.14);
  color: #c88530;
}

.community-icon-action--share.community-icon-action--active span {
  color: #c88530;
}

.community-icon-action--active,
.community-icon-action:hover {
  background: rgba(229, 237, 216, 0.72);
  color: var(--primary-deep);
}

.community-comment-panel {
  grid-column: 1 / -1;
  display: grid;
  gap: 0.9rem;
  padding-top: 0.9rem;
  border-top: 1px solid var(--line-soft);
}

.community-comment-composer {
  display: grid;
  gap: 0.75rem;
}

.community-comment-textarea {
  width: 100%;
  min-height: 88px;
  padding: 0.85rem 1rem;
  border: 1px solid var(--line);
  border-radius: 16px;
  outline: none;
  background: rgba(255, 253, 249, 0.96);
  color: var(--title);
  font: inherit;
  resize: vertical;
}

.community-comment-textarea:focus {
  border-color: rgba(91, 142, 201, 0.5);
  box-shadow: 0 0 0 4px rgba(91, 142, 201, 0.08);
}

.community-comment-list {
  display: grid;
  gap: 0.75rem;
}

.community-comment-item {
  display: grid;
  gap: 0.45rem;
  padding: 0.9rem 1rem;
  border: 1px solid rgba(220, 210, 191, 0.72);
  border-left: 3px solid #5b8ec9;
  border-radius: 0 18px 18px 0;
  background: rgba(241, 245, 231, 0.36);
  transition: border-color 0.2s ease;
}

.community-comment-item:nth-child(2n) {
  border-left-color: #e8a650;
}

.community-comment-item:nth-child(3n) {
  border-left-color: #e07080;
}

.community-comment-item__meta {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 0.75rem;
}

.community-comment-item__meta strong {
  color: var(--title);
}

.community-comment-item__meta span,
.community-comment-item p,
.community-comment-empty {
  color: var(--text-soft);
}

.community-comment-item p {
  margin: 0;
  line-height: 1.6;
}

.community-comment-delete {
  justify-self: start;
  min-height: 32px;
  padding: 0.2rem 0.55rem;
  border-radius: 999px;
  color: var(--text-soft);
  background: rgba(255, 253, 249, 0.82);
}
.community-side-panel,
.community-action-panel {
  padding: 1.25rem;
}

.community-side-panel header {
  padding-bottom: 0.9rem;
  border-bottom: 1px solid var(--line-soft);
}

.community-side-panel h3 {
  font-size: 1.08rem;
}

.community-side-list,
.community-rank-list {
  margin-top: 0.9rem;
}

.community-side-row,
.community-rank-row {
  width: 100%;
  display: grid;
  grid-template-columns: minmax(0, 1fr) auto;
  gap: 1rem;
  align-items: center;
  min-height: 44px;
  border-bottom: 1px solid var(--line-soft);
  color: var(--title);
  text-align: left;
}

.community-side-row span,
.community-rank-row strong {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.community-clear-btn {
  width: 100%;
  min-height: 42px;
  margin-top: 1rem;
  border: 1px solid var(--line-soft);
  border-radius: 999px;
  color: var(--text-soft);
}

.community-rank-row {
  grid-template-columns: 30px minmax(0, 1fr) auto;
}

.community-rank-row > span {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 24px;
  height: 24px;
  border-radius: 50%;
  background: rgba(229, 237, 216, 0.9);
  color: var(--primary-deep);
  font-size: 0.82rem;
  font-weight: 900;
}

.community-rank-row:first-child > span {
  background: rgba(224, 112, 128, 0.18);
  color: #d44a5e;
}

.community-rank-row:nth-child(2) > span {
  background: rgba(232, 166, 80, 0.18);
  color: #c88530;
}

.community-rank-row:nth-child(3) > span {
  background: rgba(91, 142, 201, 0.18);
  color: #3d72b0;
}

.community-action-panel {
  display: grid;
  gap: 0.9rem;
  text-align: center;
}

.community-action-panel--contact {
  border-color: rgba(122, 166, 173, 0.35);
  background: linear-gradient(180deg, rgba(236, 246, 247, 0.95), rgba(255, 253, 249, 0.92));
}

.community-action-panel--publish {
  border-color: rgba(217, 137, 91, 0.28);
  background: linear-gradient(180deg, rgba(255, 247, 241, 0.94), rgba(255, 253, 249, 0.92));
  text-align: left;
}

.community-input,
.community-select,
.community-textarea {
  width: 100%;
  border: 1px solid var(--line);
  border-radius: 16px;
  outline: none;
  background: rgba(255, 253, 249, 0.96);
  font: inherit;
}

.community-input,
.community-select {
  min-height: 46px;
  padding: 0 0.9rem;
}

.community-textarea {
  min-height: 112px;
  padding: 0.9rem;
  resize: vertical;
}

.community-input:focus,
.community-select:focus,
.community-textarea:focus {
  border-color: rgba(95, 127, 75, 0.48);
  box-shadow: 0 0 0 4px rgba(95, 127, 75, 0.1);
}

.community-notice--active {
  color: var(--primary-deep);
}

.community-image-upload {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  flex-wrap: wrap;
}

.community-image-upload__btn {
  display: inline-flex;
  align-items: center;
  gap: 0.35rem;
  min-height: 40px;
  padding: 0.45rem 0.9rem;
  border: 1px dashed rgba(95, 127, 75, 0.42);
  border-radius: 999px;
  color: var(--primary-deep);
  font-weight: 700;
  cursor: pointer;
  transition: background 0.2s ease, border-color 0.2s ease;
}

.community-image-upload__btn:hover {
  background: rgba(95, 127, 75, 0.08);
  border-color: rgba(95, 127, 75, 0.6);
}

.community-image-upload__btn span {
  font-size: 1.1rem;
  line-height: 1;
}

.community-image-upload__input {
  display: none;
}

.community-image-upload__hint {
  color: var(--text-soft);
  font-size: 0.82rem;
}

.community-image-preview {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(72px, 1fr));
  gap: 0.6rem;
  padding: 0.6rem;
  border: 1px solid var(--line-soft);
  border-radius: 16px;
  background: rgba(241, 245, 231, 0.42);
}

.community-image-preview__item {
  position: relative;
  aspect-ratio: 1;
  border-radius: 12px;
  overflow: hidden;
  background: rgba(229, 237, 216, 0.6);
}

.community-image-preview__item img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  display: block;
}

.community-image-preview__remove {
  position: absolute;
  top: 3px;
  right: 3px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 22px;
  height: 22px;
  border-radius: 50%;
  background: rgba(0, 0, 0, 0.55);
  color: #fff;
  font-size: 0.72rem;
  line-height: 1;
  cursor: pointer;
  transition: background 0.2s ease;
}

.community-image-preview__remove:hover {
  background: rgba(224, 112, 128, 0.85);
}

.community-news-item__images {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(72px, 1fr));
  gap: 0.55rem;
  margin-top: 0.7rem;
  position: relative;
}

.community-news-item__images img {
  width: 100%;
  aspect-ratio: 1;
  object-fit: cover;
  border-radius: 12px;
  border: 1px solid var(--line-soft);
  background: rgba(241, 245, 231, 0.6);
  display: block;
}

.community-news-item__images-more {
  position: absolute;
  bottom: 4px;
  right: 4px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-width: 36px;
  height: 28px;
  padding: 0 0.5rem;
  border-radius: 999px;
  background: rgba(0, 0, 0, 0.6);
  color: #fff;
  font-size: 0.78rem;
  font-weight: 800;
}

@media (max-width: 1100px) {
  .community-news-layout {
    grid-template-columns: 1fr;
  }

  .community-news-sidebar {
    position: static;
  }
}

@media (max-width: 860px) {
  .community-alert-grid,
  .community-news-item {
    grid-template-columns: 1fr;
  }

  .community-news-item__thumb {
    height: 180px;
  }

  .community-news-item__actions {
    justify-content: flex-start;
  }

  .community-section-title--feed {
    display: grid;
  }

  .community-filter-group {
    justify-content: flex-start;
  }
}

@media (max-width: 640px) {
  .community-news-shell {
    width: min(100% - 24px, 1240px);
  }

  .community-search-row,
  .community-side-row,
  .community-rank-row {
    grid-template-columns: 1fr;
  }

  .community-search-btn,
  .community-filter-chip,
  .community-action-panel .primary-btn,
  .community-action-panel .ghost-btn {
    width: 100%;
  }
}
</style>