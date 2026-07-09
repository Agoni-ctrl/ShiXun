<script setup>
import { useRouter } from 'vue-router'
import AppHeader from '../components/AppHeader.vue'
import { clearSession } from '../utils/auth'
import qingshiImage from '../assets/community/qingshi.jpg'
import yunxiImage from '../assets/community/yunxi.jpeg'
import orchardImage from '../assets/community/orchard.jpg'
import KnowledgeCard from '../components/KnowledgeCard.vue'

const router = useRouter()


const knowledgeCards = [
  {
    tag: '古村漫游',
    level: '人文推荐',
    title: '青石古巷慢游',
    illustration: 'brush',
    image: qingshiImage,
    caseText: '保留了老屋、石板路和小桥水巷，适合慢走、拍照和感受村落气氛。',
    tip: '建议上午到达，光线更柔和，也更适合连着咖啡馆和手作点一起逛。',
  },
  {
    tag: '山野休闲',
    level: '周末热门',
    title: '云溪茶谷',
    illustration: 'service',
    image: yunxiImage,
    caseText: '茶山步道、观景平台和采茶体验是这里的亮点，适合情侣和亲子同行。',
    tip: '雨后路面会偏湿，建议穿防滑鞋，出发前先看当天是否开放体验项目。',
  },
  {
    tag: '民宿度假',
    level: '品质精选',
    title: '稻田栖居民宿带',
    illustration: 'loan',
    image: yunxiImage,
    caseText: '以田园民宿和乡野餐食为主，傍晚稻田落日很出片，适合住上一晚。',
    tip: '旺季建议提前预约，优先选带停车位和早餐服务的房型，体验会更完整。',
  },
  {
    tag: '亲子采摘',
    level: '家庭友好',
    title: '果香采摘园',
    illustration: 'game',
    image: orchardImage,
    caseText: '按季节开放草莓、葡萄和柑橘采摘，路线平缓，适合带孩子体验农事。',
    tip: '先确认当季开放果品和预约规则，晴天记得带遮阳帽和驱蚊用品。',
  },
  {
    tag: '水岸慢游',
    level: '轻松路线',
    title: '芦湾河畔栈道',
    illustration: 'friend',
    image: qingshiImage,
    caseText: '河岸栈道、木桥和草地让节奏很轻，适合周末半日游和朋友结伴散心。',
    tip: '如果计划野餐或露营，先看天气和场地公告，顺手准备好垃圾收纳袋。',
  },
  {
    tag: '乡创集市',
    level: '活动推荐',
    title: '野集共创场',
    illustration: 'job',
    image: orchardImage,
    caseText: '周末常结合市集、音乐和手作体验，适合年轻游客和小团队打卡。',
    tip: '更适合周末或节假日前往，提前看活动排期，能赶上完整内容。',
  },
]

const logout = () => {
  clearSession()
  router.push('/login')
}
</script>

<template>
  <main class="knowledge-shell knowledge-gallery-shell">
    <AppHeader @logout="logout" />

    <section class="knowledge-gallery-hero">
      <div class="knowledge-ornament knowledge-ornament--waves"></div>
      <div class="knowledge-ornament knowledge-ornament--ladder"></div>
      <p class="knowledge-gallery__kicker">乡村推荐</p>
      <span class="knowledge-gallery__divider"></span>
      <h2>精选目的地与玩法</h2>
      <div class="knowledge-gallery__intro-box">
        <p>把古村、民宿、采摘、活动和水岸慢游整理成目录式卡片，以更清晰的层级帮助你快速浏览、比较与筛选。</p>
      </div>
    </section>

    <section class="knowledge-gallery-grid" aria-label="乡村推荐目录">
      <KnowledgeCard v-for="card in knowledgeCards" :key="card.title" :card="card" />
    </section>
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
  font-size: 1.02rem;
  line-height: 1.9;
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

.knowledge-gallery-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: clamp(1.4rem, 3vw, 2.6rem);
}

@media (max-width: 980px) {
  .knowledge-gallery-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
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
}
</style>
