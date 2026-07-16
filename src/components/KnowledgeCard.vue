<script setup>
import { ref } from 'vue'

const props = defineProps({
  card: {
    type: Object,
    required: true,
  },
  favorited: {
    type: Boolean,
    default: false,
  },
})

const emit = defineEmits(['toggle-favorite', 'show-detail'])

const imgLoaded = ref(false)

const onImgLoad = () => {
  imgLoaded.value = true
}

const toneMap = {
  brush: 'warm',
  service: 'leaf',
  loan: 'gold',
  game: 'berry',
  friend: 'sky',
  job: 'amber',
}

const cardTone = toneMap[props.card.illustration] || 'leaf'
</script>

<template>
  <article
    class="knowledge-exhibit-card"
    :class="`knowledge-exhibit-card--${cardTone}`"
  >
    <div class="knowledge-exhibit-card__image">
      <span class="knowledge-exhibit-card__tag">{{ card.tag }}</span>

      <button
        type="button"
        class="knowledge-exhibit-card__fav"
        :class="{ 'knowledge-exhibit-card__fav--active': favorited }"
        :aria-label="favorited ? '取消收藏' : '收藏'"
        @click="emit('toggle-favorite', card.title)"
      >
        <svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true">
          <path
            d="M12 21.35l-1.45-1.32C5.4 15.36 2 12.28 2 8.5 2 5.42 4.42 3 7.5 3c1.74 0 3.41.81 4.5 2.09C13.09 3.81 14.76 3 16.5 3 19.58 3 22 5.42 22 8.5c0 3.78-3.4 6.86-8.55 11.54L12 21.35z"
            :fill="favorited ? '#e07080' : 'none'"
            :stroke="favorited ? '#e07080' : '#fffdf9'"
            stroke-width="2"
          />
        </svg>
      </button>

      <img
        v-if="card.image"
        :src="card.image"
        :alt="card.title"
        loading="lazy"
        :class="{ 'knowledge-exhibit-card__img--loaded': imgLoaded }"
        @load="onImgLoad"
      />

      <svg v-else viewBox="0 0 240 140" class="knowledge-exhibit-card__svg" aria-hidden="true">
        <path d="M18 108c28-30 60-42 96-38 34 4 60 18 86 38" fill="#a9cc95" />
        <rect x="84" y="70" width="64" height="26" rx="10" fill="#d58c58" />
        <rect x="96" y="82" width="14" height="14" rx="4" fill="#fff7ef" />
        <rect x="122" y="82" width="14" height="14" rx="4" fill="#fff7ef" />
      </svg>

      <div class="knowledge-exhibit-card__icon" aria-hidden="true">
        <svg v-if="card.illustration === 'brush'" viewBox="0 0 40 40" width="24" height="24">
          <rect x="14" y="6" width="4" height="24" rx="2" fill="currentColor" opacity="0.7" />
          <path d="M12 8 L20 4 L16 12 Z" fill="currentColor" />
          <circle cx="12" cy="28" r="4" fill="currentColor" opacity="0.5" />
        </svg>
        <svg v-else-if="card.illustration === 'service'" viewBox="0 0 40 40" width="24" height="24">
          <path d="M8 28 Q20 8 32 28" stroke="currentColor" stroke-width="2.5" fill="none" />
          <line x1="20" y1="30" x2="20" y2="36" stroke="currentColor" stroke-width="2" />
          <ellipse cx="20" cy="36" rx="6" ry="2" fill="currentColor" opacity="0.4" />
        </svg>
        <svg v-else-if="card.illustration === 'loan'" viewBox="0 0 40 40" width="24" height="24">
          <path d="M8 32 L20 14 L32 32 Z" fill="none" stroke="currentColor" stroke-width="2.5" />
          <rect x="14" y="22" width="4" height="10" rx="1" fill="currentColor" opacity="0.7" />
          <rect x="22" y="18" width="4" height="10" rx="1" fill="currentColor" opacity="0.5" />
        </svg>
        <svg v-else-if="card.illustration === 'game'" viewBox="0 0 40 40" width="24" height="24">
          <circle cx="14" cy="20" r="5" fill="currentColor" opacity="0.6" />
          <circle cx="26" cy="20" r="5" fill="currentColor" opacity="0.6" />
          <circle cx="20" cy="14" r="4" fill="currentColor" opacity="0.7" />
          <line x1="14" y1="26" x2="26" y2="26" stroke="currentColor" stroke-width="2" opacity="0.5" />
        </svg>
        <svg v-else-if="card.illustration === 'friend'" viewBox="0 0 40 40" width="24" height="24">
          <path d="M6 36 Q20 10 34 36" stroke="currentColor" stroke-width="2" fill="none" opacity="0.5" />
          <path d="M10 36 Q20 18 30 36" stroke="currentColor" stroke-width="2" fill="none" opacity="0.7" />
          <rect x="14" y="28" width="12" height="3" rx="1.5" fill="currentColor" opacity="0.5" />
        </svg>
        <svg v-else-if="card.illustration === 'job'" viewBox="0 0 40 40" width="24" height="24">
          <rect x="8" y="14" width="24" height="16" rx="2" fill="none" stroke="currentColor" stroke-width="2.5" />
          <rect x="12" y="10" width="16" height="6" rx="2" fill="none" stroke="currentColor" stroke-width="2" />
          <circle cx="20" cy="24" r="3" fill="currentColor" opacity="0.5" />
          <line x1="20" y1="22" x2="20" y2="26" stroke="currentColor" stroke-width="1.5" />
          <line x1="18" y1="24" x2="22" y2="24" stroke="currentColor" stroke-width="1.5" />
        </svg>
      </div>
    </div>

    <div class="knowledge-exhibit-card__body">
      <p class="knowledge-exhibit-card__level">{{ card.level }}</p>
      <h3>{{ card.title }}</h3>
      <span class="knowledge-exhibit-card__sep"></span>
      <strong>{{ card.caseText }}</strong>
      <small>{{ card.tip }}</small>
      <button
        type="button"
        class="knowledge-exhibit-card__action"
        @click="emit('show-detail', card)"
      >
        查看详细介绍
      </button>
    </div>
  </article>
</template>
<style scoped>
.knowledge-exhibit-card {
  overflow: hidden;
  border: 1px solid rgba(220, 210, 191, 0.78);
  border-radius: 16px;
  background: rgba(255, 253, 249, 0.92);
  box-shadow: 0 18px 38px rgba(77, 92, 58, 0.09);
  transition: transform 0.28s ease, box-shadow 0.28s ease;
}

.knowledge-exhibit-card:hover {
  transform: translateY(-6px);
  box-shadow: 0 28px 56px rgba(77, 92, 58, 0.15);
}

.knowledge-exhibit-card--warm {
  border-color: rgba(217, 137, 91, 0.28);
}

.knowledge-exhibit-card--warm:hover {
  box-shadow: 0 28px 56px rgba(217, 137, 91, 0.12);
}

.knowledge-exhibit-card--leaf {
  border-color: rgba(95, 127, 75, 0.28);
}

.knowledge-exhibit-card--sky {
  border-color: rgba(91, 142, 201, 0.28);
}

.knowledge-exhibit-card--sky:hover {
  box-shadow: 0 28px 56px rgba(91, 142, 201, 0.12);
}

.knowledge-exhibit-card--gold {
  border-color: rgba(232, 166, 80, 0.3);
}

.knowledge-exhibit-card--gold:hover {
  box-shadow: 0 28px 56px rgba(232, 166, 80, 0.12);
}

.knowledge-exhibit-card--berry {
  border-color: rgba(192, 112, 140, 0.26);
}

.knowledge-exhibit-card--berry:hover {
  box-shadow: 0 28px 56px rgba(192, 112, 140, 0.12);
}

.knowledge-exhibit-card--amber {
  border-color: rgba(224, 152, 72, 0.3);
}

.knowledge-exhibit-card--amber:hover {
  box-shadow: 0 28px 56px rgba(224, 152, 72, 0.13);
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
  background: linear-gradient(180deg, rgba(20, 30, 24, 0.02) 0%, rgba(20, 30, 24, 0.2) 100%);
  pointer-events: none;
  z-index: 1;
}

.knowledge-exhibit-card__tag {
  position: absolute;
  top: 1rem;
  left: 1rem;
  z-index: 2;
  min-height: 36px;
  padding: 0.48rem 0.86rem;
  border-radius: 5px;
  background: var(--primary-deep);
  color: #fffdf9;
  font-weight: 800;
  font-size: 0.85rem;
  letter-spacing: 0.08em;
  box-shadow: 0 10px 20px rgba(32, 51, 40, 0.18);
}

.knowledge-exhibit-card--warm .knowledge-exhibit-card__tag {
  background: #9a5139;
}

.knowledge-exhibit-card--sky .knowledge-exhibit-card__tag {
  background: #3d72b0;
}

.knowledge-exhibit-card--gold .knowledge-exhibit-card__tag {
  background: #c88530;
}

.knowledge-exhibit-card--berry .knowledge-exhibit-card__tag {
  background: #a84d6a;
}

.knowledge-exhibit-card--amber .knowledge-exhibit-card__tag {
  background: #c87830;
}

.knowledge-exhibit-card__fav {
  position: absolute;
  top: 0.9rem;
  right: 0.9rem;
  z-index: 2;
  display: flex;
  align-items: center;
  justify-content: center;
  width: 36px;
  height: 36px;
  border-radius: 50%;
  background: rgba(0, 0, 0, 0.25);
  backdrop-filter: blur(4px);
  transition: transform 0.2s ease, background 0.2s ease;
}

.knowledge-exhibit-card__fav:hover {
  transform: scale(1.15);
  background: rgba(0, 0, 0, 0.35);
}

.knowledge-exhibit-card__fav--active {
  background: rgba(255, 253, 249, 0.85);
}

.knowledge-exhibit-card__fav--active:hover {
  background: rgba(255, 253, 249, 0.95);
}

.knowledge-exhibit-card__icon {
  position: absolute;
  bottom: 0.8rem;
  right: 0.8rem;
  z-index: 2;
  display: flex;
  align-items: center;
  justify-content: center;
  width: 38px;
  height: 38px;
  border-radius: 50%;
  background: rgba(255, 253, 249, 0.82);
  color: var(--primary-deep);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.knowledge-exhibit-card--warm .knowledge-exhibit-card__icon {
  color: #9a5139;
}

.knowledge-exhibit-card--sky .knowledge-exhibit-card__icon {
  color: #3d72b0;
}

.knowledge-exhibit-card--gold .knowledge-exhibit-card__icon {
  color: #c88530;
}

.knowledge-exhibit-card--berry .knowledge-exhibit-card__icon {
  color: #a84d6a;
}

.knowledge-exhibit-card--amber .knowledge-exhibit-card__icon {
  color: #c87830;
}

.knowledge-exhibit-card__image img,
.knowledge-exhibit-card__svg {
  width: 100%;
  height: 100%;
  display: block;
  object-fit: cover;
  transition: transform 0.4s ease;
}

.knowledge-exhibit-card:hover .knowledge-exhibit-card__image img {
  transform: scale(1.06);
}

.knowledge-exhibit-card__body {
  display: grid;
  gap: 0.55rem;
  min-height: 190px;
  padding: 1.55rem 1.6rem 1.7rem;
}

.knowledge-exhibit-card__level {
  color: var(--primary);
  font-size: 0.88rem;
  font-weight: 800;
  letter-spacing: 0.12em;
}

.knowledge-exhibit-card--warm .knowledge-exhibit-card__level {
  color: #9a5139;
}

.knowledge-exhibit-card--sky .knowledge-exhibit-card__level {
  color: #3d72b0;
}

.knowledge-exhibit-card--gold .knowledge-exhibit-card__level {
  color: #c88530;
}

.knowledge-exhibit-card--berry .knowledge-exhibit-card__level {
  color: #a84d6a;
}

.knowledge-exhibit-card--amber .knowledge-exhibit-card__level {
  color: #c87830;
}

.knowledge-exhibit-card__body h3 {
  color: var(--primary-deep);
  font-family: 'STKaiti', 'KaiTi', 'Songti SC', serif;
  font-size: clamp(1.45rem, 2.2vw, 1.9rem);
  font-weight: 800;
  line-height: 1.2;
  letter-spacing: 0.08em;
}

.knowledge-exhibit-card__sep {
  width: 84px;
  height: 1px;
  background: rgba(95, 127, 75, 0.38);
}

.knowledge-exhibit-card--warm .knowledge-exhibit-card__sep {
  background: rgba(217, 137, 91, 0.38);
}

.knowledge-exhibit-card--sky .knowledge-exhibit-card__sep {
  background: rgba(91, 142, 201, 0.38);
}

.knowledge-exhibit-card--gold .knowledge-exhibit-card__sep {
  background: rgba(232, 166, 80, 0.4);
}

.knowledge-exhibit-card--berry .knowledge-exhibit-card__sep {
  background: rgba(192, 112, 140, 0.38);
}

.knowledge-exhibit-card--amber .knowledge-exhibit-card__sep {
  background: rgba(224, 152, 72, 0.4);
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

.knowledge-exhibit-card__action {
  justify-self: start;
  min-height: 40px;
  margin-top: 0.15rem;
  padding: 0.55rem 1rem;
  border: 1px solid rgba(95, 127, 75, 0.24);
  border-radius: 999px;
  background: rgba(229, 237, 216, 0.5);
  color: var(--primary-deep);
  font-size: 0.9rem;
  font-weight: 800;
  transition: transform 0.2s ease, background-color 0.2s ease, border-color 0.2s ease;
}

.knowledge-exhibit-card__action:hover {
  transform: translateY(-1px);
  background: rgba(229, 237, 216, 0.8);
  border-color: rgba(95, 127, 75, 0.38);
}

.knowledge-exhibit-card--warm .knowledge-exhibit-card__action {
  border-color: rgba(217, 137, 91, 0.28);
  background: rgba(255, 239, 230, 0.7);
  color: #9a5139;
}

.knowledge-exhibit-card--sky .knowledge-exhibit-card__action {
  border-color: rgba(91, 142, 201, 0.28);
  background: rgba(236, 244, 255, 0.76);
  color: #3d72b0;
}

.knowledge-exhibit-card--gold .knowledge-exhibit-card__action {
  border-color: rgba(232, 166, 80, 0.3);
  background: rgba(255, 247, 230, 0.78);
  color: #c88530;
}

.knowledge-exhibit-card--berry .knowledge-exhibit-card__action {
  border-color: rgba(192, 112, 140, 0.28);
  background: rgba(252, 238, 244, 0.78);
  color: #a84d6a;
}

.knowledge-exhibit-card--amber .knowledge-exhibit-card__action {
  border-color: rgba(224, 152, 72, 0.3);
  background: rgba(255, 243, 229, 0.78);
  color: #c87830;
}
</style>
