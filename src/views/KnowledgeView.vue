<script setup>
import { useRouter } from 'vue-router'
import AppHeader from '../components/AppHeader.vue'
import KnowledgeCard from '../components/KnowledgeCard.vue'

const router = useRouter()

const qingshiImage = new URL('../../归档/闈掔煶鍙ゅ贩/寰俊鍥剧墖_20260708110740_509_53.jpg', import.meta.url).href
const yunxiImage = new URL(
  '../../归档/浜戞邯鑼惰胺/ddoGwZJqs51uN_nmWZEB-G5TPJ8AjSz803UFlwWHer7mmGE1UOehrdzlEycIXDBHZd3F1DZ9LzA6T1Atw836vvD0uEuYL5ChtWg3yvv9As1VIEfrOeklc09sJ6BijZQOa6OU4vuwU7-uzWJNgvzlcLwKuyBypSmdr3z-q5EDGu0AsmBCBpmjNCegkwcc32Pr.jpeg',
  import.meta.url,
).href
const orchardImage = new URL('../../归档/鏋滃洯/9cde8828a935c0c1957dbe2497114774.jpg', import.meta.url).href

const knowledgeCards = [
  {
    tag: '古村漫游',
    level: '人文推荐',
    title: '青石古巷村',
    illustration: 'brush',
    image: qingshiImage,
    caseText:
      '保留了成片老屋、石板路和小桥水巷，适合喜欢慢节奏散步、拍照和体验传统村落氛围的游客。',
    tip:
      '建议上午到达，避开中午光线最强时段，适合搭配古村咖啡馆和非遗手作体验。',
  },
  {
    tag: '山野休闲',
    level: '周末热门',
    title: '云溪茶谷',
    illustration: 'service',
    image: yunxiImage,
    caseText:
      '茶山步道、观景平台和采茶体验是这里的核心亮点，春秋两季游客尤其多，适合情侣和亲子同行。',
    tip:
      '穿防滑鞋更合适，雨后山路较湿滑，可提前查看是否开放采茶和制茶体验课程。',
  },
  {
    tag: '民宿度假',
    level: '品质精选',
    title: '稻田栖居民宿带',
    illustration: 'loan',
    caseText:
      '整片区域以田园民宿和乡野餐厅为主，傍晚稻田落日景观很好，适合 1 到 2 天游的放松型行程。',
    tip:
      '旺季建议提前预约房间，优先选择带停车位和早餐服务的民宿，体验会更完整。',
  },
  {
    tag: '亲子采摘',
    level: '家庭友好',
    title: '果香采摘园',
    illustration: 'game',
    image: orchardImage,
    caseText:
      '园区按照季节开放草莓、葡萄、柑橘等采摘活动，场地平缓，适合带孩子体验农事与自然教育。',
    tip:
      '出行前先确认当季开放果品和预约规则，避免白跑；晴天记得带遮阳帽和驱蚊用品。',
  },
  {
    tag: '水岸慢游',
    level: '轻松路线',
    title: '芦湾河畔村',
    illustration: 'friend',
    caseText:
      '河岸栈道、木桥和露营草地是最受欢迎的区域，节奏轻松，适合周末半日游和朋友结伴打卡。',
    tip:
      '如果计划露营或野餐，建议查看天气和场地管理公告，并提前准备垃圾收纳用品。',
  },
  {
    tag: '乡创集市',
    level: '活动推荐',
    title: '禾野共创村',
    illustration: 'job',
    caseText:
      '这里常结合周末市集、乡村音乐会和手工体验活动做主题运营，适合年轻游客和社团团建。',
    tip:
      '更适合周末或节假日出行，提前关注活动排期，才能体验到完整的集市与表演内容。',
  },
]

const logout = () => {
  localStorage.removeItem('rural-tour-user')
  router.push('/login')
}
</script>

<template>
  <main class="knowledge-shell">
    <AppHeader @logout="logout" />

    <section class="knowledge-banner">
      <div class="knowledge-banner__intro">
        <span class="knowledge-banner__label">乡村推荐</span>
        <h2>精选目的地与玩法卡片</h2>
        <p>把适合周末出游的村落、民宿、采摘和活动整理成轻量卡片，方便快速浏览和筛选。</p>
      </div>

      <div class="knowledge-banner__decor">
        <div class="knowledge-chip">古村漫游</div>
        <div class="knowledge-chip">民宿度假</div>
        <div class="knowledge-chip">亲子采摘</div>
      </div>
    </section>

    <section class="knowledge-wall">
      <KnowledgeCard v-for="card in knowledgeCards" :key="card.title" :card="card" />
    </section>
  </main>
</template>