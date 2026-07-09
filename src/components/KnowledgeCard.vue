<script setup>
const props = defineProps({
  card: {
    type: Object,
    required: true,
  },
})
</script>

<template>
  <article class="fraud-card scenic-card">
    <div class="fraud-card__poster scenic-card__poster" :class="[`fraud-card__poster--${card.illustration}`, { 'fraud-card__poster--photo': card.image }]">
      <div class="poster-badge">{{ card.tag }}</div>

      <img v-if="card.image" :src="card.image" :alt="card.title" class="poster-image" />

      <svg v-else-if="card.illustration === 'brush'" viewBox="0 0 240 140" class="poster-svg" aria-hidden="true">
        <circle cx="50" cy="46" r="15" fill="#f2c66d" />
        <path d="M18 104c20-26 44-38 72-36 26 1 48 11 68 30" fill="#9fc48d" />
        <path d="M120 112c20-34 48-50 90-48v48" fill="#6f9f72" opacity="0.85" />
        <rect x="92" y="78" width="34" height="22" rx="8" fill="#e8efe2" />
      </svg>

      <svg v-else-if="card.illustration === 'service'" viewBox="0 0 240 140" class="poster-svg" aria-hidden="true">
        <path d="M16 98c24-24 52-38 78-38 31 0 55 14 74 38" fill="#a6c9a3" />
        <path d="M130 112c12-34 34-56 70-66v66" fill="#739f71" />
        <path d="M66 54h32l8 14H58z" fill="#d68b56" />
        <rect x="68" y="68" width="28" height="18" rx="6" fill="#fff7ef" />
      </svg>

      <svg v-else-if="card.illustration === 'loan'" viewBox="0 0 240 140" class="poster-svg" aria-hidden="true">
        <rect x="28" y="66" width="70" height="36" rx="12" fill="#d08f60" />
        <rect x="114" y="60" width="80" height="42" rx="14" fill="#c97d4e" />
        <path d="M10 112h220" stroke="#769e6a" stroke-width="10" stroke-linecap="round" />
        <path d="M26 92c28-22 54-32 78-28 16 2 34 11 50 28" fill="#b1d2a6" />
      </svg>

      <svg v-else-if="card.illustration === 'game'" viewBox="0 0 240 140" class="poster-svg" aria-hidden="true">
        <circle cx="60" cy="56" r="18" fill="#f0b95b" />
        <circle cx="106" cy="56" r="18" fill="#f28f64" />
        <circle cx="152" cy="56" r="18" fill="#8fc06d" />
        <rect x="32" y="86" width="164" height="22" rx="11" fill="#9cc27e" />
        <path d="M24 112h186" stroke="#6c9661" stroke-width="10" stroke-linecap="round" />
      </svg>

      <svg v-else-if="card.illustration === 'friend'" viewBox="0 0 240 140" class="poster-svg" aria-hidden="true">
        <path d="M24 110c20-34 44-50 74-50 32 0 56 14 78 42" fill="#9dc49a" />
        <path d="M146 112c12-22 30-36 54-42" stroke="#6c9564" stroke-width="10" stroke-linecap="round" />
        <rect x="92" y="72" width="24" height="18" rx="6" fill="#d28f61" />
        <rect x="118" y="78" width="18" height="14" rx="5" fill="#f2e6d8" />
      </svg>

      <svg v-else viewBox="0 0 240 140" class="poster-svg" aria-hidden="true">
        <path d="M18 108c28-30 60-42 96-38 34 4 60 18 86 38" fill="#a9cc95" />
        <rect x="84" y="70" width="64" height="26" rx="10" fill="#d58c58" />
        <rect x="96" y="82" width="14" height="14" rx="4" fill="#fff7ef" />
        <rect x="122" y="82" width="14" height="14" rx="4" fill="#fff7ef" />
      </svg>
    </div>

    <div class="fraud-card__body scenic-card__body">
      <div class="fraud-card__meta scenic-card__meta">
        <span>{{ card.level }}</span>
        <strong>{{ card.title }}</strong>
      </div>

      <div class="fraud-card__section scenic-card__section">
        <h3>亮点介绍</h3>
        <p>{{ card.caseText }}</p>
      </div>

      <div class="fraud-card__section fraud-card__section--tip scenic-card__section--tip">
        <h3>游玩建议</h3>
        <p>{{ card.tip }}</p>
      </div>
    </div>
  </article>
</template>