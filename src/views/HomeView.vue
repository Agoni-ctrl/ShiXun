<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import AppHeader from '../components/AppHeader.vue'
import { clearSession } from '../utils/auth'
import heroBackground from '../assets/community/home-hero.png'
import featuredCover from '../assets/community/featured-today.png'

const router = useRouter()
const searchKeyword = ref('')

const hotTags = ['采摘体验', '古村漫游', '亲子游', '民宿体验', '周末短途']

const featuredSpot = {
  tag: '山野慢居',
  title: '溪畔村落与田园风光，适合放慢脚步住进乡野',
  desc: '顺着田埂、溪流和村舍慢慢走，感受山水环抱中的宁静日常，收获更松弛的周末乡村旅行体验。',
  path: '/knowledge',
}

const logout = () => {
  clearSession()
  router.push('/login')
}

const goTo = (path) => {
  router.push(path)
}

const submitSearch = () => {
  const keyword = searchKeyword.value.trim()
  router.push({
    path: '/knowledge',
    query: keyword ? { keyword } : {},
  })
}
</script>

<template>
  <section class="hero" :style="{ '--hero-bg': `url(${heroBackground})` }">
    <main class="home">
      <AppHeader @logout="logout" />
    </main>

    <div class="hero__body">
      <div class="hero__inner">
        <div class="hero__content">
          <div class="hero__copy">
            <p class="hero__kicker">发现乡村之美，体验智慧旅行</p>
            <h1 class="hero__title">
              <span>寻山野乡居</span>
              <span>遇美好村落</span>
            </h1>
            <p class="hero__sub">
              从田野、村落与山水之间，找到更适合你的乡村旅居目的地。
            </p>

            <div class="hero__searchWrap">
              <div class="hero__search">
                <input
                  v-model="searchKeyword"
                  type="text"
                  class="hero__search-input"
                  placeholder="搜索乡村、景点、民宿或体验活动..."
                  @keyup.enter="submitSearch"
                />
                <button class="hero__search-btn" @click="submitSearch">
                  搜索
                </button>
              </div>

              <div class="hero__tags">
                <span class="hero__tags-label">热门搜索：</span>
                <button
                  v-for="tag in hotTags"
                  :key="tag"
                  type="button"
                  class="hero__tag"
                  @click="searchKeyword = tag; submitSearch()"
                >
                  {{ tag }}
                </button>
              </div>
            </div>
          </div>

          <aside class="hero__feature">
            <div class="hero__feature-head">
              <span class="hero__feature-dot"></span>
              <strong>今日精选</strong>
            </div>
            <div class="hero__feature-card">
              <img class="hero__feature-image" :src="featuredCover" alt="今日精选乡村风景" />
              <span class="hero__feature-tag">{{ featuredSpot.tag }}</span>
              <h2 class="hero__feature-title">{{ featuredSpot.title }}</h2>
              <p class="hero__feature-desc">{{ featuredSpot.desc }}</p>
              <button class="hero__feature-btn" @click="goTo(featuredSpot.path)">
                查看详情
              </button>
            </div>
          </aside>
        </div>
      </div>
    </div>
  </section>
</template>

<style scoped>
.home {
  position: relative;
  z-index: 2;
  width: min(1200px, 100%);
  margin: 0 auto;
  padding: 20px 16px 0;
}

.hero {
  position: relative;
  overflow: hidden;
  width: 100%;
  min-height: 100vh;
  margin-top: 0;
  padding: 0;
  background-image:
    linear-gradient(90deg, rgba(243, 248, 239, 0.72) 0%, rgba(243, 248, 239, 0.48) 34%, rgba(243, 248, 239, 0.14) 62%, rgba(243, 248, 239, 0.08) 100%),
    linear-gradient(180deg, rgba(24, 44, 28, 0.06) 0%, rgba(24, 44, 28, 0.14) 100%),
    var(--hero-bg);
  background-size: cover;
  background-position: center;
}

.hero__body {
  position: relative;
  z-index: 1;
  padding: 48px 0 56px;
  min-height: max(540px, calc(100vh - 110px));
  display: flex;
  align-items: center;
}

.hero::before {
  content: '';
  position: absolute;
  inset: 0;
  background:
    radial-gradient(circle at 16% 70%, rgba(255, 248, 214, 0.22), transparent 24%),
    linear-gradient(180deg, rgba(255, 255, 255, 0.03), rgba(255, 255, 255, 0));
  backdrop-filter: blur(1.5px);
}

.hero::after {
  content: '';
  position: absolute;
  inset: 0;
  background: linear-gradient(180deg, rgba(255, 255, 255, 0.02), rgba(240, 247, 235, 0.12));
  pointer-events: none;
}

.hero__inner {
  position: relative;
  z-index: 1;
  width: min(1200px, calc(100% - 32px));
  height: 100%;
  margin: 0 auto;
  padding: 0 16px;
  box-sizing: border-box;
}

.hero__content {
  display: grid;
  grid-template-columns: minmax(0, 1.25fr) minmax(300px, 380px);
  align-items: center;
  gap: 36px;
}

.hero__copy {
  max-width: 640px;
  padding: 0;
}

.hero__kicker {
  margin: 0 0 18px;
  font-size: 1rem;
  line-height: 1.7;
  color: #51684a;
  letter-spacing: 0.08em;
  text-shadow: 0 2px 14px rgba(255, 255, 255, 0.2);
}

.hero__title {
  font-family: 'STKaiti', 'KaiTi', 'Noto Serif SC', 'Source Han Serif SC', serif;
  display: grid;
  gap: 4px;
  margin: 0;
  font-size: clamp(3rem, 5vw, 4.8rem);
  font-weight: 800;
  line-height: 1.12;
  color: #203222;
  letter-spacing: 0.04em;
  text-shadow: 0 6px 22px rgba(255, 255, 255, 0.24);
}

.hero__sub {
  margin: 20px 0 28px;
  max-width: 560px;
  font-size: 1.05rem;
  color: #415541;
  line-height: 1.8;
  text-shadow: 0 2px 10px rgba(255, 255, 255, 0.18);
}

.hero__searchWrap {
  display: grid;
  gap: 16px;
  width: min(100%, 560px);
}

.hero__search {
  display: flex;
  align-items: center;
  gap: 12px;
  width: 100%;
  padding: 10px;
  border: 1px solid rgba(255, 255, 255, 0.72);
  border-radius: 999px;
  background: rgba(255, 252, 247, 0.84);
  box-shadow: 0 14px 30px rgba(84, 115, 65, 0.12);
  backdrop-filter: blur(10px);
}

.hero__search-input {
  flex: 1;
  min-width: 0;
  border: none;
  background: transparent;
  padding: 0 14px;
  font-size: 0.98rem;
  color: #334733;
  outline: none;
}

.hero__search-input::placeholder {
  color: #93a28c;
}

.hero__search-btn {
  min-width: 112px;
  min-height: 48px;
  padding: 0 28px;
  border: none;
  border-radius: 999px;
  background: #5f7f4b;
  color: #fffdf9;
  font-size: 0.95rem;
  font-weight: 700;
  cursor: pointer;
  transition: background 0.2s ease, transform 0.2s ease, box-shadow 0.2s ease;
  box-shadow: 0 8px 20px rgba(95, 127, 75, 0.28);
}

.hero__search-btn:hover {
  background: #4a6339;
  transform: translateY(-1px);
}

.hero__tags {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 10px;
  padding: 12px 14px;
  border: 1px solid rgba(255, 255, 255, 0.55);
  border-radius: 20px;
  background: rgba(255, 255, 255, 0.42);
  backdrop-filter: blur(8px);
}

.hero__tags-label {
  font-size: 0.92rem;
  color: #5f715a;
}

.hero__tag {
  padding: 8px 14px;
  border: 1px solid rgba(125, 149, 110, 0.18);
  border-radius: 999px;
  background: rgba(255, 255, 255, 0.68);
  color: #506448;
  font-size: 0.88rem;
  cursor: pointer;
  transition: all 0.2s ease;
}

.hero__tag:hover {
  background: rgba(255, 255, 255, 0.94);
  color: #385130;
}

.hero__feature {
  justify-self: end;
  width: 100%;
  max-width: 380px;
  padding: 18px;
  border: 1px solid rgba(255, 255, 255, 0.42);
  border-radius: 28px;
  background: rgba(255, 255, 255, 0.24);
  backdrop-filter: blur(14px);
  box-shadow: 0 22px 40px rgba(52, 83, 47, 0.14);
}

.hero__feature-head {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 14px;
  color: #244024;
}

.hero__feature-dot {
  width: 10px;
  height: 10px;
  border-radius: 50%;
  background: linear-gradient(135deg, #6e964b, #8db960);
  box-shadow: 0 0 0 6px rgba(110, 150, 75, 0.12);
}

.hero__feature-card {
  position: relative;
  padding: 12px 12px 14px;
  border-radius: 22px;
  background: rgba(255, 255, 255, 0.74);
}

.hero__feature-image {
  display: block;
  width: 100%;
  height: 210px;
  object-fit: cover;
  border-radius: 18px;
  margin-bottom: 12px;
}

.hero__feature-tag {
  position: absolute;
  top: 24px;
  right: 24px;
  padding: 6px 12px;
  border-radius: 999px;
  background: rgba(255, 154, 72, 0.9);
  color: #fff;
  font-size: 0.78rem;
  font-weight: 700;
}

.hero__feature-title {
  margin: 0 0 8px;
  font-size: 1.35rem;
  line-height: 1.34;
  color: #243321;
}

.hero__feature-desc {
  margin: 0 0 12px;
  font-size: 0.94rem;
  line-height: 1.65;
  color: #5a6f59;
}

.hero__feature-btn {
  border: none;
  padding: 0;
  background: none;
  color: #5f7f4b;
  font-size: 0.95rem;
  font-weight: 700;
  cursor: pointer;
}

@media (max-width: 900px) {
  .hero__body {
    min-height: max(500px, calc(100vh - 100px));
    padding: 28px 0 32px;
  }

  .hero__content {
    grid-template-columns: 1fr;
  }

  .hero__copy {
    max-width: none;
  }

  .hero__feature {
    justify-self: stretch;
    max-width: none;
  }
}

@media (max-width: 540px) {
  .home {
    padding: 12px 12px 0;
  }

  .hero__body {
    min-height: auto;
    padding: 18px 0 22px;
  }

  .hero__inner {
    width: min(100%, calc(100% - 24px));
    padding: 0 12px;
  }

  .hero__title {
    font-size: clamp(2.4rem, 12vw, 3.4rem);
  }

  .hero__sub {
    font-size: 0.96rem;
    margin-bottom: 22px;
  }

  .hero__search {
    flex-direction: column;
    width: 100%;
    border-radius: 24px;
    padding: 12px;
  }

  .hero__search-input,
  .hero__search-btn {
    width: 100%;
    min-height: 46px;
  }

  .hero__search-input {
    padding: 0 6px;
  }

  .hero__tags {
    padding: 12px;
    border-radius: 18px;
  }

  .hero__feature-image {
    height: 180px;
  }
}
</style>