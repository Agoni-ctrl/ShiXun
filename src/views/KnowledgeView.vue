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
  <main class="knowledge-shell">
    <AppHeader @logout="logout" />

    <section class="knowledge-banner">
      <div class="knowledge-banner__intro">
        <span class="knowledge-banner__label">涔℃潙鎺ㄨ崘</span>
        <h2>精选目的地与玩法卡片</h2>
        <p>把古村、民宿、采摘和活动整理成轻量卡片，方便快速浏览和筛选。</p>
      </div>

      <div class="knowledge-banner__decor">
        <div class="knowledge-chip">鍙ゆ潙婕父</div>
        <div class="knowledge-chip">姘戝搴﹀亣</div>
        <div class="knowledge-chip">浜插瓙閲囨憳</div>
      </div>
    </section>

    <section class="knowledge-wall">
      <KnowledgeCard v-for="card in knowledgeCards" :key="card.title" :card="card" />
    </section>
  </main>
</template>


