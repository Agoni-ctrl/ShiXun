<script setup>
import { computed, nextTick, onBeforeUnmount, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import AppHeader from '../components/AppHeader.vue'
import { clearSession } from '../utils/auth'

const router = useRouter()

const STORAGE_KEY = 'rural_tour_chat_history'
const API_URL = '/chat'

const suggestionCards = [
  '周末自驾去哪里比较轻松？',
  '带小朋友适合去哪些乡村景点？',
  '想住民宿加采摘，怎么安排一天？',
  '雨天还能去哪些室内或半室外项目？',
]

const starterReply = [
  {
    role: 'assistant',
    text: '你好，我是乡村旅游 AI 助手。你可以告诉我出发地、天数、人数、预算，或者直接说想去古村、民宿、采摘、亲子、露营哪一类目的地。',
    timestamp: Date.now(),
  },
]

const chatHistory = ref([])
const currentChatId = ref(null)
const messages = ref([])
const inputMessage = ref('')
const isTyping = ref(false)
const messagesContainer = ref(null)
const inputRef = ref(null)
const currentTheme = ref('default')
const showClearModal = ref(false)

const todayChats = computed(() => {
  const today = new Date().toDateString()
  return chatHistory.value.filter((chat) => new Date(chat.timestamp).toDateString() === today)
})

const previousChats = computed(() => {
  const today = new Date().toDateString()
  return chatHistory.value.filter((chat) => new Date(chat.timestamp).toDateString() !== today)
})

const createEmptyChat = () => ({
  id: Date.now() + Math.floor(Math.random() * 1000),
  title: '新的对话',
  messages: [...starterReply],
  timestamp: Date.now(),
})

const loadChatHistory = () => {
  const saved = localStorage.getItem(STORAGE_KEY)
  if (!saved) return

  try {
    chatHistory.value = JSON.parse(saved)
  } catch {
    chatHistory.value = []
  }
}

const saveChatHistory = () => {
  localStorage.setItem(STORAGE_KEY, JSON.stringify(chatHistory.value))
}

const syncCurrentChat = () => {
  if (!currentChatId.value) return

  const index = chatHistory.value.findIndex((chat) => chat.id === currentChatId.value)
  if (index === -1) return

  const firstUserMessage = messages.value.find((message) => message.role === 'user')
  chatHistory.value[index] = {
    ...chatHistory.value[index],
    messages: [...messages.value],
    title: firstUserMessage?.text?.slice(0, 18) || '新的对话',
    timestamp: Date.now(),
  }
  saveChatHistory()
}

const startNewChat = () => {
  syncCurrentChat()
  const chat = createEmptyChat()
  chatHistory.value.unshift(chat)
  currentChatId.value = chat.id
  messages.value = [...chat.messages]
  saveChatHistory()
  nextTick(() => {
    inputRef.value?.focus()
    scrollToBottom()
  })
}

const switchChat = (chatId) => {
  syncCurrentChat()
  const target = chatHistory.value.find((chat) => chat.id === chatId)
  if (!target) return

  currentChatId.value = chatId
  messages.value = [...target.messages]
  nextTick(() => scrollToBottom())
}


const clearCurrentConversation = () => {
  showClearModal.value = true
}

const confirmClearConversation = () => {
  showClearModal.value = false
  messages.value = [...starterReply]
  inputMessage.value = ''
  isTyping.value = false
  if (currentChatId.value) {
    const index = chatHistory.value.findIndex((chat) => chat.id === currentChatId.value)
    if (index !== -1) {
      chatHistory.value[index] = {
        ...chatHistory.value[index],
        title: '新的对话',
        messages: [...starterReply],
        timestamp: Date.now(),
      }
      saveChatHistory()
    }
  }
  nextTick(() => {
    autoResize()
    scrollToBottom()
  })
}

const cancelClearConversation = () => {
  showClearModal.value = false
}

const switchTheme = (theme) => {
  currentTheme.value = theme
}
const deleteChat = (chatId) => {
  chatHistory.value = chatHistory.value.filter((chat) => chat.id !== chatId)

  if (currentChatId.value === chatId) {
    if (chatHistory.value.length > 0) {
      currentChatId.value = chatHistory.value[0].id
      messages.value = [...chatHistory.value[0].messages]
    } else {
      const chat = createEmptyChat()
      chatHistory.value = [chat]
      currentChatId.value = chat.id
      messages.value = [...chat.messages]
    }
  }

  saveChatHistory()
  nextTick(() => scrollToBottom())
}

const scrollToBottom = () => {
  nextTick(() => {
    if (messagesContainer.value) {
      messagesContainer.value.scrollTop = messagesContainer.value.scrollHeight
    }
  })
}

const autoResize = () => {
  if (!inputRef.value) return
  inputRef.value.style.height = 'auto'
  inputRef.value.style.height = `${Math.min(inputRef.value.scrollHeight, 180)}px`
}

const formatTime = (timestamp) => {
  return new Date(timestamp).toLocaleTimeString('zh-CN', {
    hour: '2-digit',
    minute: '2-digit',
  })
}

const delay = (ms) => new Promise((resolve) => setTimeout(resolve, ms))

const readStreamChunk = (rawChunk) => {
  const normalized = rawChunk.replace(/\r/g, '')
  const lines = normalized.split('\n').filter(Boolean)
  const pieces = []

  for (const line of lines) {
    if (line === '[DONE]' || line === 'data: [DONE]') {
      continue
    }

    if (line.startsWith('data:')) {
      const payload = line.slice(5).trim()
      if (!payload) continue

      try {
        const parsed = JSON.parse(payload)
        pieces.push(parsed.reply || parsed.content || parsed.message || parsed.delta || parsed.text || '')
      } catch {
        pieces.push(payload)
      }
      continue
    }

    try {
      const parsed = JSON.parse(line)
      pieces.push(parsed.reply || parsed.content || parsed.message || parsed.delta || parsed.text || '')
    } catch {
      pieces.push(line)
    }
  }

  return pieces.join('')
}

const appendAssistantTextByChar = async (messageIndex, fullText) => {
  let currentText = ''

  for (const char of fullText) {
    currentText += char
    messages.value[messageIndex].text = currentText
    await nextTick()
    await delay(18)
    scrollToBottom()
  }
}

const collectAssistantReply = async (response) => {
  const contentType = response.headers.get('content-type') || ''

  if (!response.body || contentType.includes('application/json')) {
    const data = await response.json()
    return data.reply || data.message || data.content || '暂时没有获取到回复，请稍后再试。'
  }

  const reader = response.body.getReader()
  const decoder = new TextDecoder('utf-8')
  let buffer = ''
  let replyText = ''

  while (true) {
    const { value, done } = await reader.read()
    if (done) break

    buffer += decoder.decode(value, { stream: true })

    const segments = buffer.split('\n\n')
    buffer = segments.pop() || ''

    for (const segment of segments) {
      const text = readStreamChunk(segment)
      if (!text) continue
      replyText += text
    }
  }

  const finalText = readStreamChunk(buffer)
  if (finalText) {
    replyText += finalText
  }

  if (!replyText.trim()) {
    replyText = '暂时没有获取到回复，请稍后再试。'
  }

  return replyText
}

const sendQuickQuestion = (text) => {
  inputMessage.value = text
  sendMessage()
}

const extractApiError = async (response) => {
  const fallback = `API request failed: ${response.status}`

  try {
    const data = await response.clone().json()
    return data.error || data.message || fallback
  } catch {
    return fallback
  }
}

const sendMessage = async () => {
  const content = inputMessage.value.trim()
  if (!content || isTyping.value) return

  const userMessage = {
    role: 'user',
    text: content,
    timestamp: Date.now(),
  }

  messages.value.push(userMessage)
  inputMessage.value = ''
  autoResize()
  scrollToBottom()
  isTyping.value = true

  try {
    const response = await fetch(API_URL, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        message: content,
        history: messages.value.map((item) => ({
          role: item.role,
          content: item.text,
        })),
      }),
    })

    if (!response.ok) {
      throw new Error(await extractApiError(response))
    }

    const replyText = await collectAssistantReply(response)
    isTyping.value = false

    const assistantMessage = {
      role: 'assistant',
      text: '',
      timestamp: Date.now(),
    }
    messages.value.push(assistantMessage)
    const assistantMessageIndex = messages.value.length - 1
    scrollToBottom()
    await appendAssistantTextByChar(assistantMessageIndex, replyText)

    syncCurrentChat()
  } catch (error) {
    console.error('AI API 调用失败:', error)
    isTyping.value = false
    messages.value.push({
      role: 'assistant',
      text: `AI service unavailable: ${error.message || 'Please try again later.'}`,
      timestamp: Date.now(),
    })
    syncCurrentChat()
    scrollToBottom()
  }
}

const logout = () => {
  clearSession()
  router.push('/login')
}

onMounted(() => {
  loadChatHistory()

  if (chatHistory.value.length > 0) {
    currentChatId.value = chatHistory.value[0].id
    messages.value = [...chatHistory.value[0].messages]
  } else {
    const chat = createEmptyChat()
    chatHistory.value = [chat]
    currentChatId.value = chat.id
    messages.value = [...chat.messages]
    saveChatHistory()
  }

  nextTick(() => {
    inputRef.value?.focus()
    autoResize()
    scrollToBottom()
  })
})

onBeforeUnmount(() => {
  syncCurrentChat()
})
</script>

<template>
  <main class="assistant-shell assistant-scroll-shell" :class="`assistant-theme--${currentTheme}`">
    <AppHeader @logout="logout" />

    <section class="assistant-studio">
      <header class="assistant-studio__header">
        <p>与 AI 助手交流，探索乡村旅行灵感</p>
        <h1>乡旅智能助手</h1>
        <div class="assistant-theme-bar" aria-label="主题切换">
          <span>主题：</span>
          <button
            type="button"
            class="assistant-theme-btn"
            :class="{ 'assistant-theme-btn--active': currentTheme === 'default' }"
            @click="switchTheme('default')"
          >默认主题</button>
          <button
            type="button"
            class="assistant-theme-btn"
            :class="{ 'assistant-theme-btn--active': currentTheme === 'elegant' }"
            @click="switchTheme('elegant')"
          >雅致主题</button>
          <button
            type="button"
            class="assistant-theme-btn"
            :class="{ 'assistant-theme-btn--active': currentTheme === 'classical' }"
            @click="switchTheme('classical')"
          >古韵主题</button>
          <button type="button" class="assistant-clear-btn" @click="clearCurrentConversation">清空对话</button>
        </div>
      </header>

      <section class="assistant-chat-scroll">
        <div class="assistant-history-strip" aria-label="历史对话">
          <button type="button" class="assistant-new-chat-pill" @click="startNewChat">新建对话</button>
          <button
            v-for="chat in todayChats"
            :key="chat.id"
            type="button"
            class="assistant-history-pill"
            :class="{ 'assistant-history-pill--active': currentChatId === chat.id }"
            @click="switchChat(chat.id)"
          >
            <span>{{ chat.title }}</span>
            <i @click.stop="deleteChat(chat.id)">×</i>
          </button>
          <button
            v-for="chat in previousChats.slice(0, 3)"
            :key="chat.id"
            type="button"
            class="assistant-history-pill"
            :class="{ 'assistant-history-pill--active': currentChatId === chat.id }"
            @click="switchChat(chat.id)"
          >
            <span>{{ chat.title }}</span>
            <i @click.stop="deleteChat(chat.id)">×</i>
          </button>
        </div>

        <div ref="messagesContainer" class="assistant-messages-panel">
          <article
            v-for="(message, index) in messages"
            :key="index"
            class="assistant-message-line"
            :class="message.role === 'assistant' ? 'assistant-message-line--assistant' : 'assistant-message-line--user'"
          >
            <div class="assistant-message-mark">{{ message.role === 'assistant' ? '乡' : '我' }}</div>
            <div class="assistant-message-content">
              <div class="assistant-message-bubble">
                <p>{{ message.text }}</p>
              </div>
              <span class="assistant-message-time">{{ formatTime(message.timestamp) }}</span>
            </div>
          </article>

          <article v-if="isTyping" class="assistant-message-line assistant-message-line--assistant">
            <div class="assistant-message-mark">乡</div>
            <div class="assistant-typing-indicator">
              <span></span>
              <span></span>
              <span></span>
            </div>
          </article>
        </div>

        <footer class="assistant-compose-panel">
          <div class="assistant-question-row">
            <span>您可能想问：</span>
            <button v-for="item in suggestionCards" :key="item" type="button" class="assistant-question-chip" @click="sendQuickQuestion(item)">
              {{ item }}
            </button>
          </div>

          <div class="assistant-input-panel">
            <textarea
              ref="inputRef"
              v-model="inputMessage"
              class="assistant-textarea"
              rows="1"
              placeholder="请输入您的问题..."
              @input="autoResize"
              @keydown.enter.prevent="sendMessage"
            ></textarea>
            <button type="button" class="primary-btn assistant-send-btn" :disabled="!inputMessage.trim() || isTyping" @click="sendMessage">发送</button>
          </div>

          <p class="assistant-footnote">乡旅智能助手基于对话上下文，为您提供相关知识解答</p>
        </footer>
      </section>
    </section>

    <Teleport to="body">
      <div v-if="showClearModal" class="assistant-modal-overlay" @click.self="cancelClearConversation">
        <div class="assistant-modal-card">
          <div class="assistant-modal-icon">
            <span>⚠</span>
          </div>
          <h2 class="assistant-modal-title">清空对话</h2>
          <p class="assistant-modal-desc">确定要清空当前对话吗？此操作无法撤销，对话内容将被永久清除。</p>
          <div class="assistant-modal-actions">
            <button type="button" class="assistant-modal-btn assistant-modal-btn--cancel" @click="cancelClearConversation">取消</button>
            <button type="button" class="assistant-modal-btn assistant-modal-btn--confirm" @click="confirmClearConversation">确认清空</button>
          </div>
        </div>
      </div>
    </Teleport>
  </main>
</template>
<style scoped>
.assistant-scroll-shell {
  width: min(1180px, calc(100% - 32px));
  margin: 0 auto;
  padding: 28px 0 52px;
}

.assistant-studio {
  overflow: hidden;
  border: 1px solid rgba(220, 210, 191, 0.82);
  border-radius: 10px;
  background:
    linear-gradient(45deg, rgba(95, 127, 75, 0.025) 25%, transparent 25%) 0 0 / 42px 42px,
    rgba(255, 253, 249, 0.86);
  box-shadow: 0 22px 50px rgba(77, 92, 58, 0.1);
}

.assistant-studio__header {
  display: grid;
  justify-items: center;
  gap: 0.75rem;
  padding: 2rem 1.4rem 1.2rem;
  border-bottom: 1px solid var(--line-soft);
  text-align: center;
}

.assistant-studio__header p {
  justify-self: start;
  color: var(--text-soft);
  font-size: 0.98rem;
}

.assistant-studio__header h1 {
  color: var(--primary-deep);
  font-family: 'STKaiti', 'KaiTi', 'Songti SC', serif;
  font-size: clamp(2rem, 4vw, 3rem);
  font-weight: 800;
  letter-spacing: 0.18em;
  line-height: 1.1;
}

.assistant-theme-bar {
  width: 100%;
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 0.75rem;
  padding-top: 0.85rem;
  border-top: 1px dashed var(--line-soft);
  color: var(--text-soft);
}

.assistant-theme-btn,
.assistant-clear-btn,
.assistant-history-pill,
.assistant-new-chat-pill,
.assistant-question-chip {
  min-height: 38px;
  padding: 0.45rem 0.86rem;
  border: 1px solid var(--line-soft);
  border-radius: 8px;
  background: rgba(245, 241, 230, 0.72);
  color: var(--text-soft);
  font-weight: 700;
}

.assistant-theme-btn--active {
  border-color: rgba(95, 127, 75, 0.38);
  background: var(--primary-deep);
  color: #fffdf9;
}

.assistant-clear-btn {
  margin-left: auto;
  background: transparent;
}

.assistant-chat-scroll {
  display: grid;
  grid-template-rows: auto minmax(420px, 54vh) auto;
}

.assistant-history-strip {
  display: flex;
  flex-wrap: wrap;
  gap: 0.65rem;
  padding: 0.9rem 1.4rem;
  border-bottom: 1px solid var(--line-soft);
}

.assistant-new-chat-pill {
  border-color: rgba(95, 127, 75, 0.32);
  color: var(--primary-deep);
}

.assistant-history-pill {
  display: inline-flex;
  align-items: center;
  gap: 0.6rem;
  max-width: 210px;
}

.assistant-history-pill span {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.assistant-history-pill i {
  color: var(--text-soft);
  font-style: normal;
}

.assistant-history-pill--active {
  border-color: rgba(95, 127, 75, 0.38);
  background: rgba(229, 237, 216, 0.82);
  color: var(--primary-deep);
}

.assistant-messages-panel {
  display: grid;
  align-content: start;
  gap: 1.25rem;
  overflow-y: auto;
  padding: 1.55rem 2rem;
  background: rgba(245, 241, 230, 0.34);
}

.assistant-message-line {
  display: grid;
  grid-template-columns: 42px minmax(0, 1fr);
  gap: 0.9rem;
  max-width: 78%;
}

.assistant-message-line--user {
  justify-self: end;
  grid-template-columns: minmax(0, 1fr) 42px;
}

.assistant-message-line--user .assistant-message-mark {
  order: 2;
}

.assistant-message-line--user .assistant-message-content {
  order: 1;
  display: grid;
  justify-items: end;
}

.assistant-message-mark {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 42px;
  height: 42px;
  border-radius: 8px;
  background: rgba(95, 127, 75, 0.78);
  color: #fffdf9;
  font-family: 'STKaiti', 'KaiTi', serif;
  font-size: 1.35rem;
  box-shadow: 0 10px 22px rgba(77, 92, 58, 0.12);
}

.assistant-message-bubble {
  padding: 1rem 1.15rem;
  border: 1px solid var(--line-soft);
  border-radius: 10px;
  background: rgba(255, 253, 249, 0.82);
  color: var(--text);
  line-height: 1.85;
  box-shadow: 0 14px 30px rgba(77, 92, 58, 0.07);
}

.assistant-message-line--user .assistant-message-bubble {
  background: rgba(229, 237, 216, 0.86);
}

.assistant-message-time {
  display: block;
  margin-top: 0.35rem;
  color: var(--text-soft);
  font-size: 0.85rem;
}

.assistant-typing-indicator {
  display: inline-flex;
  gap: 0.35rem;
  width: fit-content;
  padding: 0.9rem 1rem;
  border-radius: 10px;
  background: rgba(255, 253, 249, 0.82);
}

.assistant-typing-indicator span {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: var(--primary);
  animation: assistant-dot 1s infinite ease-in-out;
}

.assistant-typing-indicator span:nth-child(2) { animation-delay: 0.15s; }
.assistant-typing-indicator span:nth-child(3) { animation-delay: 0.3s; }

@keyframes assistant-dot {
  0%, 80%, 100% { opacity: 0.35; transform: translateY(0); }
  40% { opacity: 1; transform: translateY(-3px); }
}

.assistant-compose-panel {
  display: grid;
  gap: 0.9rem;
  padding: 1.2rem 1.4rem 1rem;
  border-top: 1px solid var(--line-soft);
  background: rgba(255, 253, 249, 0.78);
}

.assistant-question-row {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 0.7rem;
  color: var(--text-soft);
}

.assistant-question-chip {
  border-radius: 999px;
  background: rgba(255, 247, 241, 0.78);
}

.assistant-input-panel {
  display: grid;
  grid-template-columns: minmax(0, 1fr) 96px;
  gap: 0.8rem;
}

.assistant-textarea {
  width: 100%;
  min-height: 64px;
  max-height: 180px;
  padding: 1.15rem 1.2rem;
  border: 1px solid var(--line);
  border-radius: 8px;
  background: rgba(255, 253, 249, 0.94);
  color: var(--text);
  outline: none;
  resize: none;
  line-height: 1.6;
}

.assistant-textarea:focus {
  border-color: rgba(95, 127, 75, 0.46);
  box-shadow: 0 0 0 4px rgba(95, 127, 75, 0.1);
}

.assistant-send-btn {
  min-height: 64px;
  border-radius: 8px;
}

.assistant-send-btn:disabled {
  cursor: not-allowed;
  opacity: 0.55;
}

.assistant-footnote {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 1rem;
  color: var(--text-soft);
  font-size: 0.9rem;
  text-align: center;
}

.assistant-footnote::before,
.assistant-footnote::after {
  content: '';
  width: 56px;
  height: 1px;
  background: linear-gradient(90deg, transparent, var(--line));
}

.assistant-footnote::after {
  background: linear-gradient(90deg, var(--line), transparent);
}

@media (max-width: 820px) {
  .assistant-chat-scroll {
    grid-template-rows: auto minmax(360px, 52vh) auto;
  }

  .assistant-message-line {
    max-width: 100%;
  }

  .assistant-input-panel {
    grid-template-columns: 1fr;
  }

  .assistant-clear-btn {
    margin-left: 0;
  }
}

@media (max-width: 640px) {
  .assistant-scroll-shell {
    width: min(100% - 24px, 1180px);
  }

  .assistant-studio__header,
  .assistant-messages-panel,
  .assistant-compose-panel,
  .assistant-history-strip {
    padding-left: 1rem;
    padding-right: 1rem;
  }
}

/* ===== 主题样式 ===== */

/* 雅致主题 */
.assistant-theme--elegant {
  --assistant-primary: #6b7b8d;
  --assistant-primary-deep: #4a5868;
  --assistant-accent: #e8ecf1;
  --assistant-accent-soft: #f0f3f7;
  --assistant-bg: rgba(248, 250, 252, 0.86);
  --assistant-panel-bg: rgba(245, 247, 250, 0.78);
  --assistant-border: rgba(189, 198, 207, 0.82);
  --assistant-shadow: 0 22px 50px rgba(74, 88, 104, 0.1);
  --assistant-message-mark-bg: rgba(107, 123, 141, 0.78);
  --assistant-user-bubble-bg: rgba(232, 236, 241, 0.86);
  --assistant-active-bg: rgba(232, 236, 241, 0.82);
}

.assistant-theme--elegant .assistant-studio {
  background:
    linear-gradient(45deg, rgba(107, 123, 141, 0.025) 25%, transparent 25%) 0 0 / 42px 42px,
    var(--assistant-bg);
  border-color: var(--assistant-border);
  box-shadow: var(--assistant-shadow);
}

.assistant-theme--elegant .assistant-studio__header h1 {
  color: var(--assistant-primary-deep);
}

.assistant-theme--elegant .assistant-message-mark {
  background: var(--assistant-message-mark-bg);
}

.assistant-theme--elegant .assistant-message-line--user .assistant-message-bubble {
  background: var(--assistant-user-bubble-bg);
}

.assistant-theme--elegant .assistant-messages-panel {
  background: rgba(232, 236, 241, 0.34);
}

.assistant-theme--elegant .assistant-theme-btn--active {
  border-color: rgba(107, 123, 141, 0.38);
  background: var(--assistant-primary-deep);
}

.assistant-theme--elegant .assistant-new-chat-pill {
  border-color: rgba(107, 123, 141, 0.32);
  color: var(--assistant-primary-deep);
}

.assistant-theme--elegant .assistant-history-pill--active {
  border-color: rgba(107, 123, 141, 0.38);
  background: var(--assistant-active-bg);
  color: var(--assistant-primary-deep);
}

.assistant-theme--elegant .assistant-send-btn {
  background: var(--assistant-primary);
}

.assistant-theme--elegant .assistant-send-btn:hover {
  background: var(--assistant-primary-deep);
}

.assistant-theme--elegant .assistant-textarea:focus {
  border-color: rgba(107, 123, 141, 0.46);
  box-shadow: 0 0 0 4px rgba(107, 123, 141, 0.1);
}

.assistant-theme--elegant .assistant-typing-indicator span {
  background: var(--assistant-primary);
}

/* 古韵主题 */
.assistant-theme--classical {
  --assistant-primary: #b8860b;
  --assistant-primary-deep: #8b6914;
  --assistant-accent: #f5e6c8;
  --assistant-accent-soft: #faf3e6;
  --assistant-bg: rgba(253, 250, 242, 0.86);
  --assistant-panel-bg: rgba(250, 245, 235, 0.78);
  --assistant-border: rgba(210, 190, 160, 0.82);
  --assistant-shadow: 0 22px 50px rgba(139, 105, 20, 0.1);
  --assistant-message-mark-bg: rgba(184, 134, 11, 0.78);
  --assistant-user-bubble-bg: rgba(245, 230, 200, 0.86);
  --assistant-active-bg: rgba(245, 230, 200, 0.82);
}

.assistant-theme--classical .assistant-studio {
  background:
    linear-gradient(45deg, rgba(184, 134, 11, 0.025) 25%, transparent 25%) 0 0 / 42px 42px,
    var(--assistant-bg);
  border-color: var(--assistant-border);
  box-shadow: var(--assistant-shadow);
}

.assistant-theme--classical .assistant-studio__header h1 {
  color: var(--assistant-primary-deep);
  font-family: 'STKaiti', 'KaiTi', 'Songti SC', serif;
}

.assistant-theme--classical .assistant-message-mark {
  background: var(--assistant-message-mark-bg);
}

.assistant-theme--classical .assistant-message-line--user .assistant-message-bubble {
  background: var(--assistant-user-bubble-bg);
}

.assistant-theme--classical .assistant-messages-panel {
  background: rgba(245, 230, 200, 0.34);
}

.assistant-theme--classical .assistant-theme-btn--active {
  border-color: rgba(184, 134, 11, 0.38);
  background: var(--assistant-primary-deep);
}

.assistant-theme--classical .assistant-new-chat-pill {
  border-color: rgba(184, 134, 11, 0.32);
  color: var(--assistant-primary-deep);
}

.assistant-theme--classical .assistant-history-pill--active {
  border-color: rgba(184, 134, 11, 0.38);
  background: var(--assistant-active-bg);
  color: var(--assistant-primary-deep);
}

.assistant-theme--classical .assistant-send-btn {
  background: var(--assistant-primary);
}

.assistant-theme--classical .assistant-send-btn:hover {
  background: var(--assistant-primary-deep);
}

.assistant-theme--classical .assistant-textarea:focus {
  border-color: rgba(184, 134, 11, 0.46);
  box-shadow: 0 0 0 4px rgba(184, 134, 11, 0.1);
}

.assistant-theme--classical .assistant-typing-indicator span {
  background: var(--assistant-primary);
}

/* ===== 清空对话弹框 ===== */

.assistant-modal-overlay {
  position: fixed;
  inset: 0;
  z-index: 1000;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(0, 0, 0, 0.38);
  backdrop-filter: blur(6px);
  animation: assistant-modal-fade-in 0.22s ease;
}

@keyframes assistant-modal-fade-in {
  from { opacity: 0; }
  to { opacity: 1; }
}

.assistant-modal-card {
  width: min(420px, calc(100% - 48px));
  display: grid;
  justify-items: center;
  gap: 1rem;
  padding: 2rem 2rem 1.75rem;
  border: 1px solid rgba(220, 210, 191, 0.82);
  border-radius: 20px;
  background: rgba(255, 253, 249, 0.94);
  box-shadow: 0 28px 70px rgba(77, 92, 58, 0.18);
  backdrop-filter: blur(16px);
  animation: assistant-modal-slide-up 0.28s ease;
}

@keyframes assistant-modal-slide-up {
  from {
    opacity: 0;
    transform: translateY(24px) scale(0.96);
  }
  to {
    opacity: 1;
    transform: translateY(0) scale(1);
  }
}

.assistant-modal-icon {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 56px;
  height: 56px;
  border-radius: 50%;
  background: rgba(255, 193, 7, 0.16);
}

.assistant-modal-icon span {
  font-size: 1.6rem;
  font-style: normal;
}

.assistant-modal-title {
  color: var(--title);
  font-size: 1.25rem;
  font-weight: 900;
}

.assistant-modal-desc {
  color: var(--text-soft);
  font-size: 0.92rem;
  line-height: 1.65;
  text-align: center;
}

.assistant-modal-actions {
  display: flex;
  gap: 0.85rem;
  width: 100%;
  margin-top: 0.35rem;
}

.assistant-modal-btn {
  flex: 1;
  min-height: 44px;
  border-radius: 10px;
  font-weight: 800;
  font-size: 0.95rem;
  transition: transform 0.2s ease, box-shadow 0.2s ease;
}

.assistant-modal-btn:hover {
  transform: translateY(-1px);
}

.assistant-modal-btn--cancel {
  border: 1px solid var(--line-soft);
  background: rgba(245, 241, 230, 0.72);
  color: var(--text-soft);
}

.assistant-modal-btn--cancel:hover {
  background: rgba(236, 228, 213, 0.82);
}

.assistant-modal-btn--confirm {
  background: #b65e4f;
  color: #fffdf9;
  box-shadow: 0 10px 22px rgba(182, 94, 79, 0.22);
}

.assistant-modal-btn--confirm:hover {
  background: #9d4a3a;
}

/* 雅致主题弹框适配 */
.assistant-theme--elegant .assistant-modal-card {
  border-color: rgba(189, 198, 207, 0.82);
  background: rgba(248, 250, 252, 0.94);
  box-shadow: 0 28px 70px rgba(74, 88, 104, 0.18);
}

.assistant-theme--elegant .assistant-modal-btn--cancel {
  border-color: rgba(189, 198, 207, 0.72);
  background: rgba(232, 236, 241, 0.72);
  color: #4a5868;
}

.assistant-theme--elegant .assistant-modal-btn--cancel:hover {
  background: rgba(220, 226, 232, 0.82);
}

.assistant-theme--elegant .assistant-modal-btn--confirm {
  background: #b65e4f;
  color: #fffdf9;
}

/* 古韵主题弹框适配 */
.assistant-theme--classical .assistant-modal-card {
  border-color: rgba(210, 190, 160, 0.82);
  background: rgba(253, 250, 242, 0.94);
  box-shadow: 0 28px 70px rgba(139, 105, 20, 0.18);
}

.assistant-theme--classical .assistant-modal-btn--cancel {
  border-color: rgba(210, 190, 160, 0.72);
  background: rgba(245, 230, 200, 0.72);
  color: #8b6914;
}

.assistant-theme--classical .assistant-modal-btn--cancel:hover {
  background: rgba(235, 218, 185, 0.82);
}

.assistant-theme--classical .assistant-modal-btn--confirm {
  background: #b65e4f;
  color: #fffdf9;
}
</style>
