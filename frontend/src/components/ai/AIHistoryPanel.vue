<!--
  AI历史记录面板组件
  作用：展示AI处理历史记录列表，支持查看、删除等操作
  功能：
  - 显示历史记录列表（图片预览、时间、状态）
  - 支持删除历史记录
  - 自动轮询处理中的任务状态
  - 点击查看历史记录详情
  - 压缩图加载失败时自动回退到原图
-->
<template>
  <div class="history-panel h-full flex flex-col">
    <div class="history-header p-4 mb-4 flex-shrink-0 relative">
      <div class="flex items-center justify-between">
        <h3 class="font-bold text-lg">历史记录</h3>
        <div class="flex items-center gap-2">
          <el-button text @click="$emit('refresh')" class="refresh-btn">
          <span class="flex items-center gap-1">
            <el-icon><Refresh /></el-icon>
            刷新
          </span>
        </el-button>
      </div>
    </div>
      <el-button 
        text 
        @click="$emit('close')" 
        class="close-btn absolute-top-right"
        v-if="showCloseButton"
      >
        <el-icon><Close /></el-icon>
      </el-button>
    </div>
    <div class="flex flex-col flex-1 min-h-0 overflow-y-auto">
      
      <div v-if="loading" class="flex justify-center py-8">
        <el-icon class="is-loading" :size="24"><Loading /></el-icon>
      </div>
      
      <div v-else-if="!items.length" class="text-center py-8">
        暂无历史记录
      </div>
      
      <div v-else class="history-list-scrollable">
        <div class="history-list">
          <div 
            v-for="item in items" 
            :key="item.id" 
            class="history-item glass-card mb-3 relative"
          >
          <!-- 操作按钮组 -->
          <div class="action-buttons">
            <!-- 取消按钮（仅在排队/处理中时显示） -->
            <el-button
              v-if="isActiveStatus(item.status)"
              circle
              size="small"
              type="warning"
              class="cancel-btn"
              @click.stop="handleCancel(item)"
              :icon="Close"
              :loading="cancellingIds.has(item.id)"
              title="取消任务"
            />
            <!-- 删除按钮（仅在非活跃状态时显示） -->
          <el-button
              v-else
            circle
            size="small"
            type="danger"
            class="delete-btn"
            @click.stop="handleDelete(item)"
            :icon="Delete"
              title="删除记录"
          />
          </div>
          
          <!-- 处理中动画遮罩 -->
          <div 
            v-if="isActiveStatus(item.status)" 
            class="processing-overlay"
          >
            <div class="processing-animation-small">
              <div class="processing-circle-small"></div>
            </div>
            <p class="processing-text">{{ item.status_display || '处理中...' }}</p>
          </div>
          
          <!-- 图片或占位符 -->
          <div v-if="item.url || getHistoryOriginalImageUrl(item)" class="history-images-container" @click="handleView(item)">
            <!-- 原图和结果图并排显示 -->
            <div class="history-images-row">
              <!-- 原图 -->
              <div v-if="getHistoryOriginalImageUrl(item)" class="history-image-wrapper history-image-original">
                <el-image 
                  :src="getHistoryOriginalImageUrl(item)" 
                  fit="cover" 
                  class="history-image"
                  :lazy="true"
                  loading="lazy"
                  @error="handleOriginalImageError(item)"
                >
                  <template #error>
                    <div class="image-error">
                      <el-icon><Picture /></el-icon>
                      <span>原图加载失败</span>
                    </div>
                  </template>
                </el-image>
                <div class="image-label">原图</div>
              </div>
              <!-- 结果图 -->
              <div
                v-if="item.url"
                class="history-image-wrapper history-image-result"
                :class="{ 'full-width': !getHistoryOriginalImageUrl(item) }"
              >
            <el-image 
              :src="getHistoryImageUrl(item)" 
              fit="cover" 
              class="history-image"
              :lazy="true"
              loading="lazy"
              @error="handleImageError(item)"
            >
              <template #error>
                <div class="image-error">
                  <el-icon><Picture /></el-icon>
                  <span>加载失败</span>
                </div>
              </template>
            </el-image>
                <div class="image-label">
                  结果
                  <span
                    v-if="item.version_label"
                    class="version-tag"
                  >
                    {{ item.version_label }}
                  </span>
                </div>
              </div>
            </div>
          </div>
          <div v-else class="history-image-placeholder" @click="handleView(item)">
            <el-icon :size="40" class="text-gray-400"><Picture /></el-icon>
            <p class="text-xs text-gray-500 mt-2">{{ item.status_display || '处理中...' }}</p>
          </div>
          
          <div class="history-info p-2">
            <p class="text-xs text-black/70 truncate">{{ formatDate(item.date) }}</p>
            <p v-if="item.status_display" class="text-xs mt-1" :class="getStatusClass(item.status)">
              {{ item.status_display }}
            </p>
          </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, watch, onMounted, onUnmounted } from 'vue'
import { Refresh, Loading, Picture, Delete, Close } from '@element-plus/icons-vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { pollPendingTasksInHistory, TaskStatus } from '../../utils/taskPolling'
import { getOriginalImageUrl } from '../../utils/imageUrl'
import api from '../../api'

const props = defineProps({
  items: {
    type: Array,
    default: () => []
  },
  loading: {
    type: Boolean,
    default: false
  },
  showCloseButton: {
    type: Boolean,
    default: false
  }
})

const emit = defineEmits(['refresh', 'view', 'delete', 'close', 'cancel'])

const historyPollingCancellers = ref(null)
const cancellingIds = ref(new Set())
const ACTIVE_STATUSES = [TaskStatus.QUEUED, TaskStatus.PENDING, TaskStatus.PROCESSING]
// 存储每个历史记录项当前显示的图片URL（用于压缩图加载失败时回退到原图）
const historyImageUrls = ref({})
// 存储每个历史记录项的原图URL（用于原图加载失败时回退）
const historyOriginalImageUrls = ref({})

// 获取文件基础URL
const getFileBaseUrl = () => {
  // 尝试从环境变量或配置中获取
  if (typeof window !== 'undefined' && window.fileBaseUrl) {
    return window.fileBaseUrl
  }
  return ''
}

// 获取默认基础URL
const getDefaultBaseUrl = () => {
  if (typeof window !== 'undefined') {
    return window.location.origin
  }
  return ''
}

// 标准化路径
const normalizePath = (path) => {
  if (!path) return ''
  const normalized = path.replace(/\\/g, '/')
  if (normalized.startsWith('http://') || normalized.startsWith('https://')) {
    return normalized
  }
  if (normalized.startsWith('//')) {
    return `${window.location.protocol}${normalized}`
  }
  if (normalized.startsWith('/')) {
    return normalized
  }
  return `/${normalized.replace(/^\/+/, '')}`
}

// 解析下载URL
const resolveDownloadUrl = (url) => {
  if (!url) return ''
  const baseUrl = getFileBaseUrl() || getDefaultBaseUrl()
  if (url.startsWith('http://') || url.startsWith('https://')) {
    return url
  }
  if (url.startsWith('//')) {
    return `${window.location.protocol}${url}`
  }
  if (url.startsWith('/')) {
    return baseUrl ? `${baseUrl}${url}` : url
  }
  if (!baseUrl) {
    return url
  }
  return `${baseUrl}/${url}`
}

// 获取历史记录项的原图URL（输入原图）
const getHistoryOriginalImageUrl = (item) => {
  if (!item) return ''
  
  // 如果已经有缓存的URL，使用缓存的
  if (item.id && historyOriginalImageUrls.value[item.id]) {
    return historyOriginalImageUrls.value[item.id]
  }
  
  // 优先使用 original_image_path，然后使用 image_path
  const imagePath = item.original_image_path || item.image_path || ''
  if (!imagePath) return ''
  
  // 如果已经是完整的URL（http/https），直接返回
  if (imagePath.startsWith('http://') || imagePath.startsWith('https://')) {
    const url = imagePath
    if (item.id) {
      historyOriginalImageUrls.value[item.id] = url
    }
    return url
  }
  
  // 如果是 API 路径（以 /api/ 开头），检查并修复双重编码
  if (imagePath.startsWith('/api/')) {
    let finalPath = imagePath
    if (imagePath.includes('%25')) {
      let decoded = imagePath
      let decodeCount = 0
      while (decoded.includes('%25') && decodeCount < 5) {
        try {
          decoded = decodeURIComponent(decoded)
          decodeCount++
        } catch (e) {
          break
        }
      }
      if (decoded.startsWith('/api/')) {
        finalPath = decoded
      }
    }
    const baseUrl = getFileBaseUrl() || getDefaultBaseUrl()
    const url = baseUrl ? `${baseUrl}${finalPath}` : finalPath
    if (item.id) {
      historyOriginalImageUrls.value[item.id] = url
    }
    return url
  }
  
  // 其他情况，使用 normalizePath 和 resolveDownloadUrl 处理
  const normalized = normalizePath(imagePath)
  const url = resolveDownloadUrl(normalized)
  
  // 确保返回的是有效的URL（以http://或https://开头）
  if (url && (url.startsWith('http://') || url.startsWith('https://'))) {
    if (item.id) {
      historyOriginalImageUrls.value[item.id] = url
    }
    return url
  }
  
  return ''
}

// 处理原图加载错误
const handleOriginalImageError = (item) => {
  if (!item || !item.id) return
  // 原图加载失败时，可以尝试其他处理方式，或者清空URL
  console.warn('[原图加载失败]', item.id, historyOriginalImageUrls.value[item.id])
  // 可以选择清空URL，这样原图区域就不会显示
  // historyOriginalImageUrls.value[item.id] = ''
}

// 获取历史记录项的图片URL（直接使用原图，避免压缩图404）
const getHistoryImageUrl = (item) => {
  if (!item.url) return ''
  if (item.id && historyImageUrls.value[item.id]) {
    return historyImageUrls.value[item.id]
  }
  const originalUrl = getOriginalImageUrl(item.url)
  if (item.id) {
    historyImageUrls.value[item.id] = originalUrl
  }
  return originalUrl
}

// 处理图片加载错误，回退到原图
const handleImageError = (item) => {
  if (!item.url || !item.id) return
    historyImageUrls.value[item.id] = getOriginalImageUrl(item.url)
}

// 查看图片（通过事件传递给父组件，在中间区域展示）
const handleView = (item) => {
  // 处理中时不响应
  if (isActiveStatus(item.status)) {
    return
  }

  // 即使没有可预览的 url（如 EPS），也允许点击以在主面板查看/下载
  emit('view', item)
}

// 取消任务
const handleCancel = async (item) => {
  // 使用 task_id 而不是 id，因为 id 可能是复合唯一ID（如 404_1），而 API 需要真实的整数任务ID
  const taskId = item.task_id || item.id
  if (!taskId) {
    ElMessage.warning('任务ID不存在')
    return
  }
  
  try {
    await ElMessageBox.confirm(
      '确定要取消这个任务吗？取消后将从队列中移除，积分将退回。',
      '确认取消',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning',
      }
    )
    
    // UI 跟踪使用 item.id（唯一标识）
    cancellingIds.value.add(item.id)
    
    // 调用取消任务 API，使用真实的整数任务ID
    const response = await api.post(`/ai/tasks/${taskId}/cancel/`)
    
    if (response.data.success) {
      ElMessage.success('任务已取消')
      // 触发刷新，更新任务状态
      emit('refresh')
      emit('cancel', item)
    } else {
      ElMessage.error(response.data.message || '取消任务失败')
    }
  } catch (error) {
    if (error !== 'cancel') {
      console.error('取消任务失败:', error)
      ElMessage.error(error.response?.data?.message || '取消任务失败')
    }
  } finally {
    cancellingIds.value.delete(item.id)
  }
}

// 删除历史记录项
const handleDelete = async (item) => {
  try {
    await ElMessageBox.confirm(
      '确定要删除这条历史记录吗？',
      '提示',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning',
      }
    )
    
    emit('delete', item)
  } catch {
    // 用户取消删除
  }
}

const formatDate = (date) => {
  if (!date) return ''
  const dateObj = date instanceof Date ? date : new Date(date)
  return dateObj.toLocaleString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit'
  })
}

// 获取状态样式类
const getStatusClass = (status) => {
  switch (status) {
    case 'queued':
      return 'text-amber-500'
    case 'pending':
    case 'processing':
      return 'text-blue-500'
    case 'completed':
      return 'text-green-500'
    case 'failed':
      return 'text-red-500'
    case 'cancelled':
      return 'text-gray-500'
    default:
      return 'text-gray-500'
  }
}

const isActiveStatus = (status) => ACTIVE_STATUSES.includes(status)

// 启动轮询处理中的任务
const startPolling = () => {
  // 停止之前的轮询
  if (historyPollingCancellers.value) {
    historyPollingCancellers.value.cancelAll()
    historyPollingCancellers.value = null
  }

  // 检查是否有处理中的任务
  const pendingTasks = props.items.filter(item => ACTIVE_STATUSES.includes(item.status))

  if (pendingTasks.length === 0) {
    return
  }

  // 轮询历史记录中处理中的任务
  historyPollingCancellers.value = pollPendingTasksInHistory(props.items, {
    onComplete: (taskData, historyItem) => {
      // 任务完成，触发刷新历史记录
      emit('refresh')
    },
    onUpdate: (taskData, historyItem) => {
      // 更新历史记录项的状态
      const item = props.items.find(h => h.task_id === taskData.task_id || h.id === taskData.task_id)
      if (item) {
        item.status = taskData.status
        item.status_display = taskData.status_display
        if (taskData.output_path) {
          item.url = taskData.output_path
        }
        // 如果任务完成，触发刷新以获取完整数据
        if (taskData.status === TaskStatus.COMPLETED) {
          emit('refresh')
        }
      }
    }
  })
}

// 监听 items 变化，初始化图片URL并启动轮询
watch(() => props.items, (newItems) => {
  // 初始化图片URL
  newItems.forEach(item => {
    if (item.url && item.id && !historyImageUrls.value[item.id]) {
      historyImageUrls.value[item.id] = getOriginalImageUrl(item.url)
    }
    // 初始化原图URL
    if (item.id && !historyOriginalImageUrls.value[item.id]) {
      const originalUrl = getHistoryOriginalImageUrl(item)
      if (originalUrl) {
        historyOriginalImageUrls.value[item.id] = originalUrl
      }
    }
  })
  
  // 延迟启动轮询，避免在初始化时重复触发
  setTimeout(() => {
    startPolling()
  }, 100)
}, { deep: true, immediate: true })

// 组件卸载时停止轮询
onUnmounted(() => {
  if (historyPollingCancellers.value) {
    historyPollingCancellers.value.cancelAll()
    historyPollingCancellers.value = null
  }
})
</script>

<style scoped>
.history-panel {
  width: 100%;
  display: flex;
  flex-direction: column;
}

.glass-card {
  background: linear-gradient(135deg, rgba(255, 255, 255, 0.2) 0%, rgba(255, 255, 255, 0.1) 100%);
  backdrop-filter: blur(20px);
  -webkit-backdrop-filter: blur(20px);
  border: 1px solid rgba(255, 255, 255, 0.25);
  border-radius: 16px;
  box-shadow: 
    0 8px 32px rgba(0, 0, 0, 0.12),
    0 2px 8px rgba(0, 0, 0, 0.08),
    inset 0 1px 0 rgba(255, 255, 255, 0.3);
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
}

.history-header {
  display: flex;
  align-items: center;
}

.history-header h3 {
  color: #1f2937;
  margin: 0;
}

.history-header .refresh-btn,
.history-header .close-btn {
  color: #1f2937;
  transition: all 0.3s ease;
}

.history-header .refresh-btn:hover,
.history-header .close-btn:hover {
  background: rgba(0, 0, 0, 0.06);
  color: #111827;
}

.history-header .close-btn.absolute-top-right {
  top: 8px;
  right: 8px;
  position: absolute;
  z-index: 10;
}

.history-item,
.history-item.glass-card {
  overflow: hidden;
  border-radius: 0 !important;
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  position: relative;
  cursor: pointer;
  background: rgba(255, 255, 255, 0.1);
  border: 1px solid rgba(255, 255, 255, 0.15);
  backdrop-filter: blur(10px);
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
}

.history-item :deep(*),
.history-item.glass-card :deep(*) {
  border-radius: 0 !important;
}

.history-info {
  border-radius: 0 !important;
}

.history-info * {
  border-radius: 0 !important;
}

.history-image-placeholder {
  border-radius: 0 !important;
}

/* 确保 glass-card 类不应用圆角到历史记录项 */
.history-item.glass-card {
  border-radius: 0 !important;
}

.history-item.glass-card::before,
.history-item.glass-card::after {
  border-radius: 0 !important;
}

/* 旧的单图样式已废弃，现在使用 history-images-container 和 history-images-row */

/* 悬停放大效果 */
.history-item:hover {
  transform: translateY(-4px) scale(1.02);
  box-shadow: 
    0 12px 32px rgba(0, 0, 0, 0.15),
    0 4px 12px rgba(0, 0, 0, 0.1);
  border-color: rgba(255, 255, 255, 0.3);
  background: rgba(255, 255, 255, 0.15);
}

.action-buttons {
  position: absolute;
  top: 10px;
  right: 10px;
  z-index: 10;
  display: flex;
  gap: 8px;
}

.delete-btn,
.cancel-btn {
  opacity: 1;
  border: 1px solid rgba(255, 255, 255, 0.3);
  backdrop-filter: blur(10px);
  transition: all 0.3s ease;
}

.delete-btn {
  background: linear-gradient(135deg, rgba(239, 68, 68, 0.9) 0%, rgba(220, 38, 38, 0.9) 100%);
  box-shadow: 
    0 4px 12px rgba(239, 68, 68, 0.3),
    inset 0 1px 0 rgba(255, 255, 255, 0.2);
}

.delete-btn:hover {
  transform: scale(1.1);
  box-shadow: 
    0 6px 16px rgba(239, 68, 68, 0.4),
    inset 0 1px 0 rgba(255, 255, 255, 0.3);
}

.cancel-btn {
  background: linear-gradient(135deg, rgba(245, 158, 11, 0.9) 0%, rgba(217, 119, 6, 0.9) 100%);
  box-shadow: 
    0 4px 12px rgba(245, 158, 11, 0.3),
    inset 0 1px 0 rgba(255, 255, 255, 0.2);
}

.cancel-btn:hover {
  transform: scale(1.1);
  box-shadow: 
    0 6px 16px rgba(245, 158, 11, 0.4),
    inset 0 1px 0 rgba(255, 255, 255, 0.3);
}

/* 移除hover效果 */
/* .delete-btn:hover {
  background: rgba(245, 101, 101, 1);
} */

/* 历史记录图片容器 */
.history-images-container {
  cursor: pointer;
  height: 120px;
  overflow: hidden;
  border-radius: 0 !important;
  margin-top: -1px;
  margin-left: -1px;
  margin-right: -1px;
  width: calc(100% + 2px);
}

.history-images-row {
  display: flex;
  width: 100%;
  height: 100%;
  gap: 2px;
}

.history-image-wrapper {
  cursor: pointer;
  height: 120px;
  overflow: hidden;
  border-radius: 0 !important;
  position: relative;
  flex: 1;
}

.history-image-wrapper.full-width {
  flex: 1;
  width: 100%;
}

.history-image-wrapper.history-image-original {
  border-right: 1px solid rgba(255, 255, 255, 0.2);
}

.history-image-wrapper.history-image-result {
  border-left: 1px solid rgba(255, 255, 255, 0.2);
}

.history-image-wrapper :deep(.el-image),
.history-image-wrapper :deep(.el-image__inner),
.history-image-wrapper :deep(.el-image__wrapper) {
  border-radius: 0 !important;
}

.history-image {
  width: 100%;
  height: 120px;
  object-fit: cover;
  transition: transform 0.3s ease;
  border-radius: 0 !important;
}

/* 图片标签 */
.image-label {
  position: absolute;
  bottom: 4px;
  left: 4px;
  background: rgba(0, 0, 0, 0.6);
  color: white;
  font-size: 10px;
  padding: 2px 6px;
  border-radius: 4px;
  backdrop-filter: blur(4px);
  pointer-events: none;
  z-index: 2;
}

.version-tag {
  margin-left: 4px;
  padding: 1px 4px;
  border-radius: 3px;
  background: rgba(72, 118, 255, 0.85);
  font-size: 9px;
}

/* 悬停时图片放大 */
.history-item:hover .history-image {
  transform: scale(1.1);
}

.image-error {
  width: 100%;
  height: 120px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  background: rgba(0, 0, 0, 0.05);
  color: #999;
  font-size: 12px;
  gap: 8px;
}

/* 移除hover效果 - hover-lift类已不再使用 */
/* .hover-lift {
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
}

.hover-lift:hover {
  transform: translateY(-5px);
  box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.1), 0 10px 10px -5px rgba(0, 0, 0, 0.04);
} */

/* 历史记录滚动容器 */
.history-list-scrollable {
  max-height: calc(100vh - 300px);
  overflow-y: auto;
  overflow-x: hidden;
  padding-right: 4px;
  /* Firefox 滚动条样式 */
  scrollbar-width: thin;
  scrollbar-color: rgba(255, 255, 255, 0.3) rgba(255, 255, 255, 0.1);
}

/* Chrome/Safari/Edge 滚动条样式 */
.history-list-scrollable::-webkit-scrollbar {
  width: 8px;
}

.history-list-scrollable::-webkit-scrollbar-track {
  background: rgba(255, 255, 255, 0.1);
  border-radius: 4px;
}

.history-list-scrollable::-webkit-scrollbar-thumb {
  background: rgba(255, 255, 255, 0.3);
  border-radius: 4px;
  /* transition: background 0.3s ease; */
}

/* 移除hover效果 */
/* .history-list-scrollable::-webkit-scrollbar-thumb:hover {
  background: rgba(255, 255, 255, 0.5);
} */

/* 处理中动画遮罩 */
.processing-overlay {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(255, 255, 255, 0.9);
  backdrop-filter: blur(4px);
  -webkit-backdrop-filter: blur(4px);
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  z-index: 5;
  border-radius: 12px;
}

.processing-animation-small {
  width: 40px;
  height: 40px;
  position: relative;
  margin-bottom: 8px;
}

.processing-circle-small {
  position: absolute;
  width: 100%;
  height: 100%;
  border: 3px solid rgba(72, 118, 255, 0.2);
  border-top-color: #4876ff;
  border-radius: 50%;
  animation: spin 1s linear infinite;
}

.processing-text {
  font-size: 12px;
  color: #4876ff;
  font-weight: 500;
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}

/* 占位符样式 */
.history-image-placeholder {
  width: 100%;
  height: 120px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  background: rgba(0, 0, 0, 0.05);
  cursor: pointer;
  /* transition: background 0.3s ease; */
}

/* 移除hover效果 */
/* .history-image-placeholder:hover {
  background: rgba(0, 0, 0, 0.08);
} */
</style>
