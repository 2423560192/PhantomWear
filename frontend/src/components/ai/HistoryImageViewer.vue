<!--
  历史记录图片查看器组件
  作用：在中间区域展示历史记录的图片，自动适应容器大小
  功能：
  - 原图和结果图自动缩放以适应容器，完整显示无需滚动
  - 点击图片可预览原图（Element Plus 的预览功能）
  - 下载原图
  - 压缩图加载失败时自动回退到原图
-->
<template>
  <div v-if="item" class="history-viewer">
    <!-- 显示历史记录图片 - 左右分屏显示原图和结果图 -->
    <div class="flex-1 flex flex-col min-h-0">
      <div class="flex-1 grid grid-cols-2 gap-4 min-h-0" style="height: 100%;">
        <!-- 左边：原图区域 -->
        <div class="flex flex-col border border-gray-200 rounded-lg overflow-hidden" style="height: 100%;">
          <div class="text-center py-2 border-b border-gray-200 bg-gray-50/50 flex-shrink-0">
            <span class="text-sm font-medium text-gray-600">原图</span>
          </div>
          <div class="flex-1 history-image-container min-h-0">
            <el-image 
              v-if="originalImageUrl" 
              :src="originalImageUrl" 
              fit="contain" 
              class="history-image-auto-fit"
              :preview-src-list="[originalImageUrl]"
              :initial-index="0"
              preview-teleported
            >
              <template #error>
                <div class="text-center text-gray-400">
                  <el-icon :size="48" class="mb-2"><Picture /></el-icon>
                  <p class="text-sm">原图加载失败</p>
                </div>
              </template>
            </el-image>
            <div v-else class="text-center text-gray-400">
              <el-icon :size="48" class="mb-2"><Picture /></el-icon>
              <p class="text-sm">暂无原图</p>
            </div>
          </div>
        </div>
        
        <!-- 右边：结果图区域 -->
        <div class="flex flex-col border border-gray-200 rounded-lg overflow-hidden" style="height: 100%;">
          <div class="text-center py-2 border-b border-gray-200 bg-gray-50/50 flex-shrink-0">
            <span class="text-sm font-medium text-gray-600">处理结果</span>
          </div>
          <div class="flex-1 history-image-container min-h-0">
            <el-image 
              v-if="imageUrl" 
              :src="imageUrl" 
              fit="contain"
              class="history-image-auto-fit"
              :preview-src-list="[imageUrl]"
              :initial-index="0"
              preview-teleported
            >
              <template #error>
                <div class="text-center text-gray-400">
                  <el-icon :size="48" class="mb-2"><Picture /></el-icon>
                  <p class="text-sm">图片加载失败</p>
                </div>
              </template>
            </el-image>
            <div v-else class="text-center text-gray-400">
              <el-icon :size="48" class="mb-2"><Picture /></el-icon>
              <p class="text-sm">暂无结果图</p>
            </div>
          </div>
        </div>
      </div>
      <!-- 操作按钮 -->
      <div class="flex justify-center items-center mt-4 gap-2 flex-nowrap overflow-x-auto result-actions flex-shrink-0">
        <el-button type="primary" @click="downloadImage" class="flex-shrink-0">
          <span class="flex items-center gap-2">
            <el-icon><Download /></el-icon>
            下载结果
          </span>
        </el-button>
      </div>
      <div class="mt-4 text-sm text-gray-500 text-center">
        <p>查看时间: {{ formatDate(item.date) }}</p>
        <p v-if="item.status_display" class="mt-1">{{ item.status_display }}</p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch } from 'vue'
import { 
  Download,
  Picture
} from '@element-plus/icons-vue'
import { getOriginalImageUrl } from '../../utils/imageUrl'

const props = defineProps({
  item: {
    type: Object,
    default: null
  }
})

const currentImageUrl = ref('')
const originalImageUrl = ref('')

// 获取文件基础URL
const getFileBaseUrl = () => {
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

// 获取原图URL
const getHistoryOriginalImageUrl = (item) => {
  if (!item) return ''
  
  // 优先使用 original_image_path，然后使用 image_path
  const imagePath = item.original_image_path || item.image_path || ''
  if (!imagePath) return ''
  
  // 如果已经是完整的URL（http/https），直接返回
  if (imagePath.startsWith('http://') || imagePath.startsWith('https://')) {
    return imagePath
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
    return baseUrl ? `${baseUrl}${finalPath}` : finalPath
  }
  
  // 其他情况，使用 normalizePath 和 resolveDownloadUrl 处理
  const normalized = normalizePath(imagePath)
  const url = resolveDownloadUrl(normalized)
  
  // 确保返回的是有效的URL（以http://或https://开头）
  if (url && (url.startsWith('http://') || url.startsWith('https://'))) {
    return url
  }
  
  return ''
}

// 初始化图片URL（直接使用原图，避免压缩图404）
const initImageUrl = () => {
  if (!props.item?.url) {
    currentImageUrl.value = ''
    return
  }
  
  currentImageUrl.value = getOriginalImageUrl(props.item.url)
}

// 计算图片URL
const imageUrl = computed(() => {
  return currentImageUrl.value
})

// 格式化日期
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


// 下载图片（始终下载原图）
const downloadImage = () => {
  if (!props.item?.url) return
  
  // 下载时使用原图URL，而不是当前显示的URL（可能是压缩图）
  const originalUrl = getOriginalImageUrl(props.item.url)
  
  const link = document.createElement('a')
  link.href = originalUrl
  link.download = props.item.url.split('/').pop() || 'image.png'
  link.target = '_blank'
  document.body.appendChild(link)
  link.click()
  document.body.removeChild(link)
}

// 监听 item 变化，更新图片URL
watch(() => props.item, (newItem) => {
  if (newItem) {
    // 初始化图片URL
    initImageUrl()
    // 初始化原图URL
    originalImageUrl.value = getHistoryOriginalImageUrl(newItem)
  }
}, { immediate: true })
</script>

<style scoped>
.history-viewer {
  height: 100%;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.history-image-container {
  position: relative;
  width: 100%;
  height: 100%;
  min-height: 0;
  overflow: hidden;
  display: flex;
  align-items: center;
  justify-content: center;
}

.history-image-auto-fit {
  width: 100%;
  height: 100%;
  cursor: pointer;
}

/* 确保 el-image 内部图片正确显示 */
.history-image-container :deep(.el-image) {
  width: 100%;
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
}

.history-image-container :deep(.el-image__inner) {
  max-width: 100%;
  max-height: 100%;
  width: auto;
  height: auto;
  object-fit: contain;
}

.result-actions {
  flex-wrap: nowrap;
  gap: 12px;
  width: 100%;
  max-width: 100%;
}

.result-actions :deep(.el-button) {
  border-radius: 9999px !important;
  padding: 10px 18px !important;
  font-size: 13px;
  min-height: 36px;
  white-space: nowrap;
}

/* 横向滚动条样式 */
.result-actions::-webkit-scrollbar {
  height: 6px;
}

.result-actions::-webkit-scrollbar-track {
  background: transparent;
  border-radius: 3px;
}

.result-actions::-webkit-scrollbar-thumb {
  background: rgba(255, 255, 255, 0.3);
  border-radius: 3px;
  transition: background 0.2s ease;
}

.result-actions::-webkit-scrollbar-thumb:hover {
  background: rgba(255, 255, 255, 0.5);
}
</style>


