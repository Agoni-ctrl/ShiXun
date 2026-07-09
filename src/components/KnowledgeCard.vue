<script setup>
const props = defineProps({
  card: {
    type: Object,
    required: true,
  },
})
</script>

<template>
  <article class="knowledge-exhibit-card">
    <div class="knowledge-exhibit-card__image">
      <span>{{ card.tag }}</span>
      <img v-if="card.image" :src="card.image" :alt="card.title" loading="lazy" />

      <svg v-else viewBox="0 0 240 140" class="knowledge-exhibit-card__svg" aria-hidden="true">
        <path d="M18 108c28-30 60-42 96-38 34 4 60 18 86 38" fill="#a9cc95" />
        <rect x="84" y="70" width="64" height="26" rx="10" fill="#d58c58" />
        <rect x="96" y="82" width="14" height="14" rx="4" fill="#fff7ef" />
        <rect x="122" y="82" width="14" height="14" rx="4" fill="#fff7ef" />
      </svg>
    </div>

    <div class="knowledge-exhibit-card__body">
      <p>{{ card.level }}</p>
      <h3>{{ card.title }}</h3>
      <span></span>
      <strong>{{ card.caseText }}</strong>
      <small>{{ card.tip }}</small>
    </div>
  </article>
</template>
<style scoped>
.knowledge-exhibit-card {
  overflow: hidden;
  border: 1px solid rgba(220, 210, 191, 0.78);
  border-radius: 8px;
  background:
    linear-gradient(45deg, rgba(95, 127, 75, 0.035) 25%, transparent 25%) 0 0 / 34px 34px,
    rgba(255, 253, 249, 0.92);
  box-shadow: 0 18px 38px rgba(77, 92, 58, 0.09);
  transition: transform 0.22s ease, box-shadow 0.22s ease;
}

.knowledge-exhibit-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 26px 52px rgba(77, 92, 58, 0.13);
}

.knowledge-exhibit-card__image {
  position: relative;
  height: 210px;
  overflow: hidden;
  background: rgba(241, 245, 231, 0.82);
}

.knowledge-exhibit-card__image::after {
  content: '';
  position: absolute;
  inset: 0;
  background: linear-gradient(180deg, rgba(20, 30, 24, 0.02) 0%, rgba(20, 30, 24, 0.18) 100%);
  pointer-events: none;
}

.knowledge-exhibit-card__image span {
  position: absolute;
  top: 1rem;
  left: 1rem;
  z-index: 1;
  min-height: 36px;
  padding: 0.48rem 0.86rem;
  border-radius: 5px;
  background: var(--primary-deep);
  color: #fffdf9;
  font-weight: 800;
  letter-spacing: 0.08em;
  box-shadow: 0 10px 20px rgba(32, 51, 40, 0.18);
}

.knowledge-exhibit-card__image img,
.knowledge-exhibit-card__svg {
  width: 100%;
  height: 100%;
  display: block;
  object-fit: cover;
}

.knowledge-exhibit-card__body {
  display: grid;
  gap: 0.55rem;
  min-height: 190px;
  padding: 1.55rem 1.6rem 1.7rem;
}

.knowledge-exhibit-card__body p {
  color: var(--primary);
  font-size: 0.88rem;
  font-weight: 800;
  letter-spacing: 0.12em;
}

.knowledge-exhibit-card__body h3 {
  color: var(--primary-deep);
  font-family: 'STKaiti', 'KaiTi', 'Songti SC', serif;
  font-size: clamp(1.45rem, 2.2vw, 1.9rem);
  font-weight: 800;
  line-height: 1.2;
  letter-spacing: 0.08em;
}

.knowledge-exhibit-card__body > span {
  width: 84px;
  height: 1px;
  background: rgba(95, 127, 75, 0.38);
}

.knowledge-exhibit-card__body strong {
  color: var(--text-soft);
  font-size: 1rem;
  font-weight: 500;
  line-height: 1.8;
}

.knowledge-exhibit-card__body small {
  margin-top: 0.2rem;
  padding-top: 0.8rem;
  border-top: 1px solid var(--line-soft);
  color: var(--text-soft);
  font-size: 0.92rem;
  line-height: 1.7;
}
</style>
