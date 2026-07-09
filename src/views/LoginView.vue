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
  <main class="auth-shell">
    <section class="auth-hero auth-panel">
      <div class="auth-hero__badge">Rural Smart Travel Control</div>
      <p class="auth-hero__kicker">乡村文旅实训平台</p>
      <h1>一个入口，分流前台用户与后台管理员。</h1>
      <p class="auth-hero__summary">
        这次把原来的单一登录改成统一认证入口。游客从这里进入推荐平台，管理员从这里进入后台看板，角色清晰，演示也更完整。
      </p>

      <div class="auth-hero__cards">
        <article class="auth-glass-card auth-glass-card--warm">
          <span>用户端</span>
          <strong>推荐首页 / 社区 / AI 助手</strong>
          <p>更适合演示乡村旅游主流程。</p>
        </article>
        <article class="auth-glass-card auth-glass-card--sky">
          <span>管理端</span>
          <strong>账号概览 / 社区巡检 / 运营看板</strong>
          <p>更适合展示后台入口与角色分权。</p>
        </article>
      </div>

      <div class="auth-hero__footer">
        <button type="button" class="ghost-btn" @click="fillDemoAccount('user')">填入用户演示账号</button>
        <button type="button" class="ghost-btn ghost-btn--soft" @click="fillDemoAccount('admin')">填入管理员演示账号</button>
      </div>
    </section>

    <section class="auth-panel auth-panel--form">
      <div class="auth-card">
        <div class="auth-card__topline">
          <p>{{ authMode === 'login' ? currentHero.title : currentRegisterHero.title }}</p>
          <span>{{ authMode === 'login' ? currentHero.summary : currentRegisterHero.summary }}</span>
        </div>

        <div class="auth-switcher" role="tablist" aria-label="认证模式切换">
          <button
            type="button"
            class="auth-switcher__item"
            :class="{ 'auth-switcher__item--active': authMode === 'login' }"
            @click="switchMode('login')"
          >
            登录
          </button>
          <button
            type="button"
            class="auth-switcher__item"
            :class="{ 'auth-switcher__item--active': authMode === 'register' }"
            @click="switchMode('register')"
          >
            注册
          </button>
        </div>

        <div class="auth-role-panel">
          <p>{{ authMode === 'login' ? '选择登录类型' : '选择注册类型' }}</p>
          <div class="auth-role-grid">
            <button
              type="button"
              class="auth-role-card"
              :class="{ 'auth-role-card--active': (authMode === 'login' ? loginRole : registerRole) === 'user' }"
              @click="setRole(authMode, 'user')"
            >
              <span>01</span>
              <strong>用户登录</strong>
              <small>进入现有乡村旅游项目</small>
            </button>
            <button
              type="button"
              class="auth-role-card"
              :class="{ 'auth-role-card--active': (authMode === 'login' ? loginRole : registerRole) === 'admin' }"
              @click="setRole(authMode, 'admin')"
            >
              <span>02</span>
              <strong>管理员登录</strong>
              <small>进入后台管理页面</small>
            </button>
          </div>
        </div>

        <form v-if="authMode === 'login'" class="auth-form" @submit.prevent="handleLogin">
          <label>
            <span>账号</span>
            <input v-model="loginForm.account" type="text" placeholder="请输入账号" />
          </label>

          <label>
            <span>密码</span>
            <input v-model="loginForm.password" type="password" placeholder="请输入密码" />
          </label>

          <p v-if="errorMessage" class="auth-message auth-message--error">{{ errorMessage }}</p>
          <p v-else-if="feedback" class="auth-message auth-message--success">{{ feedback }}</p>

          <button type="submit" class="primary-btn auth-submit">进入{{ loginRole === 'admin' ? '后台' : '平台' }}</button>
        </form>

        <form v-else class="auth-form" @submit.prevent="handleRegister">
          <label>
            <span>昵称</span>
            <input v-model="registerForm.displayName" type="text" placeholder="给这个账号取个名字，可不填" />
          </label>

          <label>
            <span>账号</span>
            <input v-model="registerForm.account" type="text" placeholder="至少 3 个字符" />
          </label>

          <div class="auth-form__split">
            <label>
              <span>密码</span>
              <input v-model="registerForm.password" type="password" placeholder="至少 6 位" />
            </label>
            <label>
              <span>确认密码</span>
              <input v-model="registerForm.confirmPassword" type="password" placeholder="再次输入密码" />
            </label>
          </div>

          <p v-if="errorMessage" class="auth-message auth-message--error">{{ errorMessage }}</p>
          <p v-else-if="feedback" class="auth-message auth-message--success">{{ feedback }}</p>

          <button type="submit" class="primary-btn auth-submit">注册{{ registerRole === 'admin' ? '管理员' : '用户' }}账号</button>
        </form>

        <div class="auth-note-grid">
          <article>
            <span>演示账号</span>
            <strong>用户：traveler01 / 123456</strong>
          </article>
          <article>
            <span>后台账号</span>
            <strong>管理员：admin01 / 123456</strong>
          </article>
        </div>
      </div>
    </section>
  </main>
</template>

<style scoped>
.auth-shell {
  width: min(1240px, calc(100% - 32px));
  min-height: 100vh;
  margin: 0 auto;
  padding: 28px 0;
  display: grid;
  grid-template-columns: minmax(0, 1.1fr) minmax(360px, 0.9fr);
  gap: 22px;
  align-items: stretch;
}

.auth-panel {
  position: relative;
  overflow: hidden;
  border: 1px solid rgba(220, 210, 191, 0.88);
  border-radius: 34px;
  background: rgba(255, 252, 247, 0.92);
  box-shadow: var(--shadow);
}

.auth-panel::before,
.auth-panel::after {
  content: '';
  position: absolute;
  border-radius: 50%;
  pointer-events: none;
}

.auth-panel::before {
  width: 260px;
  height: 260px;
  right: -60px;
  top: -50px;
  background: radial-gradient(circle, rgba(122, 166, 173, 0.18), transparent 70%);
}

.auth-panel::after {
  width: 220px;
  height: 220px;
  left: -50px;
  bottom: -70px;
  background: radial-gradient(circle, rgba(217, 137, 91, 0.16), transparent 72%);
}

.auth-hero,
.auth-card {
  position: relative;
  z-index: 1;
}

.auth-hero {
  display: grid;
  align-content: space-between;
  gap: 1.5rem;
  padding: 2rem;
  background:
    linear-gradient(135deg, rgba(247, 241, 230, 0.76), rgba(255, 252, 247, 0.92)),
    linear-gradient(180deg, rgba(242, 246, 233, 0.92) 0%, rgba(255, 248, 240, 0.88) 100%);
}

.auth-hero__badge {
  display: inline-flex;
  width: fit-content;
  min-height: 38px;
  padding: 0.52rem 0.9rem;
  border-radius: 999px;
  border: 1px solid rgba(220, 210, 191, 0.9);
  background: rgba(255, 253, 249, 0.8);
  color: var(--primary-deep);
  letter-spacing: 0.08em;
}

.auth-hero__kicker,
.auth-card__topline p,
.auth-role-panel p,
.auth-glass-card span,
.auth-note-grid span {
  color: var(--primary);
}

.auth-hero h1 {
  max-width: 10ch;
  margin-top: 0.9rem;
  color: var(--title);
  font-size: clamp(3rem, 5vw, 5rem);
  line-height: 0.96;
}

.auth-hero__summary {
  max-width: 38rem;
  color: var(--text-soft);
  font-size: 1.05rem;
}

.auth-hero__cards,
.auth-role-grid,
.auth-note-grid,
.auth-form__split {
  display: grid;
}

.auth-hero__cards {
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 14px;
}

.auth-glass-card {
  display: grid;
  gap: 0.4rem;
  min-height: 154px;
  padding: 1.1rem;
  border: 1px solid rgba(220, 210, 191, 0.88);
  border-radius: 24px;
  background: rgba(255, 253, 249, 0.78);
  backdrop-filter: blur(10px);
}

.auth-glass-card strong,
.auth-role-card strong,
.auth-card__topline span,
.auth-note-grid strong {
  color: var(--title);
}

.auth-glass-card p,
.auth-role-card small,
.auth-card__topline span {
  color: var(--text-soft);
}

.auth-glass-card--warm {
  background: linear-gradient(180deg, rgba(255, 246, 239, 0.95), rgba(255, 253, 249, 0.78));
}

.auth-glass-card--sky {
  background: linear-gradient(180deg, rgba(236, 246, 247, 0.95), rgba(255, 253, 249, 0.78));
}

.auth-hero__footer {
  display: flex;
  flex-wrap: wrap;
  gap: 0.8rem;
}

.auth-panel--form {
  display: flex;
  align-items: stretch;
}

.auth-card {
  width: 100%;
  padding: 1.9rem;
  display: grid;
  gap: 1.25rem;
}

.auth-switcher {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  padding: 0.3rem;
  border: 1px solid var(--line-soft);
  border-radius: 18px;
  background: rgba(255, 253, 249, 0.74);
}

.auth-switcher__item {
  min-height: 46px;
  border-radius: 14px;
  color: var(--text-soft);
  transition: background-color 0.2s ease, color 0.2s ease, transform 0.2s ease;
}

.auth-switcher__item--active {
  background: rgba(95, 127, 75, 0.12);
  color: var(--primary-deep);
}

.auth-role-panel {
  padding: 1rem;
  border: 1px solid var(--line-soft);
  border-radius: 24px;
  background: rgba(255, 253, 249, 0.74);
}

.auth-role-grid {
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 12px;
  margin-top: 0.8rem;
}

.auth-role-card {
  display: grid;
  gap: 0.28rem;
  min-height: 124px;
  padding: 1rem;
  border: 1px solid var(--line-soft);
  border-radius: 20px;
  background: rgba(255, 253, 249, 0.86);
  text-align: left;
  transition: transform 0.2s ease, border-color 0.2s ease, background-color 0.2s ease;
}

.auth-role-card span {
  color: var(--text-soft);
  font-size: 0.82rem;
}

.auth-role-card--active,
.auth-role-card:hover {
  transform: translateY(-1px);
  border-color: rgba(95, 127, 75, 0.42);
  background: rgba(229, 237, 216, 0.62);
}

.auth-form {
  display: grid;
  gap: 0.95rem;
}

.auth-form label {
  display: grid;
  gap: 0.42rem;
  color: var(--title);
}

.auth-form input {
  min-height: 52px;
  padding: 0 1rem;
  border: 1px solid var(--line);
  border-radius: 16px;
  background: rgba(255, 253, 249, 0.96);
  outline: none;
  transition: border-color 0.2s ease, box-shadow 0.2s ease;
}

.auth-form input:focus {
  border-color: var(--primary);
  box-shadow: 0 0 0 4px rgba(95, 127, 75, 0.12);
}

.auth-form__split {
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 12px;
}

.auth-message {
  padding: 0.85rem 1rem;
  border-radius: 14px;
  font-size: 0.94rem;
}

.auth-message--error {
  background: rgba(182, 94, 79, 0.12);
  color: #9d4a3a;
}

.auth-message--success {
  background: rgba(95, 127, 75, 0.12);
  color: var(--primary-deep);
}

.auth-submit {
  width: 100%;
}

.auth-note-grid {
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 12px;
}

.auth-note-grid article {
  display: grid;
  gap: 0.3rem;
  padding: 0.95rem 1rem;
  border: 1px solid var(--line-soft);
  border-radius: 18px;
  background: rgba(255, 253, 249, 0.78);
}

.ghost-btn--soft {
  border-color: rgba(122, 166, 173, 0.32);
  background: rgba(122, 166, 173, 0.08);
}

@media (max-width: 1100px) {
  .auth-shell {
    grid-template-columns: 1fr;
  }

  .auth-hero h1 {
    max-width: none;
  }
}

@media (max-width: 720px) {
  .auth-shell {
    width: min(100% - 24px, 1240px);
  }

  .auth-panel,
  .auth-glass-card,
  .auth-role-panel,
  .auth-role-card,
  .auth-note-grid article {
    border-radius: 20px;
  }

  .auth-hero,
  .auth-card {
    padding: 1.2rem;
  }

  .auth-hero__cards,
  .auth-role-grid,
  .auth-note-grid,
  .auth-form__split {
    grid-template-columns: 1fr;
  }

  .auth-hero__footer,
  .auth-hero__footer button,
  .auth-submit {
    width: 100%;
  }
}
</style>
