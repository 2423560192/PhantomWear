<!--
  交流室页面
  作用：用户实时交流平台，分享创作心得
  功能：
  - 聊天室列表展示
  - 加入/退出聊天室
  - 实时消息发送和接收
  - 消息历史记录
-->
<template>
  <div class="chat-container">
    <!-- 页面标题区域 -->
    <div class="page-header">
      <div class="header-content">
        <h1 class="page-title">
          <span class="title-icon">💬</span>
          交流室
        </h1>
        <p class="page-subtitle">实时交流，分享创作心得</p>
      </div>
    </div>

    <!-- 主内容区域 -->
    <div class="chat-content-wrapper">
      <!-- 左侧聊天室列表 -->
      <div class="section-card rooms-section">
        <div class="section-header">
          <div class="section-title-wrapper">
            <h2 class="section-title">聊天室列表</h2>
          </div>
        </div>
        <div class="sidebar-content">
          <el-empty 
            v-if="!loadingRooms && rooms.length === 0" 
            description="暂无聊天室"
            :image-size="80"
          />
          <el-skeleton v-else-if="loadingRooms" :rows="6" animated />
          <div v-else class="rooms-list">
            <div
              v-for="room in rooms"
              :key="room.id"
              @click="selectRoom(room)"
              class="room-item"
              :class="{ active: currentRoom && currentRoom.id === room.id }"
            >
              <div class="room-icon">
                <el-icon><Message /></el-icon>
              </div>
              <div class="room-info">
                <div class="room-name">{{ room.name }}</div>
                <div class="room-desc">{{ room.description || '暂无描述' }}</div>
              </div>
              <div v-if="currentRoom && currentRoom.id === room.id" class="room-indicator"></div>
            </div>
          </div>
        </div>
      </div>

      <!-- 右侧聊天区域 -->
      <div class="section-card chat-section">
        <div class="section-header">
          <div class="section-title-wrapper">
            <h2 class="section-title">
              <el-icon v-if="currentRoom" class="title-icon-inline"><ChatLineRound /></el-icon>
              {{ currentRoom?.name || '请选择聊天室' }}
            </h2>
            <p class="section-subtitle">{{ currentRoom?.description || '从左侧选择一个聊天室开始交流' }}</p>
          </div>
          <div class="header-status">
            <div v-if="onlineCount !== null" class="online-count-badge">
              <el-icon><User /></el-icon>
              <span>{{ onlineCount }}人在线</span>
            </div>
            <div v-if="socketStatus" class="status-badge" :class="socketStatus">
              <div class="status-dot"></div>
              <span>{{ socketStatus === 'connected' ? '已连接' : '连接中' }}</span>
            </div>
          </div>
        </div>

        <!-- 消息区域 -->
        <div class="chat-messages" ref="messageContainer">
          <el-skeleton v-if="loadingMessages" :rows="4" animated />
          <template v-else>
            <div
              v-for="item in messages"
              :key="item.id"
              class="message-wrapper"
              :class="{ 'message-own': item.user?.username === userStore.user?.username }"
            >
              <div class="message-avatar">
                <div class="avatar-circle">
                  {{ (item.user?.username || 'U').charAt(0).toUpperCase() }}
                </div>
              </div>
              <div class="message-content-wrapper">
                <div class="message-header">
                  <span class="message-username">{{ item.user?.username || '未知用户' }}</span>
                  <span class="message-time">{{ formatDate(item.created_at) }}</span>
                </div>
                <div class="message-bubble" :class="{ 'bubble-own': item.user?.username === userStore.user?.username }">
                  <!-- 图片消息 -->
                  <template v-if="item.message_type === 'image' && item.metadata?.image_url">
                    <el-image
                      :src="item.metadata.image_url"
                      fit="cover"
                      class="message-image"
                      :preview-src-list="[item.metadata.image_url]"
                    />
                    <!-- 只有在有真实说明文字时才显示说明，过滤掉占位的“[图片]” -->
                    <div
                      v-if="item.metadata?.text || (item.content && item.content !== '[图片]')"
                      class="message-image-caption"
                    >
                      {{ item.metadata?.text || (item.content !== '[图片]' ? item.content : '') }}
                    </div>
                  </template>
                  <!-- 文本消息 -->
                  <template v-else>
                    {{ item.content }}
                  </template>
                </div>
              </div>
            </div>
            <div v-if="messages.length === 0 && currentRoom" class="empty-messages">
              <el-empty description="暂无消息，快来抢沙发~" :image-size="120" />
            </div>
          </template>
        </div>

        <!-- 输入区域 -->
        <div class="chat-input-area">
          <div class="input-wrapper">
            <!-- 已选图片预览 -->
            <div v-if="imagePreviewUrl" class="image-preview-row">
              <div class="image-preview-box">
                <el-image
                  :src="imagePreviewUrl"
                  fit="cover"
                  class="image-preview-thumb"
                  :preview-src-list="[imagePreviewUrl]"
                />
                <button class="image-preview-remove" @click="clearImage">
                  <el-icon><Close /></el-icon>
                </button>
              </div>
              <span class="image-preview-tip">已选择图片，发送时将一并发送</span>
            </div>

            <el-input
              ref="messageInputRef"
              v-model="message"
              placeholder="输入消息..."
              type="textarea"
              :rows="1"
              :autosize="{ minRows: 1, maxRows: 6 }"
              :disabled="!userStore.user || !currentRoom"
              @keydown.enter="handleEnterKey"
              @input="handleInput"
              class="message-input"
              resize="none"
            />
            <div class="input-footer">
              <div class="input-hint-group">
                <EmojiPicker
                  :disabled="!userStore.user || !currentRoom"
                  @select="handleEmojiSelect"
                  class="emoji-picker-wrapper"
                />
                <!-- 图片选择 -->
                <div class="image-upload-wrapper">
                  <input
                    ref="imageInputRef"
                    type="file"
                    accept="image/*"
                    class="hidden-file-input"
                    @change="handleImageChange"
                  />
                  <el-button
                    text
                    :disabled="!userStore.user || !currentRoom"
                    @click="triggerImageSelect"
                    class="image-upload-button"
                  >
                    <el-icon><Picture /></el-icon>
                    <span>图片</span>
                  </el-button>
                </div>
                <div class="input-hint">
                  <el-icon v-if="userStore.user" class="hint-icon"><Promotion /></el-icon>
                  <span>{{ userStore.user ? '按 Enter 发送，Shift + Enter 换行' : '请先登录后发送消息' }}</span>
                </div>
              </div>
              <el-button 
                type="primary" 
                :disabled="!currentRoom || !userStore.user || (!message.trim() && !imageFile)" 
                @click="sendMessage"
                class="send-button"
              >
                <el-icon><Promotion /></el-icon>
                <span>发送</span>
              </el-button>
            </div>
          </div>
          <div v-if="!userStore.user" class="login-prompt">
            <el-button text type="primary" @click="$router.push('/login')" class="login-link">
              <el-icon><User /></el-icon>
              <span>登录后即可发送消息</span>
            </el-button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onBeforeUnmount, watch, nextTick } from 'vue'
import dayjs from 'dayjs'
import { ElMessage } from 'element-plus'
import { ChatDotRound, Message, ChatLineRound, Promotion, User, Picture, Close } from '@element-plus/icons-vue'
import api from '../api'
import { useUserStore } from '../stores/user'
import EmojiPicker from '../components/EmojiPicker.vue'

const userStore = useUserStore()

const rooms = ref([])
const loadingRooms = ref(false)
const loadingMessages = ref(false)
const currentRoom = ref(null)
const messages = ref([])
const message = ref('')
const socketRef = ref(null)
const socketStatus = ref('')
const messageContainer = ref(null)
const messageInputRef = ref(null)
const imageInputRef = ref(null)
const imageFile = ref(null)
const imagePreviewUrl = ref('')
const isUnmounted = ref(false)
const forbiddenWords = ref([])
const forbiddenWordsReady = ref(false)
let forbiddenWordsRequest = null
let reconnectTimer = null
const onlineCount = ref(null)
let onlineCountTimer = null

const scrollToBottom = () => {
  if (!messageContainer.value) return
  requestAnimationFrame(() => {
    const el = messageContainer.value
    el.scrollTop = el.scrollHeight
  })
}

const formatDate = (value) => {
  if (!value) return ''
  return dayjs(value).format('HH:mm:ss')
}

const fetchRooms = async () => {
  loadingRooms.value = true
  try {
    const res = await api.get('/chat/rooms/')
    rooms.value = res.data?.results || res.data || []
    if (rooms.value.length > 0) {
      selectRoom(rooms.value[0])
    }
  } catch (error) {
    ElMessage.error(error?.response?.data?.message || '获取聊天室失败')
  } finally {
    loadingRooms.value = false
  }
}

const fetchMessages = async (roomId) => {
  loadingMessages.value = true
  try {
    const res = await api.get(`/chat/rooms/${roomId}/messages/`, { params: { limit: 50 } })
    const data = res.data || []
    // 接口按时间倒序返回，这里倒序展示
    messages.value = Array.isArray(data) ? data.slice().reverse() : []
    scrollToBottom()
  } catch (error) {
    ElMessage.error(error?.response?.data?.message || '获取消息失败')
  } finally {
    loadingMessages.value = false
  }
}

const resetForbiddenWords = () => {
  forbiddenWords.value = []
  forbiddenWordsReady.value = true
  forbiddenWordsRequest = null
}

const fetchForbiddenWords = async () => {
  if (!userStore.user) {
    resetForbiddenWords()
    return
  }
  if (forbiddenWordsRequest) {
    return forbiddenWordsRequest
  }
  forbiddenWordsReady.value = false
  const request = (async () => {
    try {
      const res = await api.get('/chat/forbidden-words/')
      forbiddenWords.value = res.data?.data?.words || []
    } catch (error) {
      console.error('获取违禁词失败', error)
    } finally {
      forbiddenWordsReady.value = true
      forbiddenWordsRequest = null
    }
  })()
  forbiddenWordsRequest = request
  return request
}

const ensureForbiddenWordsReady = async () => {
  if (!userStore.user) {
    return
  }
  if (!forbiddenWordsReady.value) {
    await fetchForbiddenWords()
  }
}

const escapeRegExp = (value) => value.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')

const sanitizeMessageContent = (text) => {
  if (!text) return ''
  let sanitized = text
  for (const word of forbiddenWords.value) {
    const normalized = (word || '').trim()
    if (!normalized) continue
    const pattern = new RegExp(escapeRegExp(normalized), 'gi')
    if (pattern.test(sanitized)) {
      sanitized = sanitized.replace(pattern, '*'.repeat(Math.max(normalized.length, 1)))
    }
  }
  return sanitized
}

const closeSocket = () => {
  // 清除重连定时器
  if (reconnectTimer) {
    clearTimeout(reconnectTimer)
    reconnectTimer = null
  }
  
  // 关闭 WebSocket 连接
  if (socketRef.value) {
    // 先移除事件监听，防止触发重连
    socketRef.value.onclose = null
    socketRef.value.onerror = null
    
    // 如果连接已建立，正常关闭
    if (socketRef.value.readyState === WebSocket.OPEN || socketRef.value.readyState === WebSocket.CONNECTING) {
      socketRef.value.close(1000, 'Normal closure')
    }
    socketRef.value = null
  }
  
  socketStatus.value = ''
}

const connectSocket = (roomId) => {
  // 如果组件已卸载，不进行连接
  if (isUnmounted.value) {
    return
  }
  
  // 先关闭现有连接
  closeSocket()
  
  // 如果组件在关闭连接过程中被卸载，不继续连接
  if (isUnmounted.value) {
    return
  }
  
  const protocol = window.location.protocol === 'https:' ? 'wss' : 'ws'
  socketStatus.value = 'connecting'
  
  // 获取token并添加到URL参数
  const token = localStorage.getItem('token') || getCookie('zfyai_token')
  const tokenParam = token ? `?token=${encodeURIComponent(token)}` : ''
  const wsUrl = `${protocol}://${window.location.host}/ws/chat/${roomId}/${tokenParam}`
  
  try {
    const socket = new WebSocket(wsUrl)
    socketRef.value = socket

    socket.onopen = () => {
      // 再次检查组件是否已卸载
      if (isUnmounted.value) {
        socket.close(1000, 'Component unmounted')
        return
      }
      socketStatus.value = 'connected'
    }

    socket.onmessage = (event) => {
      // 如果组件已卸载，不处理消息
      if (isUnmounted.value) {
        return
      }
      
      try {
        const data = JSON.parse(event.data)
        if (data.type === 'error') {
          ElMessage.error(data.message || '发送失败')
          return
        }
        if (data.type === 'warning') {
          ElMessage.warning(data.message || '消息包含违禁词，已自动替换')
          return
        }
        if (data.type === 'user_count_update') {
          // 收到在线人数更新通知，重新获取在线人数
          fetchOnlineCount()
          return
        }
        messages.value.push(data)
        scrollToBottom()
      } catch (error) {
        console.error('WebSocket parse error', error)
      }
    }

    socket.onclose = (event) => {
      socketStatus.value = ''
      
      // 如果组件已卸载或正常关闭，不重连
      if (isUnmounted.value || event.code === 1000) {
        return
      }
      
      // 如果不是正常关闭且组件未卸载，尝试重连
      if (currentRoom.value && event.code !== 1000) {
        reconnectTimer = setTimeout(() => {
          // 再次检查组件是否已卸载和是否已有连接
          if (!isUnmounted.value && currentRoom.value && socketStatus.value !== 'connected' && !socketRef.value) {
            connectSocket(currentRoom.value.id)
          }
        }, 3000)
      }
    }

    socket.onerror = (error) => {
      // 如果组件已卸载，不处理错误
      if (isUnmounted.value) {
        return
      }
      
      socketStatus.value = ''
      console.error('WebSocket连接错误:', error)
      
      // 仅在连接失败时提示，连接成功后出错不提示（避免频繁提示）
      if (socket.readyState === WebSocket.CONNECTING) {
        ElMessage.warning('聊天连接异常，将使用HTTP发送')
      }
    }
  } catch (error) {
    console.error('创建 WebSocket 连接失败:', error)
    socketStatus.value = ''
    ElMessage.warning('无法建立聊天连接，将使用HTTP发送')
  }
}

// Cookie工具函数
const getCookie = (name) => {
  const value = `; ${document.cookie}`
  const parts = value.split(`; ${name}=`)
  if (parts.length === 2) return parts.pop().split(';').shift()
  return null
}

const fetchOnlineCount = async () => {
  if (!currentRoom.value) {
    onlineCount.value = null
    return
  }
  try {
    const res = await api.get(`/chat/rooms/${currentRoom.value.id}/online-count/`)
    if (res.data?.success && res.data?.data) {
      onlineCount.value = res.data.data.online_count || 0
    }
  } catch (error) {
    console.error('获取在线人数失败:', error)
    onlineCount.value = null
  }
}

const selectRoom = async (room) => {
  if (!room || (currentRoom.value && currentRoom.value.id === room.id)) return
  currentRoom.value = room
  await fetchMessages(room.id)
  connectSocket(room.id)
  // 切换房间时清空已选图片
  clearImage()
  // 获取在线人数
  fetchOnlineCount()
  // 设置定时器，每30秒更新一次在线人数
  if (onlineCountTimer) {
    clearInterval(onlineCountTimer)
  }
  onlineCountTimer = setInterval(() => {
    if (currentRoom.value && !isUnmounted.value) {
      fetchOnlineCount()
    }
  }, 30000)
}

const handleInput = () => {
  // Element Plus 的 autosize 会自动处理高度调整
  // 这里可以添加额外的逻辑，如果需要的话
}

const handleEnterKey = (event) => {
  // 如果按了 Shift+Enter，允许换行，不发送
  if (event.shiftKey) {
    return
  }
  // 否则阻止默认行为（换行）并发送消息
  event.preventDefault()
  sendMessage()
}

const handleEmojiSelect = (emoji) => {
  // 在光标位置插入表情，如果没有焦点则追加到末尾
  const input = messageInputRef.value?.$el?.querySelector('textarea')
  if (input && document.activeElement === input) {
    const start = input.selectionStart
    const end = input.selectionEnd
    const text = message.value
    message.value = text.substring(0, start) + emoji + text.substring(end)
    // 设置光标位置到表情后面
    nextTick(() => {
      input.focus()
      input.setSelectionRange(start + emoji.length, start + emoji.length)
    })
  } else {
    // 如果没有焦点，追加到末尾
    message.value += emoji
    // 聚焦到输入框
    nextTick(() => {
      input?.focus()
      input?.setSelectionRange(message.value.length, message.value.length)
    })
  }
}

// 选择图片
const triggerImageSelect = () => {
  if (!userStore.user || !currentRoom.value) return
  imageInputRef.value?.click()
}

const handleImageChange = (event) => {
  const file = event.target.files?.[0]
  if (!file) {
    return
  }
  if (!file.type.startsWith('image/')) {
    ElMessage.warning('请选择图片文件')
    event.target.value = ''
    return
  }
  if (file.size > 10 * 1024 * 1024) {
    ElMessage.warning('图片大小不能超过 10MB')
    event.target.value = ''
    return
  }
  if (imagePreviewUrl.value) {
    URL.revokeObjectURL(imagePreviewUrl.value)
  }
  imageFile.value = file
  imagePreviewUrl.value = URL.createObjectURL(file)
}

const clearImage = () => {
  imageFile.value = null
  if (imagePreviewUrl.value) {
    URL.revokeObjectURL(imagePreviewUrl.value)
  }
  imagePreviewUrl.value = ''
  if (imageInputRef.value) {
    imageInputRef.value.value = ''
  }
}

const sendMessage = async () => {
  if (!userStore.user) {
    ElMessage.warning('请先登录后发送消息')
    return
  }
  if (!currentRoom.value) {
    ElMessage.warning('请先选择聊天室')
    return
  }
  await ensureForbiddenWordsReady()

  const hasImage = !!imageFile.value
  const normalizedContent = message.value.trim()
  if (!normalizedContent && !hasImage) {
    return
  }

  const socket = socketRef.value

  const contentToSend = normalizedContent ? sanitizeMessageContent(normalizedContent) : ''
  if (contentToSend !== normalizedContent && normalizedContent) {
    ElMessage.warning('消息包含违禁词，已替换为*')
  }

  // 仅文本消息并且 WebSocket 已连接，走 WebSocket
  if (!hasImage && socket && socket.readyState === WebSocket.OPEN) {
    const payload = {
      content: contentToSend,
      message_type: 'text'
    }
    socket.send(JSON.stringify(payload))
  } else {
    // 含图片或 WebSocket 不可用，走 HTTP（支持图片上传）
    try {
      let responseData = null
      if (hasImage) {
        const formData = new FormData()
        formData.append('image', imageFile.value)
        if (contentToSend) {
          formData.append('content', contentToSend)
          formData.append('metadata', JSON.stringify({ text: contentToSend }))
        } else {
          formData.append('content', '[图片]')
          formData.append('metadata', JSON.stringify({}))
        }
        formData.append('message_type', 'image')
        const res = await api.post(`/chat/rooms/${currentRoom.value.id}/send/`, formData, {
          headers: { 'Content-Type': 'multipart/form-data' }
        })
        responseData = res.data
      } else {
        const payload = {
          content: contentToSend,
          message_type: 'text'
        }
        const res = await api.post(`/chat/rooms/${currentRoom.value.id}/send/`, payload)
        responseData = res.data
      }

      if (responseData?.warning) {
        ElMessage.warning(responseData.warning.message || '消息包含违禁词，已自动替换')
      }
      if (responseData?.data) {
        // 如果当前没有可用的 WebSocket 连接，才本地追加消息
        // 否则等待 WebSocket 广播，避免同一条消息出现两次
        if (!socket || socket.readyState !== WebSocket.OPEN) {
          messages.value.push(responseData.data)
          scrollToBottom()
        }
      }
    } catch (error) {
      ElMessage.error(error?.response?.data?.message || '发送失败')
    }
  }

  message.value = ''
  clearImage()
}

onMounted(() => {
  isUnmounted.value = false
  fetchRooms()
  // 禁用整个页面的滚动
  document.body.style.overflow = 'hidden'
  document.documentElement.style.overflow = 'hidden'
})

watch(
  () => userStore.user?.id,
  (newVal) => {
    if (newVal) {
      fetchForbiddenWords()
    } else {
      resetForbiddenWords()
    }
  },
  { immediate: true }
)

onBeforeUnmount(() => {
  // 标记组件已卸载，防止重连
  isUnmounted.value = true
  // 关闭 WebSocket 连接并清除定时器
  closeSocket()
  // 清除在线人数定时器
  if (onlineCountTimer) {
    clearInterval(onlineCountTimer)
    onlineCountTimer = null
  }
  // 恢复整个页面的滚动
  document.body.style.overflow = ''
  document.documentElement.style.overflow = ''
  clearImage()
})

watch(
  () => currentRoom.value?.id,
  () => {
    message.value = ''
  }
)
</script>

<style scoped>
.chat-container {
  position: fixed;
  top: 96px;
  left: 0;
  right: 0;
  bottom: 0;
  height: calc(100vh - 96px);
  overflow: hidden;
  background: transparent;
  padding: 1rem 1.5rem;
  display: flex;
  flex-direction: column;
  z-index: 10;
}

/* 页面标题 */
.page-header {
  margin-bottom: 0.75rem;
}

.header-content {
  text-align: center;
  color: #000;
  /* background: rgba(0, 0, 0, 0.6); */
  padding: 1rem 1.5rem;
  border-radius: 16px;
  border: 1px solid rgba(255, 255, 255, 0.1);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.3);
  backdrop-filter: blur(10px);
}

.page-title {
  font-size: 1.75rem;
  font-weight: 700;
  margin-bottom: 0.25rem;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 0.75rem;
  color: #000;
}

.title-icon {
  font-size: 2rem;
  animation: float 3s ease-in-out infinite;
}

@keyframes float {
  0%, 100% { transform: translateY(0px); }
  50% { transform: translateY(-10px); }
}

.page-subtitle {
  font-size: 0.9rem;
  opacity: 0.9;
  font-weight: 300;
  color: rgba(0, 0, 0, 0.7);
}

/* 主内容区域 */
.chat-content-wrapper {
  display: grid;
  grid-template-columns: 320px 1fr;
  gap: 1.25rem;
  flex: 1;
  min-height: 0;
  overflow: hidden;
}

/* 卡片容器 */
.section-card {
  backdrop-filter: blur(12px);
  border-radius: 16px;
  padding: 1.25rem;
  background: rgba(255, 255, 255, 0.4);
  box-shadow: 0 8px 32px rgba(99, 102, 241, 0.08);
  border: 1px solid rgba(255, 255, 255, 0.3);
  transition: transform 0.3s ease, box-shadow 0.3s ease;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.section-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 12px 40px rgba(99, 102, 241, 0.12);
  border-color: rgba(99, 102, 241, 0.2);
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 1rem;
  padding-bottom: 0.75rem;
  border-bottom: 2px solid rgba(99, 102, 241, 0.15);
}

.section-title-wrapper {
  flex: 1;
}

.section-title {
  font-size: 1.25rem;
  font-weight: 600;
  color: #1a1a1a;
  margin: 0 0 0.25rem 0;
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

.title-icon-inline {
  color: #6366f1;
  font-size: 1.3rem;
}

.section-subtitle {
  font-size: 0.85rem;
  color: rgba(0, 0, 0, 0.7);
  margin: 0;
  opacity: 0.9;
}

/* 聊天室列表区域 */
.rooms-section {
  min-width: 0;
}

.sidebar-content {
  flex: 1;
  overflow-y: auto;
  padding: 0.5rem 0;
}

.rooms-list {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.room-item {
  position: relative;
  display: flex;
  align-items: center;
  gap: 0.75rem;
  padding: 1rem;
  border-radius: 12px;
  cursor: pointer;
  transition: all 0.3s ease;
  background: rgba(255, 255, 255, 0.5);
  border: 1px solid transparent;
}

.room-item:hover {
  background: linear-gradient(135deg, rgba(99, 102, 241, 0.12) 0%, rgba(139, 92, 246, 0.08) 100%);
  transform: translateX(4px);
  border-color: rgba(99, 102, 241, 0.25);
  box-shadow: 0 4px 12px rgba(99, 102, 241, 0.2);
}

.room-item.active {
  background: linear-gradient(135deg, rgba(99, 102, 241, 0.18) 0%, rgba(139, 92, 246, 0.18) 100%);
  border-color: rgba(99, 102, 241, 0.35);
  box-shadow: 0 4px 16px rgba(99, 102, 241, 0.25);
}

.room-icon {
  width: 40px;
  height: 40px;
  border-radius: 10px;
  background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  font-size: 18px;
  flex-shrink: 0;
  box-shadow: 0 2px 8px rgba(99, 102, 241, 0.35);
}

.room-item.active .room-icon {
  box-shadow: 0 4px 12px rgba(99, 102, 241, 0.5);
  transform: scale(1.05);
}

.room-info {
  flex: 1;
  min-width: 0;
}

.room-name {
  font-size: 0.95rem;
  font-weight: 600;
  color: #1a1a1a;
  margin-bottom: 0.25rem;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.room-desc {
  font-size: 0.75rem;
  color: rgba(0, 0, 0, 0.65);
  line-height: 1.4;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.room-indicator {
  position: absolute;
  left: 0;
  top: 50%;
  transform: translateY(-50%);
  width: 4px;
  height: 60%;
  background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%);
  border-radius: 0 4px 4px 0;
  box-shadow: 0 0 8px rgba(99, 102, 241, 0.6);
}

/* 聊天区域 */
.chat-section {
  min-width: 0;
  display: flex;
  flex-direction: column;
}

.status-badge {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  padding: 0.4rem 0.75rem;
  border-radius: 20px;
  font-size: 0.75rem;
  font-weight: 500;
  background: rgba(255, 255, 255, 0.8);
  border: 1px solid rgba(0, 0, 0, 0.1);
  white-space: nowrap;
}

.status-badge.connected {
  color: #10b981;
  background: linear-gradient(135deg, rgba(16, 185, 129, 0.15) 0%, rgba(56, 239, 125, 0.15) 100%);
  border-color: rgba(16, 185, 129, 0.4);
}

.status-badge.connecting {
  color: #f59e0b;
  background: linear-gradient(135deg, rgba(245, 158, 11, 0.1) 0%, rgba(251, 191, 36, 0.1) 100%);
  border-color: rgba(245, 158, 11, 0.3);
}

.online-count-badge {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  padding: 0.4rem 0.75rem;
  border-radius: 20px;
  font-size: 0.75rem;
  font-weight: 500;
  background: linear-gradient(135deg, rgba(99, 102, 241, 0.15) 0%, rgba(139, 92, 246, 0.12) 100%);
  border: 1px solid rgba(99, 102, 241, 0.25);
  color: #6366f1;
  white-space: nowrap;
  margin-right: 0.5rem;
}

.online-count-badge .el-icon {
  font-size: 0.875rem;
}

.status-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: currentColor;
  animation: pulse 2s infinite;
  box-shadow: 0 0 8px currentColor;
}

@keyframes pulse {
  0%, 100% {
    opacity: 1;
    transform: scale(1);
  }
  50% {
    opacity: 0.5;
    transform: scale(0.9);
  }
}

/* 消息区域 */
.chat-messages {
  flex: 1;
  overflow-y: auto;
  padding: 1.5rem;
  display: flex;
  flex-direction: column;
  gap: 1.25rem;
  background: linear-gradient(to bottom, rgba(255, 255, 255, 0.25), rgba(255, 255, 255, 0.15));
  backdrop-filter: blur(8px);
  border-radius: 12px;
  margin-bottom: 1rem;
}

.message-wrapper {
  display: flex;
  gap: 0.75rem;
  max-width: 30%;
  animation: messageSlideIn 0.3s ease-out;
}

.message-wrapper.message-own {
  align-self: flex-end;
  flex-direction: row-reverse;
}

@keyframes messageSlideIn {
  from {
    opacity: 0;
    transform: translateY(10px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.message-avatar {
  flex-shrink: 0;
}

.avatar-circle {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  font-weight: 600;
  font-size: 1rem;
  box-shadow: 0 2px 8px rgba(99, 102, 241, 0.35);
  transition: transform 0.3s ease;
}

.message-wrapper:hover .avatar-circle {
  transform: scale(1.1);
}

.message-content-wrapper {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 0.375rem;
}

.message-wrapper.message-own .message-content-wrapper {
  align-items: flex-end;
}

.message-header {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  font-size: 0.75rem;
}

.message-username {
  font-weight: 600;
  color: #6366f1;
  text-shadow: 0 1px 2px rgba(0, 0, 0, 0.1);
}

.message-time {
  color: rgba(0, 0, 0, 0.6);
}

.message-bubble {
  padding: 0.75rem 1rem;
  border-radius: 16px;
  background: linear-gradient(135deg, rgba(99, 102, 241, 0.15) 0%, rgba(139, 92, 246, 0.12) 100%);
  backdrop-filter: blur(10px);
  color: rgba(30, 41, 59, 0.95);
  font-size: 0.875rem;
  line-height: 1.6;
  box-shadow: 0 2px 12px rgba(99, 102, 241, 0.15);
  word-wrap: break-word;
  word-break: break-word;
  white-space: pre-wrap;
  overflow-wrap: break-word;
  position: relative;
  transition: all 0.3s ease;
  max-width: 100%;
  border: 1px solid rgba(99, 102, 241, 0.2);
}

.message-bubble:hover {
  box-shadow: 0 4px 16px rgba(99, 102, 241, 0.25);
  transform: translateY(-1px);
  background: linear-gradient(135deg, rgba(99, 102, 241, 0.2) 0%, rgba(139, 92, 246, 0.16) 100%);
}

.message-bubble.bubble-own {
  background: linear-gradient(135deg, rgba(99, 102, 241, 0.25) 0%, rgba(139, 92, 246, 0.2) 100%);
  color: rgba(30, 41, 59, 0.95);
  box-shadow: 0 4px 16px rgba(99, 102, 241, 0.25);
  border: 1px solid rgba(99, 102, 241, 0.3);
}

.message-bubble.bubble-own:hover {
  box-shadow: 0 6px 20px rgba(99, 102, 241, 0.35);
  background: linear-gradient(135deg, rgba(99, 102, 241, 0.3) 0%, rgba(139, 92, 246, 0.25) 100%);
}

/* 图片消息 */
.message-image {
  max-width: 260px;
  max-height: 260px;
  border-radius: 12px;
  overflow: hidden;
  display: block;
  margin-bottom: 0.25rem;
}

.message-image-caption {
  font-size: 0.8rem;
  color: rgba(30, 41, 59, 0.9);
  margin-top: 0.1rem;
  word-break: break-word;
}

.empty-messages {
  display: flex;
  align-items: center;
  justify-content: center;
  height: 100%;
  min-height: 300px;
}

/* 输入区域 */
.chat-input-area {
  padding-top: 1rem;
  border-top: 1px solid rgba(99, 102, 241, 0.15);
}

.input-wrapper {
  background: rgba(255, 255, 255, 0.85);
  backdrop-filter: blur(10px);
  border-radius: 12px;
  padding: 1rem;
  box-shadow: 0 2px 12px rgba(99, 102, 241, 0.1);
  border: 1px solid rgba(99, 102, 241, 0.25);
  transition: all 0.3s ease;
}

.input-wrapper:focus-within {
  border-color: rgba(99, 102, 241, 0.4);
  box-shadow: 0 4px 16px rgba(99, 102, 241, 0.2);
}

.message-input {
  margin-bottom: 0.75rem;
}

/* 确保 textarea 可以自动调整高度 */
.message-input :deep(.el-textarea__inner) {
  min-height: 40px !important;
  max-height: 150px !important;
  line-height: 1.5;
  padding: 10px 12px;
  font-size: 0.875rem;
  resize: none !important;
  overflow-y: auto !important;
  word-wrap: break-word;
  white-space: pre-wrap;
  color: #1a1a1a !important;
  background-color: rgba(255, 255, 255, 0.95) !important;
}

.message-input :deep(.el-textarea__inner::placeholder) {
  color: rgba(0, 0, 0, 0.5) !important;
}

/* 输入区图片预览 */
.image-preview-row {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  margin-bottom: 0.5rem;
}

.image-preview-box {
  position: relative;
  width: 64px;
  height: 64px;
  border-radius: 12px;
  overflow: hidden;
  box-shadow: 0 2px 8px rgba(15, 23, 42, 0.25);
}

.image-preview-thumb {
  width: 100%;
  height: 100%;
}

.image-preview-remove {
  position: absolute;
  top: 4px;
  right: 4px;
  width: 22px;
  height: 22px;
  border-radius: 50%;
  border: none;
  background: rgba(15, 23, 42, 0.8);
  color: #fff;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  padding: 0;
}

.image-preview-remove:hover {
  background: rgba(220, 38, 38, 0.9);
}

.image-preview-tip {
  font-size: 0.75rem;
  color: rgba(15, 23, 42, 0.7);
}

.input-footer {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.input-hint-group {
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

.emoji-picker-wrapper {
  display: inline-flex;
}

.image-upload-wrapper {
  display: inline-flex;
  align-items: center;
}

.hidden-file-input {
  display: none;
}

.image-upload-button {
  padding: 0 0.25rem;
}

.input-hint {
  display: flex;
  align-items: center;
  gap: 0.375rem;
  font-size: 0.75rem;
  color: rgba(0, 0, 0, 0.65);
}

.hint-icon {
  font-size: 0.875rem;
}

.send-button {
  display: flex;
  align-items: center;
  gap: 0.375rem;
  padding: 0.6rem 1.25rem;
  border-radius: 8px;
  background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%);
  border: none;
  box-shadow: 0 4px 12px rgba(99, 102, 241, 0.35);
  transition: all 0.3s ease;
  font-weight: 600;
  color: white;
}

.send-button:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 6px 16px rgba(99, 102, 241, 0.45);
  background: linear-gradient(135deg, #4f46e5 0%, #7c3aed 100%);
}

.send-button:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.login-prompt {
  margin-top: 0.75rem;
  text-align: center;
}

.login-link {
  display: inline-flex;
  align-items: center;
  gap: 0.375rem;
  color: #6366f1;
  font-size: 0.8rem;
  font-weight: 600;
}

/* 滚动条美化 */
.chat-messages::-webkit-scrollbar,
.sidebar-content::-webkit-scrollbar {
  width: 6px;
}

.chat-messages::-webkit-scrollbar-track,
.sidebar-content::-webkit-scrollbar-track {
  background: transparent;
}

.chat-messages::-webkit-scrollbar-thumb,
.sidebar-content::-webkit-scrollbar-thumb {
  background: rgba(99, 102, 241, 0.4);
  border-radius: 3px;
}

.chat-messages::-webkit-scrollbar-thumb:hover,
.sidebar-content::-webkit-scrollbar-thumb:hover {
  background: rgba(99, 102, 241, 0.6);
}

/* 响应式设计 */
@media (max-width: 1024px) {
  .chat-content-wrapper {
    grid-template-columns: 280px 1fr;
  }
}

@media (max-width: 768px) {
  .chat-container {
    padding: 1rem;
  }
  
  .chat-content-wrapper {
    grid-template-columns: 1fr;
    height: auto;
    min-height: calc(100vh - 120px);
  }
  
  .rooms-section {
    max-height: 300px;
  }
  
  .page-title {
    font-size: 1.5rem;
  }
  
  .section-title {
    font-size: 1.1rem;
  }
}
</style>

