<script setup>
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import AppHeader from '../components/AppHeader.vue'
import { clearSession, fetchPublicRecommendations } from '../utils/auth'
import KnowledgeCard from '../components/KnowledgeCard.vue'

const router = useRouter()

const FAVORITES_KEY = 'rural_tour_favorites'

const knowledgeCards = ref([])
const loading = ref(false)
const loadError = ref('')
const filterOptions = computed(() => [
  '全部',
  ...new Set(knowledgeCards.value.map((card) => card.category).filter(Boolean)),
])
const activeFilter = ref('全部')
const activeDetail = ref(null)

const detailPaletteMap = {
  '乡村趣事': {
    highlight: '村落肌理保存较好，文化氛围浓，适合慢游与拍照。',
    scenes: ['适合喜欢慢慢逛村落、拍街巷细节、感受本地生活氛围的用户，也适合作为周末短途中的轻松停留点。'],
    advice: '建议选择上午或傍晚前往，光线更柔和，也更容易感受到村落原本的生活氛围。',
  },
  '路线分享': {
    highlight: '路线强度适中，节奏轻松，比较适合周末短途出行。',
    scenes: ['更适合周末半日或一日轻游，尤其适合亲友结伴、临时成行、希望路线清晰且节奏轻松的出游方式。'],
    advice: '出发前建议先确认天气与现场开放信息，提前规划交通和补给会更稳妥。',
  },
  '民宿体验': {
    highlight: '更强调住宿氛围和停留感，适合放慢节奏沉浸体验。',
    scenes: ['比较适合想住一晚、体验民宿氛围、感受清晨与傍晚乡野环境的人群，适合做微度假型行程。'],
    advice: '旺季建议提前预约，优先选择带早餐、景观视野较好的房型。',
  },
  '活动见闻': {
    highlight: '活动属性强，氛围感足，更适合打卡、互动和社交体验。',
    scenes: ['更适合朋友同游、周末打卡和轻社交体验，如果更偏爱有氛围、有互动内容的行程，这类地点会更合适。'],
    advice: '建议提前关注活动排期和现场公告，选择人流相对合适的时间段前往。',
  },
}

const defaultDetailPalette = {
  highlight: '整体体验均衡，兼顾风景、节奏和停留感，适合多数乡村旅行场景。',
  scenes: ['整体上适合周末短途、节奏不赶、以放松和体验为主的出行安排，适合多数常规乡村旅行场景。'],
  advice: '建议结合出行人数、天气和停留时长提前做好路线安排。',
}

const loadFavorites = () => {
  try {
    const saved = localStorage.getItem(FAVORITES_KEY)
    return saved ? JSON.parse(saved) : []
  } catch {
    return []
  }
}

const favorites = ref(loadFavorites())

const persistFavorites = () => {
  localStorage.setItem(FAVORITES_KEY, JSON.stringify(favorites.value))
}

const filteredCards = computed(() => {
  if (activeFilter.value === '全部') return knowledgeCards.value
  return knowledgeCards.value.filter((card) => card.category === activeFilter.value)
})

const favoriteCount = computed(() => favorites.value.length)

const buildDetailSections = (card) => {
  const palette = detailPaletteMap[card.category] || defaultDetailPalette
  return {
    headline: palette.highlight,
    features: [
      `${card.title} 的核心亮点在于 ${card.caseText}`,
      `从旅行体验上看，它更偏向 ${card.category} 这一类目的地，节奏不会太赶，适合沉浸式浏览。`,
      `从游玩价值上看，${card.location || card.title} 兼顾了观赏性、体验性和可分享性，适合做周末或短途行程中的重点停留点。`,
    ],
    scenes: palette.scenes,
    advice: `${palette.advice} ${card.tip || ''}`.trim(),
  }
}

const toggleFavorite = (title) => {
  const idx = favorites.value.indexOf(title)
  if (idx === -1) {
    favorites.value.push(title)
  } else {
    favorites.value.splice(idx, 1)
  }
  persistFavorites()
}

const isFavorited = (title) => favorites.value.includes(title)

const selectFilter = (filter) => {
  activeFilter.value = filter
}

const openDetail = (card) => {
  activeDetail.value = {
    ...card,
    ...buildDetailSections(card),
  }
}

const closeDetail = () => {
  activeDetail.value = null
}

const refreshRecommendations = async () => {
  loading.value = true
  try {
    knowledgeCards.value = await fetchPublicRecommendations()
    loadError.value = ''
  } catch (error) {
    loadError.value = error.message || '推荐内容加载失败。'
  } finally {
    loading.value = false
  }
}

const logout = () => {
  clearSession()
  router.push('/login')
}

onMounted(refreshRecommendations)
</script>

<template>
  <main class="knowledge-shell knowledge-gallery-shell">
    <AppHeader @logout="logout" />

    <section class="knowledge-gallery-hero">
      <div class="knowledge-ornament knowledge-ornament--waves"></div>
      <div class="knowledge-ornament knowledge-ornament--ladder"></div>
      <div class="knowledge-ornament knowledge-ornament--dots"></div>
      <div class="knowledge-ornament knowledge-ornament--arch"></div>

      <p class="knowledge-gallery__kicker">乡村推荐</p>
      <span class="knowledge-gallery__divider"></span>
      <h2>精选目的地与玩法</h2>

      <div class="knowledge-gallery__intro-box">
        <p>把古村、民宿、采摘、活动和水岸慢游整理成目录式卡片，以更清晰的层级帮助你快速浏览、比较与筛选。</p>
      </div>

      <div class="knowledge-gallery__stats">
        <div class="knowledge-gallery__stat">
          <strong>{{ knowledgeCards.length }}</strong>
          <span>精选目的地</span>
        </div>
        <div class="knowledge-gallery__stat">
          <strong>{{ filterOptions.length - 1 }}</strong>
          <span>玩法分类</span>
        </div>
        <div class="knowledge-gallery__stat" v-if="favoriteCount > 0">
          <strong>{{ favoriteCount }}</strong>
          <span>已收藏</span>
        </div>
      </div>
    </section>

    <section class="knowledge-gallery-filter" aria-label="分类筛选">
      <button
        v-for="filter in filterOptions"
        :key="filter"
        type="button"
        class="knowledge-gallery-filter__chip"
        :class="{ 'knowledge-gallery-filter__chip--active': activeFilter === filter }"
        @click="selectFilter(filter)"
      >
        {{ filter }}
      </button>
    </section>

    <p v-if="loading" class="knowledge-gallery__empty">正在加载推荐内容...</p>
    <p v-else-if="loadError" class="knowledge-gallery__empty">{{ loadError }}</p>

    <p v-else-if="!filteredCards.length" class="knowledge-gallery__empty">
      该分类下暂无推荐，请试试其他分类。
    </p>

    <section v-else class="knowledge-gallery-grid" aria-label="乡村推荐目录">
      <KnowledgeCard
        v-for="card in filteredCards"
        :key="card.title"
        :card="card"
        :favorited="isFavorited(card.title)"
        @toggle-favorite="toggleFavorite"
        @show-detail="openDetail"
      />
    </section>

    <Teleport to="body">
      <div v-if="activeDetail" class="knowledge-detail-modal" @click.self="closeDetail">
        <div class="knowledge-detail-panel">
          <button type="button" class="knowledge-detail-panel__close" @click="closeDetail" aria-label="关闭详情">
            ×
          </button>

          <div class="knowledge-detail-panel__hero">
            <img v-if="activeDetail.image" :src="activeDetail.image" :alt="activeDetail.title" />
            <div class="knowledge-detail-panel__hero-copy">
              <span class="knowledge-detail-panel__tag">{{ activeDetail.tag }}</span>
              <p class="knowledge-detail-panel__level">{{ activeDetail.level }}</p>
              <h3>{{ activeDetail.title }}</h3>
              <p class="knowledge-detail-panel__headline">{{ activeDetail.headline }}</p>
              <p class="knowledge-detail-panel__meta">{{ activeDetail.tip }}</p>
            </div>
          </div>

          <div class="knowledge-detail-panel__grid">
            <section class="knowledge-detail-section">
              <h4>地点特点</h4>
              <p v-for="item in activeDetail.features" :key="item">{{ item }}</p>
            </section>



            <section class="knowledge-detail-section knowledge-detail-section--scenes">
              <h4>适合场景</h4>
              <p>{{ activeDetail.scenes[0] }}</p>
            </section>

            <section class="knowledge-detail-section knowledge-detail-section--full">
              <h4>出行建议</h4>
              <p>{{ activeDetail.advice }}</p>
            </section>
          </div>
        </div>
      </div>
    </Teleport>
  </main>
</template>
<style scoped>
.knowledge-gallery-shell {
  width: min(1180px, calc(100% - 32px));
  margin: 0 auto;
  padding: 28px 0 72px;
}

.knowledge-gallery-hero {
  position: relative;
  overflow: hidden;
  display: grid;
  justify-items: center;
  gap: 1.1rem;
  min-height: 300px;
  padding: clamp(2rem, 5vw, 4.4rem) 1.2rem 2rem;
  text-align: center;
}

.knowledge-gallery__kicker {
  color: var(--primary);
  font-size: clamp(1.35rem, 2.5vw, 2.1rem);
  font-weight: 800;
  letter-spacing: 0.18em;
}

.knowledge-gallery__divider {
  width: 96px;
  height: 3px;
  border-radius: 999px;
  background: linear-gradient(90deg, transparent, var(--primary), transparent);
  box-shadow: 0 10px 20px rgba(95, 127, 75, 0.12);
}

.knowledge-gallery-hero h2 {
  color: var(--title);
  font-family: 'STKaiti', 'KaiTi', 'Songti SC', serif;
  font-size: clamp(2.2rem, 4vw, 3.3rem);
  font-weight: 700;
  letter-spacing: 0.12em;
  line-height: 1.2;
}

.knowledge-gallery__intro-box {
  width: min(780px, 100%);
  margin-top: 0.4rem;
  padding: 1.25rem 1.6rem;
  border: 1px solid rgba(95, 127, 75, 0.34);
  border-left-width: 3px;
  border-right-width: 3px;
  border-radius: 8px;
  background: rgba(255, 253, 249, 0.82);
  box-shadow: 0 18px 38px rgba(77, 92, 58, 0.08);
}

.knowledge-gallery__intro-box p {
  color: var(--text-soft);
  font-size: 0.94rem;
  line-height: 1.9;
}

.knowledge-gallery__stats {
  display: flex;
  gap: 2.5rem;
  margin-top: 0.6rem;
}

.knowledge-gallery__stat {
  display: grid;
  gap: 0.2rem;
  justify-items: center;
}

.knowledge-gallery__stat strong {
  font-size: 1.3rem;
  font-weight: 900;
  color: var(--primary-deep);
}

.knowledge-gallery__stat span {
  font-size: 0.85rem;
  color: var(--text-soft);
  letter-spacing: 0.06em;
}

.knowledge-ornament {
  position: absolute;
  pointer-events: none;
  opacity: 0.34;
}

.knowledge-ornament--waves {
  left: -12px;
  top: 86px;
  width: 150px;
  height: 76px;
  background: repeating-radial-gradient(ellipse at 0 50%, transparent 0 18px, rgba(217, 137, 91, 0.25) 19px 23px, transparent 24px 38px);
}

.knowledge-ornament--ladder {
  right: -28px;
  top: 96px;
  width: 70px;
  height: 170px;
  background: repeating-linear-gradient(180deg, rgba(217, 137, 91, 0.22) 0 4px, transparent 4px 36px);
  border-left: 4px solid rgba(217, 137, 91, 0.18);
}

.knowledge-ornament--dots {
  left: 60px;
  bottom: 30px;
  width: 90px;
  height: 90px;
  background: radial-gradient(circle, rgba(91, 142, 201, 0.22) 2px, transparent 2px);
  background-size: 18px 18px;
}

.knowledge-ornament--arch {
  right: 40px;
  bottom: 20px;
  width: 120px;
  height: 60px;
  border: 2px solid rgba(232, 166, 80, 0.18);
  border-radius: 60px 60px 0 0;
  border-bottom: none;
}

.knowledge-gallery-filter {
  display: flex;
  justify-content: center;
  flex-wrap: wrap;
  gap: 0.65rem;
  padding: 0 0 2rem;
}

.knowledge-gallery-filter__chip {
  min-height: 38px;
  padding: 0.4rem 1rem;
  border: 1px solid var(--line-soft);
  border-radius: 999px;
  background: rgba(229, 237, 216, 0.46);
  color: var(--primary-deep);
  font-weight: 700;
  font-size: 0.92rem;
  transition: background 0.2s ease, border-color 0.2s ease, transform 0.2s ease;
}

.knowledge-gallery-filter__chip:hover {
  transform: translateY(-1px);
  border-color: rgba(95, 127, 75, 0.35);
  background: rgba(95, 127, 75, 0.12);
}

.knowledge-gallery-filter__chip--active {
  background: var(--primary);
  color: #fffdf9;
  border-color: var(--primary-deep);
  box-shadow: 0 8px 20px rgba(95, 127, 75, 0.2);
}

.knowledge-gallery-filter__chip--active:hover {
  background: var(--primary-deep);
}

.knowledge-gallery__empty {
  text-align: center;
  padding: 3rem 1rem;
  color: var(--text-soft);
  font-size: 0.96rem;
}

.knowledge-gallery-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: clamp(1.4rem, 3vw, 2.6rem);
}

.knowledge-detail-modal {
  position: fixed;
  inset: 0;
  z-index: 1000;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 24px;
  background: rgba(32, 40, 29, 0.4);
  backdrop-filter: blur(10px);
}

.knowledge-detail-panel {
  position: relative;
  width: min(860px, 100%);
  max-height: min(84vh, 860px);
  overflow-y: auto;
  border: 1px solid rgba(220, 210, 191, 0.82);
  border-radius: 22px;
  background: linear-gradient(180deg, rgba(255, 253, 249, 0.98), rgba(248, 250, 242, 0.96));
  box-shadow: 0 32px 80px rgba(32, 51, 40, 0.22);
}

.knowledge-detail-panel__close {
  position: absolute;
  top: 14px;
  right: 14px;
  z-index: 2;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 38px;
  height: 38px;
  border-radius: 50%;
  background: rgba(255, 253, 249, 0.9);
  color: var(--primary-deep);
  font-size: 1.3rem;
  box-shadow: 0 10px 24px rgba(32, 51, 40, 0.12);
}

.knowledge-detail-panel__hero {
  display: grid;
  grid-template-columns: minmax(240px, 0.9fr) minmax(0, 1.1fr);
  gap: 0;
  min-height: 260px;
}

.knowledge-detail-panel__hero img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.knowledge-detail-panel__hero-copy {
  display: grid;
  align-content: center;
  gap: 0.55rem;
  padding: clamp(1.15rem, 2.4vw, 1.7rem);
}

.knowledge-detail-panel__tag {
  width: fit-content;
  min-height: 30px;
  padding: 0.34rem 0.75rem;
  border-radius: 999px;
  background: rgba(95, 127, 75, 0.12);
  color: var(--primary-deep);
  font-size: 0.8rem;
  font-weight: 800;
}

.knowledge-detail-panel__level {
  color: var(--primary);
  font-size: 0.84rem;
  font-weight: 800;
  letter-spacing: 0.12em;
}

.knowledge-detail-panel__hero-copy h3 {
  color: var(--title);
  font-family: 'STKaiti', 'KaiTi', 'Songti SC', serif;
  font-size: clamp(1.7rem, 2.5vw, 2.25rem);
  line-height: 1.15;
  letter-spacing: 0.08em;
}

.knowledge-detail-panel__headline {
  color: var(--primary-deep);
  font-size: 0.94rem;
  font-weight: 700;
  line-height: 1.65;
}

.knowledge-detail-panel__meta {
  color: var(--text-soft);
  line-height: 1.65;
}

.knowledge-detail-panel__grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 0.75rem;
  padding: 0 1rem 1rem;
}

.knowledge-detail-section {
  display: grid;
  gap: 0.5rem;
  padding: 0.9rem 1rem;
  border: 1px solid rgba(220, 210, 191, 0.72);
  border-radius: 16px;
  background: rgba(255, 253, 249, 0.82);
}

.knowledge-detail-section--full {
  grid-column: 1 / -1;
}

.knowledge-detail-section h4 {
  color: var(--title);
  font-size: 0.96rem;
  font-weight: 900;
}

.knowledge-detail-section p {
  color: var(--text-soft);
  line-height: 1.7;
}

.knowledge-detail-chip-group {
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem;
}

.knowledge-detail-chip-group span {
  min-height: 30px;
  padding: 0.3rem 0.72rem;
  border-radius: 999px;
  background: rgba(95, 127, 75, 0.12);
  color: var(--primary-deep);
  font-size: 0.84rem;
  font-weight: 700;
}

.knowledge-detail-chip-group--soft span {
  background: rgba(217, 137, 91, 0.1);
  color: #9a5139;
}

@media (max-width: 980px) {
  .knowledge-gallery-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .knowledge-detail-panel__hero,
  .knowledge-detail-panel__grid {
    grid-template-columns: 1fr;
  }

  .knowledge-detail-section--full {
    grid-column: auto;
  }
}

@media (max-width: 640px) {
  .knowledge-gallery-shell {
    width: min(100% - 24px, 1180px);
  }

  .knowledge-gallery-hero {
    min-height: auto;
    padding-top: 1.6rem;
  }

  .knowledge-gallery-grid {
    grid-template-columns: 1fr;
  }

  .knowledge-gallery__stats {
    gap: 1.5rem;
  }

  .knowledge-detail-modal {
    padding: 12px;
  }

  .knowledge-detail-panel__hero-copy,
  .knowledge-detail-panel__grid {
    padding-left: 1rem;
    padding-right: 1rem;
  }

  .knowledge-detail-panel__grid {
    padding-bottom: 1rem;
  }
}
</style>





