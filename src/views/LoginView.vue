<script setup>
import { reactive, ref } from 'vue'
import { useRouter } from 'vue-router'

const router = useRouter()

const form = reactive({
  account: '',
  password: '',
})

const errorMessage = ref('')

const handleLogin = () => {
  if (!form.account.trim() || !form.password.trim()) {
    errorMessage.value = '请输入账号和密码后再登录。'
    return
  }

  localStorage.setItem(
    'rural-tour-user',
    JSON.stringify({
      account: form.account,
      loginAt: Date.now(),
    }),
  )

  errorMessage.value = ''
  router.push('/home')
}

const fillDemoAccount = () => {
  form.account = 'traveler01'
  form.password = '123456'
  errorMessage.value = ''
}
</script>

<template>
  <main class="login-shell">
    <section class="login-panel login-panel--intro">
      <p class="eyebrow">Rural Smart Travel</p>
      <h1>乡村旅游智慧推荐平台</h1>
      <p class="intro-text">
        面向游客与运营人员的乡村旅游入口，集中展示特色村落、出游推荐、路线规划与本地活动信息。
      </p>

      <div class="intro-card">
        <h2>平台核心内容</h2>
        <ul>
          <li>热门乡村景点与四季推荐</li>
          <li>民宿、美食、采摘和亲子活动指引</li>
          <li>AI 行程助手与本地服务整合</li>
        </ul>
      </div>

      <div class="intro-note">
        <span></span>
        <p>整体风格改为自然、亲和、轻度政务化，适合做乡村文旅类实训展示平台。</p>
      </div>
    </section>

    <section class="login-panel login-panel--form">
      <div class="form-card">
        <div class="form-heading">
          <p>平台登录</p>
          <h2>进入推荐首页</h2>
        </div>

        <form class="login-form" @submit.prevent="handleLogin">
          <label>
            <span>账号</span>
            <input v-model="form.account" type="text" placeholder="请输入账号" />
          </label>

          <label>
            <span>密码</span>
            <input v-model="form.password" type="password" placeholder="请输入密码" />
          </label>

          <p v-if="errorMessage" class="error-text">{{ errorMessage }}</p>

          <button type="submit" class="primary-btn">登录平台</button>
          <button type="button" class="ghost-btn" @click="fillDemoAccount">填入演示账号</button>
        </form>

        <div class="tips-box">
          <p>演示说明</p>
          <span>当前为实训项目原型，输入任意非空账号和密码即可进入平台。</span>
        </div>
      </div>
    </section>
  </main>
</template>
