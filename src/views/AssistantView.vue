<script setup>
import { computed, nextTick, onBeforeUnmount, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import AppHeader from '../components/AppHeader.vue'
import { clearSession } from '../utils/auth'

const router = useRouter()

const STORAGE_KEY = 'rural_tour_chat_history'
const API_URL = 'http://localhost:5005/chat'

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
      throw new Error(`API request failed: ${response.status}`)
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
      text: '暂时无法连接 AI 服务。请确认本地接口已启动，或稍后再试。',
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
  <main class="assistant-shell">
    <AppHeader @logout="logout" />

    <section class="assistant-layout">
      <aside class="assistant-sidebar">
        <div class="assistant-brand-card">
          <span class="assistant-label">AI问答界面</span>
          <h2>和 AI 聊聊，定制乡村旅行</h2>
          <p>输入出发地、天数、人数、预算或偏好的玩法，AI 会帮你整理更合适的出游建议。</p>
          <button type="button" class="primary-btn assistant-new-chat" @click="startNewChat">新建对话</button>
        </div>

        <div class="assistant-suggestions">
          <h3>推荐提问</h3>
          <button v-for="item in suggestionCards" :key="item" type="button" class="suggestion-chip" @click="sendQuickQuestion(item)">
            {{ item }}
          </button>
        </div>

        <div class="assistant-history-panel">
          <div class="history-section">
            <p class="history-title">今天</p>
            <button
              v-for="chat in todayChats"
              :key="chat.id"
              type="button"
              class="history-item"
              :class="{ 'history-item--active': currentChatId === chat.id }"
              @click="switchChat(chat.id)"
            >
              <span>{{ chat.title }}</span>
              <i class="history-delete" @click.stop="deleteChat(chat.id)">×</i>
            </button>
          </div>

          <div v-if="previousChats.length" class="history-section">
            <p class="history-title">更早</p>
            <button
              v-for="chat in previousChats"
              :key="chat.id"
              type="button"
              class="history-item"
              :class="{ 'history-item--active': currentChatId === chat.id }"
              @click="switchChat(chat.id)"
            >
              <span>{{ chat.title }}</span>
              <i class="history-delete" @click.stop="deleteChat(chat.id)">×</i>
            </button>
          </div>
        </div>
      </aside>

      <section class="assistant-chat-panel">
        <div class="assistant-chat-header">
          <div>
            <span class="assistant-status-dot"></span>
            <strong>乡村旅游 AI 助手</strong>
          </div>
          <p>已接入本地 AI 接口，支持打字机效果显示回复内容。</p>
        </div>

        <div ref="messagesContainer" class="assistant-messages">
          <article
            v-for="(message, index) in messages"
            :key="index"
            class="message-row"
            :class="message.role === 'assistant' ? 'message-row--assistant' : 'message-row--user'"
          >
            <div class="message-avatar">{{ message.role === 'assistant' ? 'AI' : '我' }}</div>
            <div>
              <div class="message-bubble">
                <p>{{ message.text }}</p>
              </div>
              <span class="message-time">{{ formatTime(message.timestamp) }}</span>
            </div>
          </article>

          <article v-if="isTyping" class="message-row message-row--assistant">
            <div class="message-avatar">AI</div>
            <div class="typing-indicator">
              <span></span>
              <span></span>
              <span></span>
            </div>
          </article>
        </div>

        <div class="assistant-input-bar">
          <textarea
            ref="inputRef"
            v-model="inputMessage"
            class="assistant-textarea"
            rows="1"
            placeholder="输入你的问题，例如：适合亲子采摘的一日游路线"
            @input="autoResize"
            @keydown.enter.prevent="sendMessage"
          ></textarea>
          <button type="button" class="primary-btn" :disabled="!inputMessage.trim() || isTyping" @click="sendMessage">发送</button>
        </div>
      </section>
    </section>
  </main>
</template>