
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
  cover: post.cover || categoryCoverMap[post.category] || scenicImages[index % scenicImages.length],
  tone: post.tone || categoryToneMap[post.category] || ['warm', 'sky', 'gold'][index % 3],
  tags: Array.isArray(post.tags) && post.tags.length ? post.tags : ['乡野分享'],
  excerpt: post.excerpt || post.content || '',
  likes: Number(post.likes || 0),
  favorites: Number(post.favorites || 0),
  shares: Number(post.shares || 0),
  comments: Number(post.comments || 0),
  liked: Boolean(post.liked),
  favorited: Boolean(post.favorited),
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
const newPostTitle = ref('')
const newPostContent = ref('')
const newPostCategory = ref('乡村趣事')
const composerNotice = ref('')
const sharePulseId = ref(null)

const userName = computed(() => routerUser.account || '游客用户')
const featuredPost = computed(() => posts.value.find((post) => post.featured) || posts.value[0])
const filteredPosts = computed(() => {
  if (activeCategory.value === '全部') return posts.value
  return posts.value.filter((post) => post.category === activeCategory.value)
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
  target.likes += target.liked ? 1 : -1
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
const sharePost = (postId) => {
  const target = posts.value.find((post) => post.id === postId)
  if (!target) return
  target.shares += 1
  sharePulseId.value = postId
  composerNotice.value = `已分享：${target.title.slice(0, 12)}...`
  window.setTimeout(() => {
    if (sharePulseId.value === postId) {
      sharePulseId.value = null
    }
  }, 1400)
  persistPosts()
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
      likes: 0,
      favorites: 0,
      shares: 0,
      comments: 0,
      liked: false,
      favorited: false,
      time: '刚刚',
      featured: false,
      tags: [category, '用户分享'],
      cover: categoryCoverMap[category],
      tone: categoryToneMap[category],
    }),
  )

  newPostTitle.value = ''
  newPostContent.value = ''
  newPostCategory.value = '乡村趣事'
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
  <main class="community-shell">
    <AppHeader @logout="logout" />

    <section class="community-hero">
      <div class="community-hero__copy community-surface">
        <span class="community-eyebrow">乡野社区</span>
        <h2>有图 有路书 有真实体验</h2>
        <p>先看内容，再决定去哪。</p>

        <div class="community-hero__actions">
          <button type="button" class="primary-btn" @click="selectCategory('全部')">看最新内容</button>
          <button type="button" class="ghost-btn ghost-btn--soft" @click="selectCategory('路线分享')">先看路线</button>
        </div>

        <div class="community-mini-grid">
          <article v-for="item in quickBoards" :key="item.title" class="community-mini-card" :class="`community-mini-card--${item.tone}`">
            <span>{{ item.title }}</span>
            <strong>{{ item.value }}</strong>
            <small>{{ item.note }}</small>
          </article>
        </div>
      </div>

      <div class="community-hero__stage community-surface">
        <div class="community-stage__halo community-stage__halo--warm"></div>
        <div class="community-stage__halo community-stage__halo--sky"></div>
        <article v-if="featuredPost" class="community-stage__spotlight" :class="`community-stage__spotlight--${featuredPost.tone}`">
          <img :src="featuredPost.cover" :alt="featuredPost.title" loading="lazy" />
          <div class="community-stage__spotlight-info">
            <span>今日看点</span>
            <strong>{{ featuredPost.title }}</strong>
            <small>{{ featuredPost.location }} · {{ featuredPost.likes }} 赞</small>
          </div>
        </article>

        <div class="community-stage__stack">
          <article v-for="card in recommendBoards" :key="card.id" class="community-stage__tile" :class="`community-stage__tile--${card.tone}`">
            <img :src="card.image" :alt="card.title" loading="lazy" />
            <div>
              <strong>{{ card.title }}</strong>
              <span>{{ card.note }}</span>
            </div>
          </article>
        </div>
      </div>
    </section>

    <section class="community-layout">
      <div class="community-main">
        <section class="community-composer community-surface">
          <div class="community-section-head">
            <div>
              <span class="community-section-kicker">发帖入口</span>
              <h3>发一条新分享</h3>
            </div>
            <span class="community-inline-tip">{{ userName }}</span>
          </div>

          <div class="community-composer__row">
            <input v-model="newPostTitle" type="text" class="community-input" placeholder="比如：雨后古村更适合慢慢逛" />
            <select v-model="newPostCategory" class="community-select" aria-label="选择帖子分类">
              <option v-for="item in categoryOptions.slice(1)" :key="item" :value="item">{{ item }}</option>
            </select>
          </div>

          <textarea v-model="newPostContent" class="community-textarea" rows="4" placeholder="说重点，写清路线、时间或体验就行。"></textarea>

          <div class="community-composer__footer">
            <p :class="['community-notice', { 'community-notice--active': composerNotice }]">
              {{ composerNotice || '发布后会自动带封面并进入顶部内容流。' }}
            </p>
            <button type="button" class="primary-btn" @click="submitPost">发布分享</button>
          </div>
        </section>

        <section class="community-feed community-surface">
          <div class="community-feed__toolbar">
            <div class="community-section-head">
              <div>
                <span class="community-section-kicker">推荐区</span>
                <h3>社区内容流</h3>
              </div>
              <span class="community-inline-tip">{{ filteredPosts.length }} 条内容</span>
            </div>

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

          <div class="community-feed__list">
            <article
              v-for="post in filteredPosts"
              :key="post.id"
              class="community-post-card"
              :class="`community-post-card--${post.tone}`"
            >
              <div class="community-post-card__cover">
                <img :src="post.cover" :alt="post.title" loading="lazy" />
                <span class="community-post-card__tone">{{ toneLabelMap[post.tone] }}</span>
              </div>

              <div class="community-post-card__body">
                <header class="community-post-card__header">
                  <div>
                    <div class="community-post-card__meta">
                      <strong>{{ post.author }}</strong>
                      <span>{{ post.role }}</span>
                      <i></i>
                      <span>{{ post.time }}</span>
                    </div>
                    <h4>{{ post.title }}</h4>
                  </div>
                  <button type="button" class="community-post-card__badge">{{ post.category }}</button>
                </header>

                <p class="community-post-card__excerpt">{{ post.excerpt }}</p>

                <div class="community-post-card__tags">
                  <span v-for="tag in post.tags" :key="tag"># {{ tag }}</span>
                </div>

                <footer class="community-post-card__footer">
                  <div class="community-post-card__info">
                    <span>{{ post.location }}</span>
                    <span>{{ post.comments }} 条讨论</span>
                  </div>

                  <div class="community-post-card__actions">
                    <button
                      type="button"
                      class="community-action-btn community-action-btn--like"
                      :class="{ 'community-action-btn--active': post.liked }"
                      :aria-pressed="post.liked"
                      @click="toggleLike(post.id)"
                    >
                      <span class="community-action-btn__icon">赞</span>
                      <span>{{ post.liked ? '已赞' : '点赞' }}</span>
                      <strong>{{ post.likes }}</strong>
                    </button>

                    <button
                      type="button"
                      class="community-action-btn community-action-btn--favorite"
                      :class="{ 'community-action-btn--active': post.favorited }"
                      :aria-pressed="post.favorited"
                      @click="toggleFavorite(post.id)"
                    >
                      <span class="community-action-btn__icon">藏</span>
                      <span>{{ post.favorited ? '已藏' : '收藏' }}</span>
                      <strong>{{ post.favorites }}</strong>
                    </button>

                    <button
                      type="button"
                      class="community-action-btn community-action-btn--share"
                      :class="{ 'community-action-btn--shared': sharePulseId === post.id }"
                      @click="sharePost(post.id)"
                    >
                      <span class="community-action-btn__icon">转</span>
                      <span>{{ sharePulseId === post.id ? '已分享' : '分享' }}</span>
                      <strong>{{ post.shares }}</strong>
                    </button>
                  </div>
                </footer>
              </div>
            </article>
          </div>
        </section>
      </div>

      <aside class="community-sidebar">
        <section v-if="featuredPost" class="community-side-card community-side-card--feature" :class="`community-side-card--${featuredPost.tone}`">
          <div class="community-section-head community-section-head--side">
            <div>
              <span class="community-section-kicker">热门区</span>
              <h3>今日热帖</h3>
            </div>
          </div>
          <img class="community-side-card__image" :src="featuredPost.cover" :alt="featuredPost.title" loading="lazy" />
          <h4>{{ featuredPost.title }}</h4>
          <div class="community-side-card__meta">
            <span>{{ featuredPost.location }}</span>
            <span>{{ featuredPost.comments }} 讨论</span>
          </div>
        </section>

        <section class="community-side-card">
          <div class="community-section-head community-section-head--side">
            <div>
              <span class="community-section-kicker">热门话题</span>
              <h3>大家在聊</h3>
            </div>
          </div>
          <div class="community-topic-list">
            <button v-for="topic in hotTopics" :key="topic.label" type="button" class="community-topic-item" @click="selectCategory('全部')">
              <span># {{ topic.label }}</span>
              <strong>{{ topic.count }}</strong>
            </button>
          </div>
        </section>

        <section class="community-side-card">
          <div class="community-section-head community-section-head--side">
            <div>
              <span class="community-section-kicker">推荐区</span>
              <h3>收藏较高</h3>
            </div>
          </div>
          <div class="community-recommend-list">
            <article v-for="post in recommendedPosts" :key="post.id" class="community-recommend-item">
              <img :src="post.cover" :alt="post.title" loading="lazy" />
              <div>
                <strong>{{ post.title }}</strong>
                <span>{{ post.favorites }} 人收藏</span>
              </div>
            </article>
          </div>
        </section>
      </aside>
    </section>
  </main>
</template>

<style scoped>
.community-shell {
  width: min(1180px, calc(100% - 32px));
  margin: 0 auto;
  padding: 28px 0 56px;
}

.community-eyebrow,
.community-section-kicker,
.community-inline-tip,
.community-stage__spotlight-info span,
.community-mini-card span,
.community-stage__tile span,
.community-side-card__meta,
.community-post-card__meta span,
.community-post-card__info,
.community-post-card__excerpt,
.community-notice,
.community-topic-item span,
.community-recommend-item span {
  color: var(--text-soft);
}

.community-hero,
.community-layout,
.community-mini-grid,
.community-composer__row,
.community-feed__toolbar,
.community-feed__list,
.community-topic-list,
.community-recommend-list,
.community-post-card__tags,
.community-post-card__actions {
  display: grid;
}

.community-hero {
  grid-template-columns: minmax(0, 1.02fr) minmax(340px, 0.98fr);
  gap: 18px;
  margin-bottom: 18px;
}

.community-layout {
  grid-template-columns: minmax(0, 1.06fr) 320px;
  gap: 18px;
  align-items: start;
}

.community-main,
.community-sidebar {
  display: grid;
  gap: 18px;
}

.community-sidebar {
  position: sticky;
  top: 20px;
}

.community-surface,
.community-side-card {
  position: relative;
  overflow: hidden;
  border: 1px solid rgba(220, 210, 191, 0.88);
  border-radius: 28px;
  background: rgba(255, 252, 247, 0.92);
  box-shadow: var(--shadow);
}
.community-surface::before,
.community-side-card::before {
  content: '';
  position: absolute;
  inset: auto -50px -70px auto;
  width: 180px;
  height: 180px;
  border-radius: 50%;
  background: radial-gradient(circle, rgba(122, 166, 173, 0.16), transparent 70%);
  pointer-events: none;
}

.community-hero__copy,
.community-hero__stage,
.community-composer,
.community-feed,
.community-side-card {
  padding: 1.45rem 1.5rem;
}

.community-hero__copy {
  background:
    radial-gradient(circle at top left, rgba(217, 137, 91, 0.16), transparent 24%),
    linear-gradient(180deg, rgba(255, 252, 247, 0.98) 0%, rgba(242, 244, 233, 0.95) 100%);
}

.community-eyebrow {
  display: inline-flex;
  width: fit-content;
  min-height: 36px;
  padding: 0.45rem 0.85rem;
  border-radius: 999px;
  border: 1px solid rgba(220, 210, 191, 0.9);
  background: rgba(255, 253, 249, 0.86);
}

.community-hero__copy h2 {
  max-width: 8ch;
  margin-top: 0.9rem;
  color: var(--title);
  font-size: clamp(2.6rem, 4.7vw, 4.3rem);
  line-height: 0.98;
}

.community-hero__copy p {
  margin-top: 0.9rem;
  font-size: 1.02rem;
  color: var(--text-soft);
}

.community-hero__actions {
  display: flex;
  flex-wrap: wrap;
  gap: 0.8rem;
  margin-top: 1.35rem;
}

.ghost-btn--soft {
  border-color: rgba(122, 166, 173, 0.32);
  background: rgba(122, 166, 173, 0.08);
}

.community-mini-grid {
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 12px;
  margin-top: 1.35rem;
}

.community-mini-card {
  display: grid;
  gap: 0.25rem;
  min-height: 98px;
  padding: 1rem;
  border: 1px solid var(--line-soft);
  border-radius: 20px;
  background: rgba(255, 253, 249, 0.82);
}

.community-mini-card strong,
.community-stage__tile strong,
.community-stage__spotlight-info strong,
.community-post-card h4,
.community-section-head h3,
.community-side-card h4,
.community-topic-item strong,
.community-recommend-item strong {
  color: var(--title);
}

.community-mini-card strong {
  font-size: 1.45rem;
  line-height: 1;
}

.community-mini-card small {
  color: var(--text-soft);
  font-size: 0.84rem;
}

.community-mini-card--warm {
  background: linear-gradient(180deg, rgba(255, 247, 241, 0.94), rgba(255, 253, 249, 0.82));
}

.community-mini-card--sky {
  background: linear-gradient(180deg, rgba(237, 246, 247, 0.95), rgba(255, 253, 249, 0.82));
}

.community-mini-card--gold {
  background: linear-gradient(180deg, rgba(248, 242, 226, 0.95), rgba(255, 253, 249, 0.82));
}

.community-hero__stage {
  display: grid;
  gap: 14px;
  min-height: 430px;
  background:
    radial-gradient(circle at right top, rgba(122, 166, 173, 0.16), transparent 24%),
    radial-gradient(circle at left bottom, rgba(183, 109, 116, 0.14), transparent 26%),
    linear-gradient(180deg, rgba(255, 252, 247, 0.98) 0%, rgba(244, 237, 228, 0.94) 100%);
}

.community-stage__halo {
  position: absolute;
  border-radius: 50%;
  filter: blur(10px);
}

.community-stage__halo--warm {
  top: 18px;
  right: 30px;
  width: 120px;
  height: 120px;
  background: rgba(217, 137, 91, 0.14);
}

.community-stage__halo--sky {
  left: 24px;
  bottom: 44px;
  width: 150px;
  height: 150px;
  background: rgba(122, 166, 173, 0.14);
}

.community-stage__spotlight {
  position: relative;
  z-index: 1;
  overflow: hidden;
  display: grid;
  grid-template-columns: 1.08fr 0.92fr;
  min-height: 236px;
  border: 1px solid rgba(220, 210, 191, 0.82);
  border-radius: 24px;
  background: rgba(255, 253, 249, 0.86);
}

.community-stage__spotlight img,
.community-stage__tile img,
.community-post-card__cover img,
.community-side-card__image,
.community-recommend-item img {
  width: 100%;
  height: 100%;
  display: block;
  object-fit: cover;
}

.community-stage__spotlight-info {
  display: grid;
  gap: 0.45rem;
  align-content: end;
  padding: 1rem;
}

.community-stage__spotlight-info strong {
  font-size: 1.45rem;
  line-height: 1.25;
}

.community-stage__stack {
  position: relative;
  z-index: 1;
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 12px;
}

.community-stage__tile {
  overflow: hidden;
  border: 1px solid rgba(220, 210, 191, 0.82);
  border-radius: 20px;
  background: rgba(255, 253, 249, 0.84);
}

.community-stage__tile img {
  height: 132px;
}

.community-stage__tile div {
  display: grid;
  gap: 0.25rem;
  padding: 0.9rem;
}

.community-stage__tile strong {
  font-size: 1rem;
}

.community-section-head {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 1rem;
}

.community-section-head--side {
  align-items: center;
}

.community-section-kicker {
  font-size: 0.82rem;
  letter-spacing: 0.08em;
}

.community-section-head h3 {
  margin-top: 0.2rem;
  font-size: 1.34rem;
}
.community-inline-tip {
  display: inline-flex;
  align-items: center;
  min-height: 36px;
  padding: 0.4rem 0.8rem;
  border-radius: 999px;
  background: rgba(255, 253, 249, 0.86);
  border: 1px solid var(--line-soft);
}

.community-composer__row {
  grid-template-columns: minmax(0, 1fr) 180px;
  gap: 12px;
  margin-top: 1rem;
}

.community-input,
.community-select,
.community-textarea {
  width: 100%;
  border: 1px solid var(--line);
  border-radius: 16px;
  outline: none;
  background: rgba(255, 253, 249, 0.96);
  transition: border-color 0.2s ease, box-shadow 0.2s ease, transform 0.2s ease;
}

.community-input,
.community-select {
  min-height: 52px;
  padding: 0 1rem;
}

.community-textarea {
  margin-top: 0.9rem;
  min-height: 132px;
  padding: 1rem;
  resize: vertical;
}

.community-input:focus,
.community-select:focus,
.community-textarea:focus {
  border-color: rgba(122, 166, 173, 0.64);
  box-shadow: 0 0 0 4px rgba(122, 166, 173, 0.14);
}

.community-composer__footer {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  margin-top: 1rem;
}

.community-notice--active {
  color: var(--primary-deep);
}

.community-feed__toolbar {
  gap: 0.95rem;
}

.community-filter-group {
  grid-template-columns: repeat(5, max-content);
  gap: 0.7rem;
  align-items: start;
}

.community-filter-chip {
  min-height: 40px;
  padding: 0.55rem 0.95rem;
  border: 1px solid var(--line-soft);
  border-radius: 999px;
  background: rgba(255, 253, 249, 0.82);
  color: var(--text-soft);
  transition: transform 0.2s ease, background-color 0.2s ease, border-color 0.2s ease, color 0.2s ease;
}

.community-filter-chip:hover,
.community-filter-chip--active {
  transform: translateY(-1px);
  border-color: rgba(122, 166, 173, 0.44);
  background: rgba(122, 166, 173, 0.12);
  color: #426b70;
}

.community-feed__list {
  gap: 16px;
  margin-top: 1.1rem;
}

.community-post-card {
  display: grid;
  grid-template-columns: 260px minmax(0, 1fr);
  gap: 18px;
  padding: 1.15rem;
  border: 1px solid var(--line-soft);
  border-radius: 24px;
  background: rgba(255, 253, 249, 0.84);
  transition: transform 0.2s ease, box-shadow 0.2s ease, border-color 0.2s ease;
}

.community-post-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 18px 36px rgba(77, 92, 58, 0.08);
}

.community-post-card--warm {
  border-color: rgba(217, 137, 91, 0.24);
}

.community-post-card--sky {
  border-color: rgba(122, 166, 173, 0.24);
}

.community-post-card--gold {
  border-color: rgba(191, 154, 73, 0.24);
}

.community-post-card--berry {
  border-color: rgba(183, 109, 116, 0.24);
}

.community-post-card__cover {
  position: relative;
  overflow: hidden;
  min-height: 208px;
  border-radius: 20px;
  background: rgba(241, 245, 231, 0.86);
}

.community-post-card__cover::after {
  content: '';
  position: absolute;
  inset: 0;
  background: linear-gradient(180deg, rgba(20, 30, 24, 0.04) 0%, rgba(20, 30, 24, 0.28) 100%);
}

.community-post-card__tone {
  position: absolute;
  left: 12px;
  top: 12px;
  z-index: 1;
  min-height: 32px;
  padding: 0.4rem 0.75rem;
  border-radius: 999px;
  background: rgba(255, 253, 249, 0.9);
  color: var(--primary-deep);
}

.community-post-card__body {
  display: grid;
  align-content: space-between;
}

.community-post-card__header,
.community-post-card__meta,
.community-post-card__footer,
.community-post-card__info {
  display: flex;
}

.community-post-card__header,
.community-post-card__footer {
  align-items: flex-start;
  justify-content: space-between;
  gap: 1rem;
}

.community-post-card__meta {
  align-items: center;
  flex-wrap: wrap;
  gap: 0.5rem;
  font-size: 0.92rem;
}

.community-post-card__meta strong {
  color: var(--title);
}

.community-post-card__meta i {
  width: 4px;
  height: 4px;
  border-radius: 50%;
  background: var(--line);
}

.community-post-card h4 {
  margin-top: 0.42rem;
  font-size: 1.4rem;
  line-height: 1.26;
}
.community-post-card__badge {
  flex: 0 0 auto;
  min-height: 38px;
  padding: 0.45rem 0.82rem;
  border: 1px solid rgba(220, 210, 191, 0.84);
  border-radius: 999px;
  background: rgba(229, 237, 216, 0.7);
  color: var(--primary-deep);
}

.community-post-card__excerpt {
  margin-top: 0.9rem;
}

.community-post-card__tags {
  grid-template-columns: repeat(auto-fit, minmax(110px, max-content));
  gap: 0.65rem;
  margin-top: 1rem;
}

.community-post-card__tags span {
  min-height: 34px;
  padding: 0.36rem 0.7rem;
  border-radius: 999px;
  background: rgba(255, 247, 240, 0.94);
  color: var(--text-soft);
  font-size: 0.88rem;
}

.community-post-card__footer {
  margin-top: 1rem;
  padding-top: 1rem;
  border-top: 1px solid var(--line-soft);
}

.community-post-card__info {
  flex-wrap: wrap;
  gap: 0.75rem;
}

.community-post-card__actions {
  grid-template-columns: repeat(3, max-content);
  gap: 0.75rem;
}

.community-action-btn {
  display: inline-flex;
  align-items: center;
  gap: 0.55rem;
  min-height: 44px;
  padding: 0.58rem 0.92rem;
  border: 1px solid var(--line-soft);
  border-radius: 14px;
  background: rgba(255, 253, 249, 0.94);
  color: var(--text-soft);
  transition: transform 0.2s ease, border-color 0.2s ease, background-color 0.2s ease, color 0.2s ease, box-shadow 0.2s ease;
}

.community-action-btn:hover {
  transform: translateY(-1px);
}

.community-action-btn strong {
  color: inherit;
  font-size: 0.92rem;
}

.community-action-btn__icon {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 24px;
  height: 24px;
  border-radius: 50%;
  background: rgba(229, 237, 216, 0.82);
  color: var(--primary-deep);
  font-size: 0.82rem;
  font-weight: 700;
}

.community-action-btn--like.community-action-btn--active {
  color: #9a5139;
  border-color: rgba(217, 137, 91, 0.4);
  background: rgba(217, 137, 91, 0.14);
  box-shadow: inset 0 0 0 1px rgba(217, 137, 91, 0.14);
}

.community-action-btn--like.community-action-btn--active .community-action-btn__icon {
  background: rgba(217, 137, 91, 0.24);
  color: #9a5139;
}

.community-action-btn--favorite.community-action-btn--active {
  color: #876a1f;
  border-color: rgba(191, 154, 73, 0.4);
  background: rgba(191, 154, 73, 0.14);
  box-shadow: inset 0 0 0 1px rgba(191, 154, 73, 0.14);
}

.community-action-btn--favorite.community-action-btn--active .community-action-btn__icon {
  background: rgba(191, 154, 73, 0.24);
  color: #876a1f;
}

.community-action-btn--share:hover,
.community-action-btn--shared {
  color: #426b70;
  border-color: rgba(122, 166, 173, 0.4);
  background: rgba(122, 166, 173, 0.12);
}

.community-action-btn--share:hover .community-action-btn__icon,
.community-action-btn--shared .community-action-btn__icon {
  background: rgba(122, 166, 173, 0.22);
  color: #426b70;
}

.community-side-card--feature {
  background: linear-gradient(180deg, rgba(255, 252, 247, 0.98) 0%, rgba(245, 237, 228, 0.94) 100%);
}

.community-side-card--sky {
  background: linear-gradient(180deg, rgba(255, 252, 247, 0.98) 0%, rgba(230, 240, 241, 0.96) 100%);
}

.community-side-card--gold {
  background: linear-gradient(180deg, rgba(255, 252, 247, 0.98) 0%, rgba(246, 239, 220, 0.96) 100%);
}

.community-side-card__image {
  height: 180px;
  margin-top: 1rem;
  border-radius: 18px;
}

.community-side-card h4 {
  margin-top: 1rem;
  font-size: 1.3rem;
  line-height: 1.3;
}

.community-side-card__meta {
  display: flex;
  justify-content: space-between;
  gap: 1rem;
  margin-top: 0.8rem;
}

.community-topic-list,
.community-recommend-list {
  gap: 0.8rem;
  margin-top: 1rem;
}

.community-topic-item,
.community-recommend-item {
  border: 1px solid var(--line-soft);
  border-radius: 16px;
  background: rgba(255, 253, 249, 0.84);
}

.community-topic-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 1rem;
  min-height: 48px;
  padding: 0.82rem 0.95rem;
  text-align: left;
  transition: transform 0.2s ease, border-color 0.2s ease, background-color 0.2s ease;
}

.community-topic-item:hover {
  transform: translateY(-1px);
  border-color: rgba(217, 137, 91, 0.3);
  background: rgba(255, 245, 238, 0.92);
}
.community-recommend-item {
  display: grid;
  grid-template-columns: 88px minmax(0, 1fr);
  gap: 12px;
  overflow: hidden;
}

.community-recommend-item img {
  height: 88px;
}

.community-recommend-item div {
  display: grid;
  align-content: center;
  gap: 0.35rem;
  padding: 0.8rem 0.85rem 0.8rem 0;
}

.community-recommend-item strong {
  line-height: 1.35;
}

@media (max-width: 1100px) {
  .community-hero,
  .community-layout {
    grid-template-columns: 1fr;
  }

  .community-sidebar {
    position: static;
  }
}

@media (max-width: 960px) {
  .community-mini-grid,
  .community-stage__stack,
  .community-composer__row,
  .community-post-card,
  .community-post-card__footer,
  .community-section-head,
  .community-composer__footer,
  .community-side-card__meta {
    grid-template-columns: 1fr;
  }

  .community-mini-grid,
  .community-stage__stack {
    display: grid;
  }

  .community-post-card {
    grid-template-columns: 1fr;
  }

  .community-post-card__cover {
    min-height: 220px;
  }

  .community-section-head,
  .community-composer__footer {
    display: grid;
    align-items: flex-start;
  }

  .community-post-card__header,
  .community-post-card__footer {
    display: grid;
    align-items: flex-start;
  }

  .community-filter-group,
  .community-post-card__actions {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

@media (max-width: 640px) {
  .community-shell {
    width: min(100% - 24px, 1180px);
  }

  .community-surface,
  .community-side-card,
  .community-stage__spotlight,
  .community-stage__tile,
  .community-post-card,
  .community-post-card__cover,
  .community-side-card__image,
  .community-recommend-item {
    border-radius: 18px;
  }

  .community-hero__copy,
  .community-hero__stage,
  .community-composer,
  .community-feed,
  .community-side-card {
    padding: 1.15rem;
  }

  .community-hero__copy h2 {
    max-width: none;
  }

  .community-stage__spotlight {
    grid-template-columns: 1fr;
  }

  .community-stage__spotlight img {
    min-height: 180px;
  }

  .community-mini-grid,
  .community-filter-group,
  .community-post-card__actions {
    grid-template-columns: 1fr;
  }

  .community-hero__actions,
  .community-post-card__tags {
    width: 100%;
  }

  .community-hero__actions button,
  .community-filter-chip,
  .community-action-btn,
  .community-composer .primary-btn {
    width: 100%;
  }
}
</style>

