<template>
  <div class="space-y-6">
    <!-- 页面标题 -->
    <div class="flex flex-col md:flex-row md:items-center md:justify-between gap-4">
      <div>
        <h1 class="text-2xl font-semibold text-gray-800 dark:text-gray-100">聊天室管理</h1>
        <p class="text-sm text-gray-500 dark:text-gray-400 mt-1">
          管理聊天室、用户禁言和消息审核
        </p>
      </div>
    </div>

    <!-- 统计卡片 -->
    <div class="grid grid-cols-1 md:grid-cols-4 gap-4">
      <el-card>
        <div class="text-sm text-gray-600 dark:text-gray-400 mb-1">聊天室总数</div>
        <div class="text-2xl font-bold text-gray-800 dark:text-gray-100">{{ stats.totalRooms }}</div>
      </el-card>
      <el-card>
        <div class="text-sm text-gray-600 dark:text-gray-400 mb-1">今日消息数</div>
        <div class="text-2xl font-bold text-gray-800 dark:text-gray-100">{{ stats.todayMessages }}</div>
      </el-card>
      <el-card>
        <div class="text-sm text-gray-600 dark:text-gray-400 mb-1">被禁言用户</div>
        <div class="text-2xl font-bold text-orange-500">{{ stats.mutedUsers }}</div>
      </el-card>
      <el-card>
        <div class="text-sm text-gray-600 dark:text-gray-400 mb-1">在线用户</div>
        <div class="text-2xl font-bold text-green-500">{{ stats.onlineUsers }}</div>
      </el-card>
    </div>

    <!-- 标签页 -->
    <el-tabs v-model="activeTab">
      <!-- 聊天室列表 -->
      <el-tab-pane label="聊天室列表" name="rooms">
        <el-card>
          <template #header>
            <div class="flex items-center justify-between">
              <span class="text-lg font-semibold">聊天室</span>
              <el-button type="primary" @click="refreshRooms">
                <el-icon class="mr-1"><Refresh /></el-icon>
                刷新
              </el-button>
            </div>
          </template>
          <el-table 
            :data="rooms" 
            v-loading="loadingRooms"
            stripe
            border
            size="large"
          >
            <el-table-column type="index" width="60" label="#" />
            <el-table-column prop="id" label="ID" width="80" />
            <el-table-column prop="name" label="聊天室名称" min-width="150" />
            <el-table-column prop="description" label="描述" min-width="200" show-overflow-tooltip />
            <el-table-column label="消息数" width="100">
              <template #default="{ row }">
                {{ row.message_count || 0 }}
              </template>
            </el-table-column>
            <el-table-column label="状态" width="100">
              <template #default="{ row }">
                <el-tag :type="row.is_active ? 'success' : 'danger'">
                  {{ row.is_active ? '活跃' : '已关闭' }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column label="操作" width="200" fixed="right">
              <template #default="{ row }">
                <el-button 
                  size="small" 
                  type="primary" 
                  text
                  @click="viewRoomMessages(row)"
                >
                  查看消息
                </el-button>
                <el-button 
                  size="small" 
                  type="warning" 
                  text
                  @click="toggleRoomStatus(row)"
                >
                  {{ row.is_active ? '关闭' : '开启' }}
                </el-button>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-tab-pane>

      <!-- 实时消息监控 -->
      <el-tab-pane label="实时消息" name="messages">
        <el-card>
          <template #header>
            <div class="flex items-center justify-between">
              <span class="text-lg font-semibold">实时消息监控</span>
              <div class="flex items-center gap-2">
                <el-select v-model="selectedRoomId" placeholder="选择聊天室" style="width: 200px" @change="loadRoomMessages">
                  <el-option label="全部聊天室" :value="null" />
                  <el-option 
                    v-for="room in rooms" 
                    :key="room.id" 
                    :label="room.name" 
                    :value="room.id" 
                  />
                </el-select>
                <el-button @click="clearMessages">清空列表</el-button>
              </div>
            </div>
          </template>
          <div class="messages-container" ref="messagesContainerRef" style="max-height: 600px; overflow-y: auto">
            <div 
              v-for="msg in realtimeMessages" 
              :key="msg.id"
              class="message-item p-3 mb-2 rounded-lg border border-gray-200 dark:border-gray-700 hover:bg-gray-50 dark:hover:bg-gray-700 transition-colors"
            >
              <div class="flex items-start justify-between">
                <div class="flex-1">
                  <div class="flex items-center space-x-2 mb-1">
                    <span class="font-semibold text-gray-800 dark:text-gray-100">{{ msg.user_username || msg.user?.username || '未知用户' }}</span>
                    <el-tag size="small">{{ msg.room_name || msg.room?.name || '未知聊天室' }}</el-tag>
                    <span class="text-xs text-gray-500 dark:text-gray-400">{{ formatTime(msg.created_at) }}</span>
                  </div>
                  <div class="text-gray-700 dark:text-gray-300">
                    <template v-if="msg.message_type === 'image' && msg.metadata?.image_url">
                      <el-image
                        :src="msg.metadata.image_url"
                        fit="cover"
                        style="max-width: 160px; border-radius: 8px"
                        :preview-src-list="[msg.metadata.image_url]"
                      />
                      <div
                        v-if="(msg.metadata?.text && msg.metadata.text !== '[图片]') || (msg.content && msg.content !== '[图片]')"
                        class="mt-1 text-xs text-gray-500 dark:text-gray-400"
                      >
                        {{ msg.metadata?.text || msg.content }}
                      </div>
                    </template>
                    <template v-else>
                      {{ msg.content }}
                    </template>
                  </div>
                </div>
                <el-button 
                  size="small" 
                  type="danger" 
                  text
                  @click="deleteMessage(msg.id)"
                >
                  删除
                </el-button>
              </div>
            </div>
            <div v-if="realtimeMessages.length === 0" class="text-center py-8 text-gray-500 dark:text-gray-400">
              暂无消息
            </div>
          </div>
        </el-card>
      </el-tab-pane>

      <!-- 用户禁言管理 -->
      <el-tab-pane label="禁言管理" name="mutes">
        <el-card>
          <template #header>
            <div class="flex items-center justify-between">
              <span class="text-lg font-semibold">用户禁言管理</span>
              <el-button type="primary" @click="showMuteDialog = true">
                <el-icon class="mr-1"><Plus /></el-icon>
                添加禁言
              </el-button>
            </div>
          </template>
          <el-table 
            :data="mutes" 
            v-loading="loadingMutes"
            stripe
            border
            size="large"
          >
            <el-table-column type="index" width="60" label="#" />
            <el-table-column prop="user_username" label="用户名" min-width="120" />
            <el-table-column prop="room_name" label="聊天室" min-width="150">
              <template #default="{ row }">
                {{ row.room_name || '全局禁言' }}
              </template>
            </el-table-column>
            <el-table-column prop="mute_type" label="类型" width="100">
              <template #default="{ row }">
                <el-tag :type="row.mute_type === 'global' ? 'danger' : 'warning'">
                  {{ row.mute_type === 'global' ? '全局' : '聊天室' }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="reason" label="原因" min-width="150" show-overflow-tooltip />
            <el-table-column prop="expires_at" label="过期时间" width="180">
              <template #default="{ row }">
                {{ row.expires_at ? formatDateTime(row.expires_at) : '永久' }}
              </template>
            </el-table-column>
            <el-table-column label="状态" width="100">
              <template #default="{ row }">
                <el-tag :type="row.is_active ? 'warning' : 'success'">
                  {{ row.is_active ? '生效中' : '已解除' }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column label="操作" width="150" fixed="right">
              <template #default="{ row }">
                <el-button 
                  size="small" 
                  type="success" 
                  text
                  @click="unmuteUser(row.id)"
                  :disabled="!row.is_active"
                >
                  解除禁言
                </el-button>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-tab-pane>
    </el-tabs>

    <!-- 禁言对话框 -->
    <el-dialog
      v-model="showMuteDialog"
      title="添加禁言"
      width="500px"
      @close="resetMuteForm"
    >
      <el-form :model="muteForm" label-width="100px">
        <el-form-item label="用户名" required>
          <el-input 
            v-model="muteForm.username" 
            placeholder="输入用户名"
            @blur="searchUser"
          />
        </el-form-item>
        <el-form-item label="禁言类型" required>
          <el-radio-group v-model="muteForm.mute_type">
            <el-radio label="room">聊天室禁言</el-radio>
            <el-radio label="global">全局禁言</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item 
          label="聊天室" 
          v-if="muteForm.mute_type === 'room'"
          required
        >
          <el-select v-model="muteForm.room_id" placeholder="选择聊天室" style="width: 100%">
            <el-option 
              v-for="room in rooms" 
              :key="room.id" 
              :label="room.name" 
              :value="room.id" 
            />
          </el-select>
        </el-form-item>
        <el-form-item label="禁言原因">
          <el-input 
            v-model="muteForm.reason" 
            type="textarea" 
            :rows="3"
            placeholder="输入禁言原因（可选）"
          />
        </el-form-item>
        <el-form-item label="禁言时长">
          <el-radio-group v-model="muteForm.duration_type">
            <el-radio label="permanent">永久</el-radio>
            <el-radio label="temporary">临时</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item 
          label="时长" 
          v-if="muteForm.duration_type === 'temporary'"
          required
        >
          <el-input-number 
            v-model="muteForm.duration" 
            :min="1" 
            :max="365"
            style="width: 100%"
          />
          <el-select v-model="muteForm.duration_unit" style="width: 100%; margin-top: 8px">
            <el-option label="小时" value="hours" />
            <el-option label="天" value="days" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showMuteDialog = false">取消</el-button>
        <el-button type="primary" @click="submitMute" :loading="submittingMute">确定</el-button>
      </template>
    </el-dialog>

    <!-- 消息查看对话框 -->
    <el-dialog
      v-model="showMessagesDialog"
      :title="`${selectedRoom?.name || ''} - 消息列表`"
      width="800px"
    >
      <div class="messages-list" style="max-height: 500px; overflow-y: auto">
        <div 
          v-for="msg in roomMessages" 
          :key="msg.id"
          class="message-item p-3 mb-2 rounded-lg border border-gray-200 dark:border-gray-700"
        >
          <div class="flex items-start justify-between">
            <div class="flex-1">
              <div class="flex items-center space-x-2 mb-1">
                <span class="font-semibold">{{ msg.user_username || msg.user?.username || '未知用户' }}</span>
                <span class="text-xs text-gray-500">{{ formatTime(msg.created_at) }}</span>
              </div>
              <div>
                <template v-if="msg.message_type === 'image' && msg.metadata?.image_url">
                  <el-image
                    :src="msg.metadata.image_url"
                    fit="cover"
                    style="max-width: 180px; border-radius: 8px"
                    :preview-src-list="[msg.metadata.image_url]"
                  />
                  <div
                    v-if="(msg.metadata?.text && msg.metadata.text !== '[图片]') || (msg.content && msg.content !== '[图片]')"
                    class="mt-1 text-xs text-gray-500"
                  >
                    {{ msg.metadata?.text || msg.content }}
                  </div>
                </template>
                <template v-else>
                  {{ msg.content }}
                </template>
              </div>
            </div>
            <el-button 
              size="small" 
              type="danger" 
              text
              @click="deleteMessage(msg.id)"
            >
              删除
            </el-button>
          </div>
        </div>
        <div v-if="roomMessages.length === 0" class="text-center py-8 text-gray-500">
          暂无消息
        </div>
      </div>
      <template #footer>
        <el-button @click="showMessagesDialog = false">关闭</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, watch } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Refresh, Plus } from '@element-plus/icons-vue'
import api from '../api'

// 数据
const activeTab = ref('rooms')
const rooms = ref([])
const mutes = ref([])
const realtimeMessages = ref([])
const roomMessages = ref([])
const selectedRoomId = ref(null)
const selectedRoom = ref(null)
const loadingRooms = ref(false)
const loadingMutes = ref(false)
const submittingMute = ref(false)

// 统计
const stats = ref({
  totalRooms: 0,
  todayMessages: 0,
  mutedUsers: 0,
  onlineUsers: 0
})

// 禁言表单
const showMuteDialog = ref(false)
const muteForm = ref({
  username: '',
  user_id: null,
  mute_type: 'room',
  room_id: null,
  reason: '',
  duration_type: 'temporary',
  duration: 1,
  duration_unit: 'hours'
})

// 消息对话框
const showMessagesDialog = ref(false)
const messagesContainerRef = ref(null)

// 加载聊天室列表
const loadRooms = async () => {
  loadingRooms.value = true
  try {
    const response = await api.get('/admin/chat/rooms/')
    rooms.value = response.data.data || response.data
    stats.value.totalRooms = (response.data.data || response.data).length
  } catch (error) {
    ElMessage.error('加载聊天室列表失败')
  } finally {
    loadingRooms.value = false
  }
}

// 刷新聊天室
const refreshRooms = () => {
  loadRooms()
  loadStats()
}

// 加载禁言列表
const loadMutes = async () => {
  loadingMutes.value = true
  try {
    const response = await api.get('/admin/chat/mutes/')
    mutes.value = response.data.data || response.data
    stats.value.mutedUsers = (response.data.data || response.data).filter(m => m.is_active).length
  } catch (error) {
    ElMessage.error('加载禁言列表失败')
  } finally {
    loadingMutes.value = false
  }
}

// 加载统计信息
const loadStats = async () => {
  try {
    const response = await api.get('/admin/chat/stats/')
    stats.value = { ...stats.value, ...(response.data.data || response.data) }
  } catch (error) {
    console.error('加载统计信息失败', error)
  }
}

// 切换聊天室状态
const toggleRoomStatus = async (room) => {
  try {
    await ElMessageBox.confirm(
      `确定要${room.is_active ? '关闭' : '开启'}聊天室"${room.name}"吗？`,
      '确认操作',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    
    const response = await api.patch(`/admin/chat/rooms/${room.id}/toggle/`)
    if (response.data.success) {
      ElMessage.success('操作成功')
      loadRooms()
    }
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('操作失败')
    }
  }
}

// 查看聊天室消息
const viewRoomMessages = async (room) => {
  selectedRoom.value = room
  showMessagesDialog.value = true
  try {
    const response = await api.get(`/admin/chat/rooms/${room.id}/messages/`)
    roomMessages.value = response.data.data || response.data
  } catch (error) {
    ElMessage.error('加载消息失败')
  }
}

// 加载聊天室消息（用于实时监控）
const loadRoomMessages = async () => {
  if (!selectedRoomId.value) {
    realtimeMessages.value = []
    return
  }
  try {
    const response = await api.get(`/admin/chat/rooms/${selectedRoomId.value}/messages/`)
    const messages = response.data.data || response.data
    realtimeMessages.value = messages.slice(0, 50) // 只显示最近50条
  } catch (error) {
    ElMessage.error('加载消息失败')
  }
}

// 删除消息
const deleteMessage = async (messageId) => {
  try {
    await ElMessageBox.confirm('确定要删除这条消息吗？', '确认删除', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    
    const response = await api.delete(`/admin/chat/messages/${messageId}/`)
    if (response.data.success) {
      ElMessage.success('删除成功')
      // 从列表中移除
      realtimeMessages.value = realtimeMessages.value.filter(m => m.id !== messageId)
      roomMessages.value = roomMessages.value.filter(m => m.id !== messageId)
    }
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('删除失败')
    }
  }
}

// 清空消息列表
const clearMessages = () => {
  realtimeMessages.value = []
}

// 搜索用户
const searchUser = async () => {
  if (!muteForm.value.username) {
    return
  }
  try {
    const response = await api.get(`/admin/chat/users/search/?username=${muteForm.value.username}`)
    const data = response.data.data || response.data
    if (data.user) {
      muteForm.value.user_id = data.user.id
    } else {
      ElMessage.warning('用户不存在')
      muteForm.value.user_id = null
    }
  } catch (error) {
    ElMessage.error('搜索用户失败')
    muteForm.value.user_id = null
  }
}

// 提交禁言
const submitMute = async () => {
  if (!muteForm.value.username || !muteForm.value.user_id) {
    ElMessage.warning('请先搜索并确认用户')
    return
  }
  
  if (muteForm.value.mute_type === 'room' && !muteForm.value.room_id) {
    ElMessage.warning('请选择聊天室')
    return
  }
  
  if (muteForm.value.duration_type === 'temporary' && !muteForm.value.duration) {
    ElMessage.warning('请设置禁言时长')
    return
  }

  submittingMute.value = true
  try {
    const data = {
      user_id: muteForm.value.user_id,
      mute_type: muteForm.value.mute_type,
      room_id: muteForm.value.mute_type === 'room' ? muteForm.value.room_id : null,
      reason: muteForm.value.reason || '',
    }
    
    if (muteForm.value.duration_type === 'temporary') {
      const hours = muteForm.value.duration_unit === 'hours' 
        ? muteForm.value.duration 
        : muteForm.value.duration * 24
      data.duration_hours = hours
    }
    
    const response = await api.post('/admin/chat/mutes/', data)
    if (response.data.success) {
      ElMessage.success('禁言成功')
      showMuteDialog.value = false
      resetMuteForm()
      loadMutes()
    }
  } catch (error) {
    ElMessage.error(error.response?.data?.message || error.response?.data?.errors || '禁言失败')
  } finally {
    submittingMute.value = false
  }
}

// 重置禁言表单
const resetMuteForm = () => {
  muteForm.value = {
    username: '',
    user_id: null,
    mute_type: 'room',
    room_id: null,
    reason: '',
    duration_type: 'temporary',
    duration: 1,
    duration_unit: 'hours'
  }
}

// 解除禁言
const unmuteUser = async (muteId) => {
  try {
    await ElMessageBox.confirm('确定要解除该用户的禁言吗？', '确认操作', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    
    const response = await api.post(`/admin/chat/mutes/${muteId}/unmute/`)
    if (response.data.success) {
      ElMessage.success('解除禁言成功')
      loadMutes()
    }
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('操作失败')
    }
  }
}

// 格式化时间
const formatTime = (timeStr) => {
  if (!timeStr) return ''
  const date = new Date(timeStr)
  const now = new Date()
  const diff = now - date
  
  if (diff < 60000) return '刚刚'
  if (diff < 3600000) return `${Math.floor(diff / 60000)}分钟前`
  if (diff < 86400000) return `${Math.floor(diff / 3600000)}小时前`
  
  return date.toLocaleString('zh-CN', {
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit'
  })
}

const formatDateTime = (timeStr) => {
  if (!timeStr) return ''
  return new Date(timeStr).toLocaleString('zh-CN')
}

// 定时刷新实时消息（如果选择了聊天室）
let refreshTimer = null
const startMessageRefresh = () => {
  if (refreshTimer) {
    clearInterval(refreshTimer)
  }
  if (selectedRoomId.value && activeTab.value === 'messages') {
    refreshTimer = setInterval(() => {
      loadRoomMessages()
    }, 5000) // 每5秒刷新一次
  }
}

// 监听标签页和聊天室选择变化
const watchTabAndRoom = () => {
  if (activeTab.value === 'messages' && selectedRoomId.value) {
    startMessageRefresh()
  } else {
    if (refreshTimer) {
      clearInterval(refreshTimer)
      refreshTimer = null
    }
  }
}

// 监听变化
watch([activeTab, selectedRoomId], () => {
  watchTabAndRoom()
})

// 初始化
onMounted(() => {
  loadRooms()
  loadMutes()
  loadStats()
})

onUnmounted(() => {
  if (refreshTimer) {
    clearInterval(refreshTimer)
    refreshTimer = null
  }
})
</script>

<style scoped>
.messages-container {
  max-height: 600px;
  overflow-y: auto;
}

.message-item {
  transition: all 0.2s;
}
</style>

