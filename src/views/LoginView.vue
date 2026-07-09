<script setup>
import { computed, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { getDefaultRedirect, loginAccount, registerAccount } from '../utils/auth'

const router = useRouter()

const authMode = ref('login')
const loginRole = ref('user')
const registerRole = ref('user')
const feedback = ref('')
const errorMessage = ref('')

const loginForm = reactive({
  account: '',
  password: '',
})

const registerForm = reactive({
  account: '',
  password: '',
  confirmPassword: '',
  displayName: '',
})

const roleLabels = {
  user: {
    title: '用户登录',
    summary: '进入乡村旅游推荐、社区和 AI 行程助手。',
  },
  admin: {
    title: '管理员登录',
    summary: '进入平台后台，查看账号、社区内容和运营概览。',
  },
}

const currentHero = computed(() => roleLabels[loginRole.value])
const currentRegisterHero = computed(() => roleLabels[registerRole.value])

const switchMode = (mode) => {
  authMode.value = mode
  feedback.value = ''
  errorMessage.value = ''
}

const setRole = (mode, role) => {
  if (mode === 'login') {
    loginRole.value = role
  } else {
    registerRole.value = role
  }
  feedback.value = ''
  errorMessage.value = ''
}

const handleLogin = () => {
  const result = loginAccount({
    account: loginForm.account,
    password: loginForm.password,
    role: loginRole.value,
  })

  if (!result.ok) {
    errorMessage.value = result.message
    feedback.value = ''
    return
  }

  errorMessage.value = ''
  feedback.value = result.message
  router.push(getDefaultRedirect(result.session.role))
}

const handleRegister = () => {
  if (registerForm.password !== registerForm.confirmPassword) {
    errorMessage.value = '两次输入的密码不一致。'
    feedback.value = ''
    return
  }

  const result = registerAccount({
    account: registerForm.account,
    password: registerForm.password,
    role: registerRole.value,
    displayName: registerForm.displayName,
  })

  if (!result.ok) {
    errorMessage.value = result.message
    feedback.value = ''
    return
  }

  loginForm.account = registerForm.account
  loginForm.password = registerForm.password
  loginRole.value = registerRole.value
  registerForm.account = ''
  registerForm.password = ''
  registerForm.confirmPassword = ''
  registerForm.displayName = ''
  errorMessage.value = ''
  feedback.value = `${result.message} 已为你切换到${registerRole.value === 'admin' ? '管理员' : '用户'}登录。`
  authMode.value = 'login'
}


const fillDemoAccount = (role) => {
  loginRole.value = role
  loginForm.account = role === 'admin' ? 'admin01' : 'traveler01'
  loginForm.password = '123456'
  authMode.value = 'login'
  feedback.value = ''
  errorMessage.value = ''
}
</script>

<template>
  <main class="auth-travel-shell">
    <header class="auth-topbar">
      <div class="auth-topbar__brand">
        <span>Rural Smart Travel</span>
        <strong>乡村旅游智慧推荐平台</strong>
        <p>发现乡村之美 · 体验智慧旅行</p>
      </div>
    </header>

    <section class="auth-landscape-card">
      <div class="auth-welcome-panel">
        <div>
          <p class="auth-welcome__kicker">欢迎来到</p>
          <h1>乡村旅游智慧推荐平台</h1>
          <p class="auth-welcome__summary">探索乡村风景，体验智慧旅行新方式</p>
        </div>

        <div class="auth-illustration" aria-hidden="true">
          <div class="auth-illustration__sun"></div>
          <div class="auth-illustration__mountain auth-illustration__mountain--far"></div>
          <div class="auth-illustration__mountain auth-illustration__mountain--near"></div>
          <div class="auth-illustration__road"></div>
          <div class="auth-illustration__house"></div>
          <div class="auth-illustration__tree auth-illustration__tree--left"></div>
          <div class="auth-illustration__tree auth-illustration__tree--right"></div>
        </div>

        <div class="auth-feature-grid">
          <article>
            <span>♣</span>
            <strong>智能推荐</strong>
            <p>AI 为你推荐最适合的乡村目的地</p>
          </article>
          <article>
            <span>⌖</span>
            <strong>个性定制</strong>
            <p>定制专属行程，享受个性体验</p>
          </article>
          <article>
            <span>◈</span>
            <strong>乡村探索</strong>
            <p>发现更多美丽乡村和地域文化</p>
          </article>
          <article>
            <span>♡</span>
            <strong>安心出行</strong>
            <p>优质服务保障，让旅程更安心</p>
          </article>
        </div>
      </div>

      <div class="auth-form-card">
        <div class="auth-tabs" role="tablist" aria-label="登录注册切换">
          <button
            type="button"
            :class="['auth-tab', { 'auth-tab--active': authMode === 'login' && loginRole === 'user' }]"
            @click="switchMode('login'); setRole('login', 'user')"
          >
            用户登录
          </button>
          <button
            type="button"
            :class="['auth-tab', { 'auth-tab--active': authMode === 'register' }]"
            @click="switchMode('register'); setRole('register', 'user')"
          >
            用户注册
          </button>
          <button
            type="button"
            :class="['auth-tab', { 'auth-tab--active': authMode === 'login' && loginRole === 'admin' }]"
            @click="switchMode('login'); setRole('login', 'admin')"
          >
            管理员登录
          </button>
        </div>

        <form v-if="authMode === 'login'" class="auth-form" @submit.prevent="handleLogin">
          <label>
            <span>账号</span>
            <div class="auth-input-wrap">
              <i>♙</i>
              <input v-model="loginForm.account" type="text" placeholder="请输入手机号/用户名" />
            </div>
          </label>

          <label>
            <span>密码</span>
            <div class="auth-input-wrap">
              <i>▧</i>
              <input v-model="loginForm.password" type="password" placeholder="请输入密码" />
            </div>
          </label>

          <div class="auth-form__assist">
            <label class="auth-check"><input type="checkbox" /> <span>记住我</span></label>
            <button type="button" @click="fillDemoAccount(loginRole)">忘记密码？</button>
          </div>

          <p v-if="errorMessage" class="auth-message auth-message--error">{{ errorMessage }}</p>
          <p v-else-if="feedback" class="auth-message auth-message--success">{{ feedback }}</p>

          <button type="submit" class="auth-submit-btn">登录</button>

          <div class="auth-social-block">
            <span>其他登录方式</span>
            <div>
              <button type="button" @click="fillDemoAccount('user')">微</button>
              <button type="button" @click="fillDemoAccount('user')">云</button>
              <button type="button" @click="fillDemoAccount('admin')">管</button>
            </div>
          </div>
        </form>

        <form v-else class="auth-form" @submit.prevent="handleRegister">
          <label>
            <span>昵称</span>
            <div class="auth-input-wrap">
              <i>♙</i>
              <input v-model="registerForm.displayName" type="text" placeholder="给这个账号取个名字，可不填" />
            </div>
          </label>

          <label>
            <span>账号</span>
            <div class="auth-input-wrap">
              <i>◎</i>
              <input v-model="registerForm.account" type="text" placeholder="至少 3 个字符" />
            </div>
          </label>

          <label>
            <span>密码</span>
            <div class="auth-input-wrap">
              <i>▧</i>
              <input v-model="registerForm.password" type="password" placeholder="至少 6 位" />
            </div>
          </label>

          <label>
            <span>确认密码</span>
            <div class="auth-input-wrap">
              <i>✓</i>
              <input v-model="registerForm.confirmPassword" type="password" placeholder="再次输入密码" />
            </div>
          </label>

          <p v-if="errorMessage" class="auth-message auth-message--error">{{ errorMessage }}</p>
          <p v-else-if="feedback" class="auth-message auth-message--success">{{ feedback }}</p>

          <button type="submit" class="auth-submit-btn">立即注册</button>
        </form>

        <label class="auth-agreement">
          <input type="checkbox" checked />
          <span>我已阅读并同意《用户协议》和《隐私政策》</span>
        </label>
      </div>
    </section>
  </main>
</template>

<style scoped>
.auth-travel-shell {
  position: relative;
  min-height: 100vh;
  overflow: hidden;
  padding: 30px clamp(20px, 5vw, 70px) 48px;
  background:
    radial-gradient(circle at 12% 82%, rgba(255, 253, 249, 0.86) 0 130px, transparent 132px),
    linear-gradient(180deg, rgba(255, 253, 249, 0.86), rgba(241, 245, 231, 0.58)),
    linear-gradient(135deg, rgba(225, 235, 205, 0.92), rgba(255, 247, 238, 0.84));
}

.auth-travel-shell::before,
.auth-travel-shell::after {
  content: '';
  position: absolute;
  left: 0;
  right: 0;
  bottom: 0;
  pointer-events: none;
}

.auth-travel-shell::before {
  height: 45%;
  background:
    radial-gradient(ellipse at 12% 92%, rgba(67, 99, 62, 0.34) 0 18%, transparent 19%),
    radial-gradient(ellipse at 36% 98%, rgba(95, 127, 75, 0.32) 0 24%, transparent 25%),
    radial-gradient(ellipse at 76% 96%, rgba(67, 99, 62, 0.28) 0 26%, transparent 27%),
    linear-gradient(180deg, transparent 0%, rgba(95, 127, 75, 0.2) 56%, rgba(67, 99, 62, 0.32) 100%);
  clip-path: polygon(0 35%, 10% 24%, 22% 38%, 34% 18%, 46% 40%, 57% 27%, 70% 48%, 84% 24%, 100% 39%, 100% 100%, 0 100%);
}

.auth-travel-shell::after {
  height: 32%;
  background:
    radial-gradient(ellipse at 8% 88%, rgba(255, 253, 249, 0.42) 0 13%, transparent 14%),
    radial-gradient(ellipse at 92% 82%, rgba(255, 253, 249, 0.38) 0 16%, transparent 17%);
  opacity: 0.85;
}

.auth-topbar,
.auth-landscape-card {
  position: relative;
  z-index: 1;
}

.auth-topbar {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 24px;
  margin-bottom: 42px;
}

.auth-topbar__brand {
  display: grid;
  gap: 0.35rem;
}

.auth-topbar__brand span {
  color: var(--primary);
  font-size: 0.78rem;
  font-weight: 900;
  letter-spacing: 0.22em;
  text-transform: uppercase;
}

.auth-topbar__brand strong {
  color: var(--title);
  font-size: clamp(1.55rem, 2.8vw, 2.25rem);
  font-weight: 900;
  line-height: 1.15;
}

.auth-topbar__brand p {
  color: var(--text-soft);
  font-weight: 700;
}


.auth-landscape-card {
  width: min(880px, 100%);
  margin: 0 auto;
  display: grid;
  grid-template-columns: minmax(0, 1.05fr) minmax(340px, 0.95fr);
  gap: clamp(28px, 5vw, 66px);
  align-items: stretch;
  padding: clamp(1.35rem, 3vw, 2rem);
  border: 1px solid rgba(220, 210, 191, 0.82);
  border-radius: 28px;
  background: rgba(255, 253, 249, 0.78);
  box-shadow: 0 28px 70px rgba(77, 92, 58, 0.16);
  backdrop-filter: blur(16px);
}

.auth-welcome-panel {
  display: grid;
  align-content: center;
  gap: 1.6rem;
  min-height: 460px;
  padding: clamp(1rem, 2.6vw, 2rem);
}

.auth-welcome__kicker {
  color: var(--title);
  font-size: clamp(1.35rem, 2.4vw, 2rem);
  font-weight: 900;
}

.auth-welcome-panel h1 {
  margin-top: 0.35rem;
  color: var(--primary-deep);
  font-size: clamp(1.7rem, 3vw, 2.45rem);
  font-weight: 900;
  line-height: 1.25;
}

.auth-welcome__summary {
  margin-top: 1.1rem;
  color: var(--text-soft);
  font-weight: 700;
}

.auth-illustration {
  position: relative;
  height: 138px;
  overflow: hidden;
}

.auth-illustration__sun {
  position: absolute;
  left: 16%;
  top: 18px;
  width: 48px;
  height: 48px;
  border-radius: 50%;
  background: rgba(217, 137, 91, 0.22);
}

.auth-illustration__mountain {
  position: absolute;
  left: 0;
  right: 0;
  bottom: 8px;
  height: 84px;
  background: rgba(122, 166, 173, 0.14);
  clip-path: polygon(0 100%, 18% 54%, 32% 76%, 48% 38%, 64% 72%, 82% 44%, 100% 100%);
}

.auth-illustration__mountain--near {
  bottom: 0;
  height: 72px;
  background: rgba(95, 127, 75, 0.18);
  clip-path: polygon(0 100%, 20% 68%, 36% 78%, 52% 48%, 66% 76%, 80% 62%, 100% 100%);
}

.auth-illustration__road {
  position: absolute;
  left: 36%;
  bottom: -3px;
  width: 28%;
  height: 72px;
  background: rgba(245, 241, 230, 0.9);
  clip-path: polygon(40% 0, 60% 0, 100% 100%, 0 100%);
}

.auth-illustration__house {
  position: absolute;
  left: 47%;
  bottom: 34px;
  width: 48px;
  height: 30px;
  background: rgba(255, 253, 249, 0.92);
  border: 1px solid rgba(95, 127, 75, 0.22);
}

.auth-illustration__house::before {
  content: '';
  position: absolute;
  left: -7px;
  right: -7px;
  top: -19px;
  height: 22px;
  background: #8b6f52;
  clip-path: polygon(50% 0, 100% 100%, 0 100%);
}

.auth-illustration__tree {
  position: absolute;
  bottom: 30px;
  width: 18px;
  height: 52px;
  background: linear-gradient(180deg, var(--primary), var(--primary-deep));
  clip-path: polygon(50% 0, 88% 36%, 68% 36%, 100% 70%, 62% 70%, 62% 100%, 38% 100%, 38% 70%, 0 70%, 32% 36%, 12% 36%);
}

.auth-illustration__tree--left { left: 42%; }
.auth-illustration__tree--right { left: 60%; transform: scale(1.15); }

.auth-feature-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 1rem;
}

.auth-feature-grid article {
  display: grid;
  justify-items: center;
  gap: 0.36rem;
  text-align: center;
}

.auth-feature-grid span {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 42px;
  height: 42px;
  border-radius: 50%;
  background: rgba(255, 253, 249, 0.92);
  color: var(--primary);
  box-shadow: 0 10px 22px rgba(77, 92, 58, 0.08);
}

.auth-feature-grid strong {
  color: var(--title);
  font-size: 0.9rem;
  font-weight: 900;
}

.auth-feature-grid p {
  color: var(--text-soft);
  font-size: 0.76rem;
  line-height: 1.45;
}

.auth-form-card {
  display: grid;
  align-content: center;
  gap: 1.1rem;
  padding: clamp(1.1rem, 2.6vw, 1.75rem);
  border: 1px solid rgba(220, 210, 191, 0.82);
  border-radius: 20px;
  background: rgba(255, 253, 249, 0.78);
  box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.74);
}

.auth-tabs {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 0.4rem;
  min-height: 46px;
  padding: 0.28rem;
  border-radius: 14px;
  background: rgba(245, 241, 230, 0.62);
}

.auth-tab {
  border-radius: 12px;
  color: var(--text-soft);
  font-size: 0.88rem;
  font-weight: 900;
}

.auth-tab--active {
  background: rgba(255, 253, 249, 0.94);
  color: var(--primary);
  box-shadow: 0 8px 18px rgba(77, 92, 58, 0.08);
}

.auth-form {
  display: grid;
  gap: 0.95rem;
}

.auth-form label {
  display: grid;
  gap: 0.45rem;
  color: var(--text-soft);
  font-size: 0.9rem;
  font-weight: 800;
}

.auth-input-wrap {
  display: grid;
  grid-template-columns: 34px minmax(0, 1fr);
  align-items: center;
  min-height: 44px;
  padding: 0 0.75rem;
  border: 1px solid rgba(220, 210, 191, 0.9);
  border-radius: 8px;
  background: rgba(255, 253, 249, 0.9);
}

.auth-input-wrap i {
  color: var(--text-soft);
  font-style: normal;
}

.auth-input-wrap input {
  width: 100%;
  border: 0;
  outline: none;
  background: transparent;
  color: var(--title);
  font: inherit;
}

.auth-input-wrap:focus-within {
  border-color: rgba(95, 127, 75, 0.42);
  box-shadow: 0 0 0 3px rgba(95, 127, 75, 0.09);
}

.auth-form__assist {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 1rem;
  color: var(--text-soft);
  font-size: 0.85rem;
}

.auth-check {
  display: inline-flex !important;
  grid-auto-flow: column;
  align-items: center;
  gap: 0.42rem !important;
  font-weight: 500 !important;
}

.auth-check input {
  width: 14px;
  height: 14px;
}

.auth-form__assist button {
  color: var(--text-soft);
}

.auth-submit-btn {
  min-height: 46px;
  border-radius: 8px;
  background: var(--primary);
  color: #fffdf9;
  font-weight: 900;
  box-shadow: 0 14px 26px rgba(95, 127, 75, 0.22);
}

.auth-message {
  padding: 0.75rem 0.85rem;
  border-radius: 10px;
  font-size: 0.88rem;
}

.auth-message--error {
  background: rgba(182, 94, 79, 0.12);
  color: #9d4a3a;
}

.auth-message--success {
  background: rgba(95, 127, 75, 0.12);
  color: var(--primary-deep);
}

.auth-social-block {
  display: grid;
  justify-items: center;
  gap: 0.8rem;
  padding-top: 0.85rem;
  border-top: 1px solid var(--line-soft);
  color: var(--text-soft);
  font-size: 0.85rem;
}

.auth-social-block div {
  display: flex;
  gap: 1rem;
}

.auth-social-block button {
  width: 42px;
  height: 42px;
  border-radius: 50%;
  background: rgba(229, 237, 216, 0.72);
  color: var(--primary);
  font-weight: 900;
}

.auth-agreement {
  display: flex;
  align-items: center;
  gap: 0.45rem;
  color: var(--text-soft);
  font-size: 0.78rem;
}

@media (max-width: 980px) {
  .auth-landscape-card {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 700px) {
  .auth-travel-shell {
    padding: 18px 14px 32px;
  }

  .auth-topbar {
    flex-direction: column;
    margin-bottom: 24px;
  }

  .auth-feature-grid,
  .auth-tabs {
    grid-template-columns: 1fr 1fr;
  }

  .auth-landscape-card {
    padding: 1rem;
    border-radius: 22px;
  }

  .auth-welcome-panel {
    min-height: auto;
  }
}
</style>
