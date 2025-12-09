<template>
  <div class="ai-feature">
    <div class="grid grid-cols-1 lg:grid-cols-12 gap-2">
      <div class="lg:col-span-3 flex flex-col gap-2 h-[calc(100vh-152px)]">
        <!-- 功能标题 - 放在左侧区域上方 -->
    <AIFeatureHeader
      :title="'AI矢量化'"
      :description="'将位图自动转换为高质量矢量文件，适合印花、服装、LOGO 等场景'"
      :icon="Picture"
      :cost-tag="''"
      :tooltip="'支持 EPS / SVG 输出，可直接用于制版或再次编辑。上传越清晰的图片，矢量化效果越好。'"
      variant="default"
      class="compact-header flex-shrink-0"
    />

        <div class="glass-card p-3 rounded-xl flex-1 flex flex-col min-h-0 overflow-hidden">
          <div class="flex-1 overflow-y-auto upload-scroll-area space-y-3">
            <ImageUploadBox 
              v-model="file"
              @change="handleFileChange"
            />
            
            <div class="mt-3">
              <div class="flex items-center justify-between mb-2">
                <h3 class="text-sm font-medium text-black">矢量化设置</h3>
                <el-tag 
                  size="small" 
                  effect="plain"
                  class="cost-tag-inline text-xs py-0.5 px-2 bg-gray-100 dark:bg-gray-800 text-black border-gray-300 dark:border-gray-600 rounded-full"
                >
                  消耗: 15积分
                </el-tag>
              </div>

              <div class="mb-4">
                <label class="block text-sm font-medium mb-2">输出格式</label>
                <el-radio-group v-model="form.format" size="large" class="format-group">
                  <el-radio-button value="eps">EPS</el-radio-button>
                  <el-radio-button value="svg">SVG</el-radio-button>
                </el-radio-group>
                <p class="text-xs text-gray-500 mt-2">
                  EPS 适合印花制版，SVG 更适合网页或继续编辑。
                </p>
              </div>

              <el-alert
                title="确保上传清晰、对比明显的图片以获取最佳结果"
                type="info"
                :closable="false"
                show-icon
              />
              
            </div>
            
            <ProcessingLogs :logs="logs" />
          </div>
          <div class="pt-3 flex justify-center">
            <el-button
              type="primary"
              size="default"
              :loading="loading"
              :disabled="!file"
              @click="handleSubmit"
              class="modern-submit-btn w-full max-w-[240px]"
            >
              <span class="flex items-center gap-2">
                <el-icon><MagicStick /></el-icon>
                开始矢量化
              </span>
            </el-button>
          </div>
        </div>
      </div>
      
      <div class="lg:col-span-9 h-[calc(100vh-152px)]">
        <div class="glass-card p-3 rounded-xl h-full overflow-y-auto relative">
          <div class="flex flex-col h-full">
            <div class="flex items-center justify-between mb-3 relative z-30 flex-shrink-0">
              <h3 class="text-lg font-medium">处理结果</h3>
              <div class="flex items-center gap-2">
              <el-tag v-if="activeResultMeta?.format" type="success" effect="plain">
                {{ activeResultMeta.format.toUpperCase() }}
              </el-tag>
                <el-button 
                  text 
                  @click="showHistoryDrawer = !showHistoryDrawer"
                  class="history-trigger-btn"
                  v-if="!showHistoryDrawer"
                >
                  <span class="flex items-center gap-1">
                    <el-icon><Document /></el-icon>
                    历史记录
                  </span>
                </el-button>
              </div>
            </div>
            
            <div class="flex-1 overflow-y-auto min-h-0">
              <!-- 空状态提示 - 左右分屏布局 -->
              <div v-if="!activeResultMeta && !loading" class="h-full grid grid-cols-2 gap-4">
                <!-- 左边：原图区域 -->
                <div class="flex flex-col h-full border border-dashed border-gray-300 rounded-lg">
                  <div class="text-center py-2 border-b border-gray-200 bg-gray-50/50 rounded-t-lg">
                    <span class="text-sm font-medium text-gray-600">上传的预览图</span>
                  </div>
                  <div class="flex-1 flex items-center justify-center p-4">
                    <div v-if="activeOriginalPreviewUrl" class="w-full h-full flex items-center justify-center">
                      <el-image :src="activeOriginalPreviewUrl" fit="contain" class="max-h-full max-w-full rounded" />
                    </div>
                    <div v-else class="text-center text-gray-400">
                      <el-icon :size="48" class="mb-2"><Picture /></el-icon>
                      <p class="text-sm">请先上传图片</p>
                    </div>
                  </div>
                </div>
                <!-- 右边：结果区域 -->
                <div class="flex flex-col h-full border border-dashed border-gray-300 rounded-lg">
                  <div class="text-center py-2 border-b border-gray-200 bg-gray-50/50 rounded-t-lg">
                    <span class="text-sm font-medium text-gray-600">处理的结果图</span>
                  </div>
                  <div class="flex-1 flex flex-col items-center justify-center text-center p-4">
              <el-icon :size="48" class="text-white mb-4"><Picture /></el-icon>
                    <p class="text-white font-medium">上传位图并点击“开始矢量化”按钮开始处理</p>
              <p class="text-sm text-white/80 mt-2">或从右侧历史记录中选择结果查看/下载</p>
                  </div>
                </div>
            </div>
            
              <!-- 处理中状态 - 左右分屏布局 -->
              <div v-if="loading" class="h-full grid grid-cols-2 gap-4">
                <!-- 左边：原图区域 -->
                <div class="flex flex-col h-full border border-dashed border-gray-300 rounded-lg">
                  <div class="text-center py-2 border-b border-gray-200 bg-gray-50/50 rounded-t-lg">
                    <span class="text-sm font-medium text-gray-600">上传的预览图</span>
                  </div>
                  <div class="flex-1 flex items-center justify-center p-4">
                    <div v-if="activeOriginalPreviewUrl" class="w-full h-full flex items-center justify-center">
                      <el-image :src="activeOriginalPreviewUrl" fit="contain" class="max-h-full max-w-full rounded" />
                    </div>
                  </div>
                </div>
                <!-- 右边：处理中 -->
                <div class="flex flex-col h-full border border-dashed border-gray-300 rounded-lg">
                  <div class="text-center py-2 border-b border-gray-200 bg-gray-50/50 rounded-t-lg">
                    <span class="text-sm font-medium text-gray-600">处理的结果图</span>
                  </div>
                  <div class="flex-1 flex flex-col items-center justify-center p-4 space-y-4">
            <ProcessingDisplay
              :message="processingMessage"
              :sub-message="processingSubMessage"
              :progress="progress"
              :show-progress="true"
            />
            <el-alert
                      v-if="showQueueAlert"
              type="warning"
              :closable="false"
              show-icon
            >
                      <template #default>
                <p v-for="line in queueAlertLines" :key="line">{{ line }}</p>
              </template>
            </el-alert>
                  </div>
                </div>
              </div>
              
              <!-- 有结果状态 - 左右分屏布局 -->
              <div v-if="activeResultMeta && !loading" class="h-full flex flex-col">
                <div class="flex-1 grid grid-cols-2 gap-4 min-h-0">
                  <!-- 左边：原图区域 -->
                  <div class="flex flex-col h-full border border-gray-200 rounded-lg overflow-hidden">
                    <div class="text-center py-2 border-b border-gray-200 bg-gray-50/50">
                      <span class="text-sm font-medium text-gray-600">上传的预览图</span>
                </div>
                    <div class="flex-1 flex items-center justify-center p-4 overflow-hidden">
                      <el-image 
                        v-if="activeOriginalPreviewUrl" 
                        :src="activeOriginalPreviewUrl" 
                        fit="contain" 
                        class="max-h-full max-w-full rounded"
                        :preview-src-list="[activeOriginalPreviewUrl]"
                      />
                    </div>
                  </div>
                  <!-- 右边：结果区域 -->
                  <div class="flex flex-col h-full border border-gray-200 rounded-lg overflow-hidden">
                    <div class="text-center py-2 border-b border-gray-200 bg-gray-50/50">
                      <span class="text-sm font-medium text-gray-600">处理的结果图</span>
                    </div>
                    <div class="flex-1 flex items-center justify-center p-4 overflow-hidden">
                      <el-image 
                        v-if="activePreviewUrl"
                        :src="activePreviewUrl" 
                        fit="contain" 
                        class="max-h-full max-w-full rounded cursor-pointer"
                        :preview-src-list="[activePreviewUrl]"
                      />
                      <el-alert
                        v-else
                        type="info"
                        :closable="false"
                        class="mb-4"
                        title="当前格式暂不支持在线预览，请使用下载按钮下载文件查看。"
                      />
                    </div>
                  </div>
                </div>
                <!-- 操作按钮 -->
                <div class="flex justify-center items-center mt-4 gap-2 flex-nowrap overflow-x-auto result-actions flex-shrink-0">
                <el-button
                    v-if="selectedHistoryItem"
                    type="primary"
                    @click="handlePublishToWorks"
                    class="flex-shrink-0"
                  >
                    <span class="flex items-center gap-2">
                      <el-icon><Promotion /></el-icon>
                      发布到作品广场
                    </span>
                  </el-button>
                  <!-- 单图结果：显示单个下载按钮 -->
                  <el-button
                    v-if="(!result?.output_paths || result.output_paths.length <= 1) && activeResultMeta && (activeResultMeta.download_url || activeResultMeta.raw_path)"
                  type="primary"
                  @click="downloadVectorFile(activeResultMeta)"
                    class="flex-shrink-0"
                >
                  <span class="flex items-center gap-2">
                    <el-icon><Document /></el-icon>
                    下载矢量文件
                  </span>
                </el-button>
                  <!-- 多图结果：显示多个下载按钮 -->
                <el-button
                    v-for="(path, index) in (result?.output_paths && result.output_paths.length > 1 ? result.output_paths : [])"
                    :key="index"
                  type="primary"
                    size="default"
                    @click="downloadVectorFileByIndex(index)"
                    class="flex-shrink-0"
                >
                  <span class="flex items-center gap-2">
                      <el-icon><Document /></el-icon>
                      下载结果{{ index + 1 }}
                  </span>
                </el-button>
                <el-button
                  v-if="selectedHistoryItem"
                  @click="closePreview"
                    class="flex-shrink-0"
                >
                  <span class="flex items-center gap-2">
                    <el-icon><Close /></el-icon>
                    关闭预览
                  </span>
                </el-button>
                </div>
              </div>
        </div>
      </div>
      
          <!-- 历史记录抽屉 - 在处理结果容器内 -->
          <el-drawer
            v-model="showHistoryDrawer"
            direction="rtl"
            size="320px"
            class="history-drawer-inner"
            :with-header="false"
            :modal="false"
            :append-to-body="false"
            :style="{ '--el-drawer-bg-color': 'transparent', background: 'transparent', backgroundColor: 'transparent' }"
          >
            <template #default>
              <div class="history-drawer-content">
          <AIHistoryPanel 
            :items="historyItems" 
            :loading="historyLoading" 
                  :show-close-button="true"
            @refresh="fetchHistory" 
            @view="viewHistoryItem"
            @delete="handleDeleteHistory"
                  @close="showHistoryDrawer = false"
          />
              </div>
            </template>
          </el-drawer>
        </div>
      </div>
    </div>

    <!-- 发布到作品广场对话框 -->
    <el-dialog
      v-model="showPublishDialog"
      title="发布到作品广场"
      width="600px"
      :close-on-click-modal="false"
    >
      <el-form
        ref="publishFormRef"
        :model="publishForm"
        :rules="publishRules"
        label-width="80px"
      >
        <el-form-item label="作品图片">
          <div class="publish-image-preview">
            <img v-if="publishImageUrl" :src="publishImageUrl" alt="作品预览" class="preview-image" />
            <div v-else class="preview-placeholder">
              <el-icon :size="48"><Picture /></el-icon>
              <p>暂无图片</p>
            </div>
          </div>
        </el-form-item>
        
        <el-form-item label="作品标题" prop="title">
          <el-input
            v-model="publishForm.title"
            placeholder="请输入作品标题"
            maxlength="120"
            show-word-limit
          />
        </el-form-item>
        
        <el-form-item label="作品描述" prop="description">
          <el-input
            v-model="publishForm.description"
            type="textarea"
            :rows="4"
            placeholder="请输入作品描述（可选）"
            maxlength="500"
            show-word-limit
          />
        </el-form-item>
        
        <el-form-item label="作品分类" prop="category">
          <el-input
            v-model="publishForm.category"
            placeholder="请输入作品分类（可选）"
            maxlength="50"
          />
        </el-form-item>
        
        <el-form-item label="标签" prop="tags">
          <el-input
            v-model="publishForm.tagsInput"
            placeholder="请输入标签，多个标签用逗号分隔（可选）"
            @blur="handlePublishTagsBlur"
          />
        </el-form-item>
        
        <el-form-item label="价格" prop="price">
          <el-input-number
            v-model="publishForm.price"
            :min="0"
            :max="10000"
            :precision="0"
            placeholder="0表示免费"
          />
          <span style="margin-left: 10px; color: #909399;">积分（0表示免费）</span>
        </el-form-item>
      </el-form>
      
      <template #footer>
        <el-button @click="showPublishDialog = false">取消</el-button>
        <el-button type="primary" @click="handlePublishSubmit" :loading="publishing">
          发布
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted, onActivated, onBeforeUnmount, watch } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Picture, MagicStick, Document, Close, Promotion } from '@element-plus/icons-vue'
import api from '../../api'
import { useUserStore } from '../../stores/user'
import AIHistoryPanel from '../../components/ai/AIHistoryPanel.vue'
import ImageUploadBox from '../../components/ai/ImageUploadBox.vue'
import AIFeatureHeader from '../../components/ai/AIFeatureHeader.vue'
import ProcessingLogs from '../../components/ai/ProcessingLogs.vue'
import ProcessingDisplay from '../../components/ai/ProcessingDisplay.vue'
import { emitScoreChanged } from '../../utils/scoreSync'
import { pollTaskStatus, TaskStatus } from '../../utils/taskPolling'
import { getOriginalImageUrl } from '../../utils/imageUrl'

const file = ref(null)
const fileUrl = ref('')
const originalImagePath = ref('')
const loading = ref(false)
const result = ref(null)
const logs = ref([])
const historyLoading = ref(false)
const historyItems = ref([])
const showHistoryDrawer = ref(false)
const progress = ref(0)
const cancelPolling = ref(null)
const selectedHistoryItem = ref(null)
const currentTaskId = ref(null)
const queueInfo = reactive({
  inQueue: false,
  position: 0,
  queueLength: 0,
  activeSlots: 0,
  maxSlots: 1
})
const TASK_STORAGE_KEY = 'ai_vectorization_task'
const VIEW_STATE_STORAGE_KEY = 'ai_vectorization_state'
const PAGE_LOADED_KEY = 'ai_vectorization_page_loaded'


const form = reactive({
  format: 'eps'
})

// 保存配置到localStorage
const saveConfig = () => {
  const config = {
    format: form.format
  }
  localStorage.setItem('ai_vectorization_config', JSON.stringify(config))
}

// 恢复配置从localStorage
const restoreConfig = () => {
  const savedConfig = localStorage.getItem('ai_vectorization_config')
  if (savedConfig) {
    try {
      const config = JSON.parse(savedConfig)
      if (config.format) form.format = config.format
    } catch (error) {
      console.error('恢复配置失败:', error)
    }
  }
}

// 监听参数变化，自动保存
watch(() => form.format, () => saveConfig())

const userStore = useUserStore()
const router = useRouter()

const stripTrailingSlash = (value = '') => value.replace(/\/+$/, '')

const getBrowserProtocol = () => (typeof window !== 'undefined' ? window.location.protocol : 'https:')

const getFileBaseUrl = () => {
  const envFileBase = stripTrailingSlash(import.meta.env.VITE_FILE_BASE_URL || '')
  if (envFileBase) return envFileBase

  const envApiBase = stripTrailingSlash(import.meta.env.VITE_API_BASE_URL || '')
  if (envApiBase) {
    const withoutApi = stripTrailingSlash(envApiBase.replace(/\/api$/i, ''))
    return withoutApi || envApiBase
  }

  if (typeof window !== 'undefined') {
    return window.location.origin
  }

  return ''
}

const fileBaseUrl = getFileBaseUrl()

const getDefaultBaseUrl = () => {
  if (typeof window !== 'undefined') {
    return window.location.origin
  }
  return ''
}

const normalizePath = (path) => {
  if (!path) return ''
  const normalized = path.replace(/\\/g, '/')
  if (normalized.startsWith('http://') || normalized.startsWith('https://')) {
    return normalized
  }
  if (normalized.startsWith('//')) {
    return `${getBrowserProtocol()}${normalized}`
  }
  if (normalized.startsWith('/')) {
    return normalized
  }
  return `/${normalized.replace(/^\/+/, '')}`
}

const cleanupObjectUrl = () => {
  if (fileUrl.value && fileUrl.value.startsWith('blob:')) {
    URL.revokeObjectURL(fileUrl.value)
  }
}

const setFilePreviewUrl = (value) => {
  cleanupObjectUrl()
  fileUrl.value = value || ''
}

const getDisplayUrl = (value) => {
  if (!value) return ''
  if (
    value.startsWith('blob:') ||
    value.startsWith('data:') ||
    value.startsWith('http://') ||
    value.startsWith('https://')
  ) {
    return value
  }
  const normalized = normalizePath(value)
  return resolveDownloadUrl(normalized)
}

const uploadedImagePreviewUrl = computed(() => {
  if (fileUrl.value) {
    return getDisplayUrl(fileUrl.value)
  }
  if (originalImagePath.value) {
    return getDisplayUrl(originalImagePath.value)
  }
  return ''
})

const historyOriginalPreviewUrl = computed(() => {
  if (!selectedHistoryItem.value) return ''
  return getDisplayUrl(
    selectedHistoryItem.value.image_path || selectedHistoryItem.value.original_image_path
  )
})

const activeOriginalPreviewUrl = computed(() => {
  if (selectedHistoryItem.value) {
    return historyOriginalPreviewUrl.value
  }
  return uploadedImagePreviewUrl.value
})

watch(file, (newFile) => {
  if (!newFile) {
    setFilePreviewUrl('')
    originalImagePath.value = ''
    return
  }

  if (typeof newFile === 'string') {
    originalImagePath.value = newFile
    setFilePreviewUrl(getDisplayUrl(newFile))
    return
  }

  setFilePreviewUrl(URL.createObjectURL(newFile))
  originalImagePath.value = ''
})

const setOriginalImageFromTask = (taskData) => {
  if (!taskData) return
  const rawPath = taskData.backup_path || taskData.image_path || ''
  if (!rawPath) return
  const normalized = normalizePath(rawPath)
  originalImagePath.value = normalized
  setFilePreviewUrl(getDisplayUrl(normalized))
}

const resolveDownloadUrl = (url) => {
  if (!url) return ''
  const baseUrl = fileBaseUrl || getDefaultBaseUrl()
  if (url.startsWith('http://') || url.startsWith('https://')) {
    return url
  }
  if (url.startsWith('//')) {
    return `${getBrowserProtocol()}${url}`
  }
  if (url.startsWith('/')) {
    return baseUrl ? `${baseUrl}${url}` : url
  }
  if (!baseUrl) {
    return url
  }
  return `${baseUrl}/${url}`
}

const extractFileName = (path) => {
  if (!path) return ''
  const segments = path.split(/[/\\]/)
  return segments[segments.length - 1] || ''
}

const decodeFileName = (value = '') => {
  if (!value) return ''
  try {
    return decodeURIComponent(value)
  } catch (err) {
    return value
  }
}

const extractExtension = (path) => {
  if (!path) return ''
  const match = path.split('.').pop()
  return match ? match.toLowerCase() : ''
}

const buildVectorMeta = (rawPath, extra = {}) => {
  const normalizedPath = normalizePath(rawPath)
  const downloadUrl = resolveDownloadUrl(normalizedPath || rawPath) || normalizedPath || rawPath
  const originalFileName = extractFileName(rawPath) || extra.file_name || ''
  const decodedFileName = decodeFileName(originalFileName)
  const format = (extractExtension(originalFileName || decodedFileName) || extra.format || form.format || 'eps').toLowerCase()

  return {
    output_path: downloadUrl,
    download_url: downloadUrl,
    raw_path: normalizedPath || rawPath,
    file_name: decodedFileName,
    original_file_name: originalFileName,
    format,
    completed_at: extra.completed_at || new Date(),
    fromHistory: !!extra.fromHistory
  }
}

const activeResultMeta = computed(() => {
  if (result.value) {
    return result.value
  }
  if (selectedHistoryItem.value) {
    return selectedHistoryItem.value
  }
  return null
})

const previewableFormats = ['png', 'jpg', 'jpeg', 'webp']

const activePreviewUrl = computed(() => {
  const meta = activeResultMeta.value
  if (!meta) return ''
  if (!previewableFormats.includes(meta.format)) {
    return ''
  }
  const normalized = normalizePath(meta.download_url || meta.raw_path)
  return resolveDownloadUrl(normalized)
})

const resetQueueInfo = () => {
  queueInfo.inQueue = false
  queueInfo.position = 0
  queueInfo.queueLength = 0
  queueInfo.activeSlots = 0
  queueInfo.maxSlots = 1
}

const updateQueueInfo = (meta = {}) => {
  if (!meta) return
  const queueSize = meta.queue_size ?? meta.queueSize
  const queuePosition = meta.queue_position ?? meta.queuePosition
  const inQueue = meta.in_queue ?? meta.inQueue
  const activeSlots = meta.active_slots ?? meta.activeSlots
  const maxSlots = meta.max_slots ?? meta.maxSlots

  if (typeof maxSlots === 'number' && maxSlots > 0) {
    queueInfo.maxSlots = maxSlots
  }
  if (typeof activeSlots === 'number') {
    queueInfo.activeSlots = activeSlots
  }
  if (typeof queueSize === 'number') {
    queueInfo.queueLength = queueSize
  }
  if (typeof queuePosition === 'number') {
    queueInfo.position = queuePosition
  }
  if (typeof inQueue === 'boolean') {
    queueInfo.inQueue = inQueue
  } else if (typeof queuePosition === 'number') {
    queueInfo.inQueue = queuePosition > 0
  } else {
    queueInfo.inQueue = false
  }

  if (!queueInfo.inQueue && queueInfo.queueLength === 0) {
    queueInfo.position = 0
  }
}

const processingMessage = computed(() =>
  queueInfo.inQueue ? '排队中，请稍候...' : 'AI 正在矢量化中...'
)

const processingSubMessage = computed(() => {
  if (queueInfo.inQueue) {
    const ahead = Math.max((queueInfo.position || 1) - 1, 0)
    return ahead > 0
      ? `前面还有 ${ahead} 个任务，系统会自动按顺序处理`
      : '即将开始处理，请保持页面开启'
  }
  return '请耐心等待 10-40 秒，窗口保持开启'
})

const showQueueAlert = computed(() => queueInfo.inQueue)

const queueAlertLines = computed(() => {
  if (!showQueueAlert.value) return []
  const lines = []
  if (queueInfo.queueLength > 0) {
    lines.push(`当前排队任务数：${queueInfo.queueLength}`)
  }
  if (queueInfo.inQueue) {
    lines.push(`您当前排在第 ${queueInfo.position || 1} 位`)
  }
  return lines
})

const saveTaskStateToStorage = () => {
  try {
    const statePayload = {
      taskId: currentTaskId.value,
      fileUrl: fileUrl.value,
      originalImagePath: originalImagePath.value,
      result: result.value,
      loading: loading.value,
      progress: progress.value,
      logs: [...logs.value],
      timestamp: Date.now()
    }
    localStorage.setItem(VIEW_STATE_STORAGE_KEY, JSON.stringify(statePayload))
  } catch (error) {
    console.error('保存矢量化状态失败:', error)
  }
}

const clearSavedTaskState = () => {
  localStorage.removeItem(VIEW_STATE_STORAGE_KEY)
}

let saveStateTimeout = null
watch([currentTaskId, fileUrl, originalImagePath, result, loading, logs], () => {
  if (saveStateTimeout) {
    clearTimeout(saveStateTimeout)
  }
  saveStateTimeout = setTimeout(() => {
    saveTaskStateToStorage()
  }, 400)
}, { deep: true })

const handleFileChange = (uploadFile) => {
  // 区分三种情况：
  // 1）真正的新上传文件（File / Blob 对象等）→ 视为开启新任务，清理旧状态
  // 2）字符串路径（从恢复状态 / 其他页面切回时的回写）→ 只更新预览，不清理任务ID
  // 3）null/undefined（用户主动清空上传框）→ 清理预览，但不动任务ID（后台任务继续跑）
  if (uploadFile && typeof uploadFile !== 'string') {
    // 情况 1：用户选择了新文件，视为开始新的任务输入
    result.value = null
    loading.value = false
    logs.value = []
    progress.value = 0
    currentTaskId.value = null
    originalImagePath.value = ''
    
    // 取消之前的轮询
    if (cancelPolling.value) {
      cancelPolling.value()
      cancelPolling.value = null
    }
    
    // 清除之前保存的任务ID（上传新图片时）
    localStorage.removeItem(TASK_STORAGE_KEY)
    clearSavedTaskState()
  
  file.value = uploadFile
  } else if (typeof uploadFile === 'string') {
    // 情况 2：字符串路径，多半是从本地缓存 / 其他页面恢复，不应清理任务状态
    file.value = uploadFile
    originalImagePath.value = uploadFile
    setFilePreviewUrl(getDisplayUrl(uploadFile))
  } else {
    // 情况 3：上传框被清空，只清理前端预览，保留任务ID和进度，方便后台任务继续
    file.value = null
    originalImagePath.value = ''
    setFilePreviewUrl('')
  }
  
  saveTaskStateToStorage()
}

const ensureAuthenticated = async () => {
  if (userStore.isAuthenticated) {
    return true
  }

  const target = router.currentRoute.value.fullPath
  ElMessage.warning('请先登录再使用AI功能')
  router.push(`/login?redirect=${encodeURIComponent(target)}`)
  return false
}

const handleSubmit = async () => {
  if (!file.value) {
    ElMessage.warning('请先上传图片')
    return
  }
  
  // 如果 file.value 是 URL 字符串（从恢复状态来的），尝试从该路径获取文件对象
  let fileToUpload = file.value
  let isFileFromUrl = false // 标记文件是否从 URL 获取
  if (typeof file.value === 'string') {
    try {
      // 使用 getDisplayUrl 构建完整的URL（与显示逻辑一致）
      let fileUrl = getDisplayUrl(file.value)
      
      // 如果 getDisplayUrl 返回空或无效，尝试直接使用原值构建URL
      if (!fileUrl || (!fileUrl.startsWith('http://') && !fileUrl.startsWith('https://') && !fileUrl.startsWith('blob:') && !fileUrl.startsWith('data:'))) {
        const normalized = normalizePath(file.value)
        fileUrl = resolveDownloadUrl(normalized)
      }
      
      // 如果仍然是 blob 或 data URL，说明是本地生成的对象URL，无法重新获取
      if (fileUrl.startsWith('blob:') || fileUrl.startsWith('data:')) {
        ElMessage.warning('无法从缓存路径获取文件，请重新上传图片')
    return
      }
      
      // 确保是完整的 HTTP/HTTPS URL
      if (!fileUrl.startsWith('http://') && !fileUrl.startsWith('https://')) {
        ElMessage.warning('无法从缓存路径获取文件，请重新上传图片')
        return
      }
      
      // 从URL获取文件（优先使用后端 API，避免携带 cookies 触发 431）
      let blob
      
      // 如果 URL 是后端 API 路径，使用 axios 并明确设置 withCredentials: false
      if (fileUrl.includes('/api/ai/files/')) {
        try {
          // 提取 API 路径（移除域名部分）
          const apiPath = fileUrl.replace(/^https?:\/\/[^\/]+/, '')
          const response = await api.get(apiPath, {
            responseType: 'blob',
            withCredentials: false // 明确不携带 cookies
          })
          blob = response.data
        } catch (axiosError) {
          // 处理不同的错误状态码
          if (axiosError.response?.status === 431) {
            throw new Error('HTTP 431: 请求头过大，可能是 cookies 过大导致。请清除浏览器 cookies 后重试，或重新上传图片')
          } else if (axiosError.response?.status === 404) {
            console.warn('文件不存在（404），原始路径:', file.value, '解析后的URL:', fileUrl)
            throw new Error('文件不存在（404），文件可能已被删除或路径不正确。请重新上传图片')
          } else if (axiosError.response?.status) {
            throw new Error(`获取文件失败（HTTP ${axiosError.response.status}），请重新上传图片`)
          }
          throw axiosError
        }
      } else {
        // 对于其他 URL，使用 fetch 并设置 credentials: 'omit'
      const response = await fetch(fileUrl, {
        method: 'GET',
          credentials: 'omit', // 不携带 cookies
        cache: 'no-store',
        headers: {
          Accept: 'image/*'
        }
      })
      
      if (!response.ok) {
          // 处理不同的错误状态码
          if (response.status === 431) {
            throw new Error('HTTP 431: 请求头过大，可能是 cookies 过大导致。请清除浏览器 cookies 后重试，或重新上传图片')
          } else if (response.status === 404) {
            console.warn('文件不存在（404），原始路径:', file.value, '解析后的URL:', fileUrl)
            throw new Error('文件不存在（404），文件可能已被删除或路径不正确。请重新上传图片')
          }
        throw new Error(`HTTP ${response.status}: ${response.statusText}`)
      }
      
        blob = await response.blob()
      }
      
      // 验证返回的是图片类型
      if (!blob.type || !blob.type.startsWith('image/')) {
        throw new Error('返回的不是图片文件')
      }
      
      // 从URL中提取文件名，处理URL编码
      let fileName = 'image.jpg'
      try {
        const urlParts = fileUrl.split('/')
        const lastPart = urlParts[urlParts.length - 1]
        if (lastPart) {
          // 尝试解码文件名
          fileName = decodeURIComponent(lastPart.split('?')[0]) || lastPart.split('?')[0] || 'image.jpg'
        }
      } catch (e) {
        // 解码失败，使用默认文件名
      }
      
      // 如果文件名没有扩展名，从 blob type 推断
      if (!fileName.includes('.')) {
        const ext = blob.type.split('/')[1] || 'jpg'
        fileName = `image.${ext}`
      }
      
      fileToUpload = new File([blob], fileName, { type: blob.type || 'image/jpeg' })
      isFileFromUrl = true // 标记文件是从 URL 获取的
    } catch (error) {
      console.error('从缓存路径获取文件失败:', error)
      const errorMessage = error.message || error.response?.data?.message || '请重新上传图片'
      ElMessage.warning(`无法从缓存路径获取文件: ${errorMessage}`)
      return
    }
  }
  
  const authed = await ensureAuthenticated()
  if (!authed) return

  selectedHistoryItem.value = null
  result.value = null
  resetQueueInfo()
  logs.value = ['开始上传图片...']
  progress.value = 5
  loading.value = true
  
  if (cancelPolling.value) {
    cancelPolling.value()
    cancelPolling.value = null
  }
  
  // 清除之前保存的任务ID（开始新任务时）
  localStorage.removeItem(TASK_STORAGE_KEY)
  clearSavedTaskState()
  
  const formData = new FormData()
  formData.append('image_file', fileToUpload)
  formData.append('fmt', form.format)
  
  try {
    logs.value.push('正在上传图片并创建任务...')
    // 如果文件是从 URL 获取的，设置 withCredentials: false 避免携带过大的 cookies 导致 431 错误
    const requestConfig = {
      headers: { 'Content-Type': 'multipart/form-data' }
    }
    if (isFileFromUrl) {
      requestConfig.withCredentials = false
    }
    const response = await api.post('/ai/vectorize/', formData, requestConfig)

    if (!response.data.success || !response.data.data.task_id) {
      throw new Error(response.data.message || '任务创建失败')
    }

    const taskId = response.data.data.task_id
    const requestedFormat = response.data.data.format || form.format
    currentTaskId.value = taskId
    
    // 保存任务ID到localStorage，用于页面刷新后恢复
    localStorage.setItem(TASK_STORAGE_KEY, JSON.stringify({
      taskId: taskId,
      timestamp: Date.now()
    }))
    
    // 立即更新积分显示（如果后端返回了remaining_score）
    if (response.data.data.remaining_score !== undefined) {
      if (userStore.user) {
        userStore.user.count = response.data.data.remaining_score
      }
    }
    emitScoreChanged({ feature: 'VECTORIZE' })
    
    updateQueueInfo(response.data.data)
    if (queueInfo.inQueue) {
      logs.value.push(`任务已加入队列，当前排队 ${queueInfo.queueLength || 1} 个任务`)
      progress.value = Math.max(progress.value, 10)
    } else {
      logs.value.push('任务已创建，AI 正在处理...')
      progress.value = 20
    }
      
      cancelPolling.value = pollTaskStatus(taskId, {
        onUpdate: (taskData) => {
          const wasQueued = queueInfo.inQueue
          updateQueueInfo(taskData)

          if (taskData.backup_path || taskData.image_path) {
            setOriginalImageFromTask(taskData)
          }

          if (queueInfo.inQueue) {
            // 排队阶段只确保至少到 10~15%，不要把已有进度往回截断
            if (progress.value < 15) {
              progress.value = 15
            }
            if (!wasQueued) {
              logs.value.push(`任务已进入排队队列，当前排队 ${queueInfo.queueLength || 1} 个任务`)
            }
            return
          }
          
          if (wasQueued && !queueInfo.inQueue) {
          logs.value.push('排队完成，AI 已开始矢量化...')
            // 不回退进度，只保证至少到 25%
            progress.value = Math.max(progress.value, 25)
          }
          
        if (taskData.status === TaskStatus.PROCESSING && progress.value < 90) {
              progress.value = Math.min(90, progress.value + 5)
        }

        if (taskData.logs && taskData.logs.length) {
          taskData.logs.forEach((logLine) => {
            if (typeof logLine === 'string' && !logs.value.includes(logLine)) {
              logs.value.push(logLine)
            }
          })
          }
        },
        onComplete: (taskData) => {
          progress.value = 100
        setOriginalImageFromTask(taskData)
        const finalPath = taskData.output_path || (taskData.output_paths && taskData.output_paths[0])
        
        // 处理 output_paths 数组
        let outputPaths = []
        if (taskData.output_paths && Array.isArray(taskData.output_paths)) {
          outputPaths = taskData.output_paths.map(normalizePath).filter(Boolean)
        }
        
        if (!finalPath && outputPaths.length === 0) {
          logs.value.push('任务完成但未返回文件，请稍后在历史记录中查看')
          ElMessage.warning('任务完成，但未返回文件，请稍后重试')
    } else {
          const mainMeta = buildVectorMeta(finalPath || outputPaths[0], {
            format: requestedFormat,
            completed_at: new Date(),
            fromHistory: false
          })
          
          // 保存完整的结果，包括 output_paths
          result.value = {
            ...mainMeta,
            output_paths: outputPaths.length > 0 ? outputPaths : (finalPath ? [normalizePath(finalPath)] : [])
          }
          
          if (outputPaths.length > 1) {
            logs.value.push(`矢量化完成，已生成 ${outputPaths.length} 个文件`)
            ElMessage.success(`矢量化完成，已生成 ${outputPaths.length} 个文件`)
          } else {
          logs.value.push('矢量化完成，文件已生成')
          ElMessage.success('矢量化完成')
          }
          }
          
          loading.value = false
        cancelPolling.value = null
          resetQueueInfo()
          fetchHistory()
          // 显式保存最终状态，避免依赖 watch 防抖在卸载前未触发
          saveTaskStateToStorage()
          
          // 任务完成后，保留localStorage中的任务ID，以便后续恢复
          // 只有在用户上传新图片或开始新任务时才清除
          // localStorage.removeItem(TASK_STORAGE_KEY) // 注释掉，保留任务状态
        },
        onError: (error) => {
          progress.value = 0
        logs.value.push(`处理失败：${error.message || '未知错误'}`)
        ElMessage.error(error.message || '处理失败，请稍后再试')
          loading.value = false
        cancelPolling.value = null
          resetQueueInfo()
          // 失败时也保存一次，方便刷新后还能看到错误日志
          saveTaskStateToStorage()
          
          // 任务失败时，也保留localStorage，以便用户查看错误信息
          // localStorage.removeItem(TASK_STORAGE_KEY) // 注释掉，保留任务状态
      }
    })
  } catch (error) {
    logs.value.push(`处理出错：${error.message || '请求异常'}`)
    ElMessage.error(error.message || '处理失败，请稍后再试')
    loading.value = false
    resetQueueInfo()
  }
}

const downloadVectorFile = (fileMeta) => {
  if (!fileMeta) {
    ElMessage.warning('未找到可下载的文件')
    return
  }
  const normalized = normalizePath(fileMeta.download_url || fileMeta.raw_path)
  const targetUrl = resolveDownloadUrl(normalized)

  if (!targetUrl) {
    ElMessage.warning('未找到可下载的文件')
    return
  }
  const fallbackOpen = () => window.open(targetUrl, '_blank', 'noopener')

  try {
    const link = document.createElement('a')
    link.href = targetUrl
    link.download =
      fileMeta.file_name ||
      `vector_${Date.now()}.${fileMeta.format || 'svg'}`
    link.rel = 'noopener'
    link.style.display = 'none'
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
  } catch (error) {
    console.error('下载触发失败，使用回退方案:', error)
    fallbackOpen()
  }
}

// 按索引下载多图结果
const downloadVectorFileByIndex = (index) => {
  if (!result.value || !result.value.output_paths) {
    ElMessage.warning('未找到可下载的文件')
    return
  }
  
  if (index < 0 || index >= result.value.output_paths.length) {
    ElMessage.warning('指定的文件不存在')
    return
  }
  
  const path = result.value.output_paths[index]
  if (!path) {
    ElMessage.warning('文件路径无效')
    return
  }
  
  const normalized = normalizePath(path)
  const targetUrl = resolveDownloadUrl(normalized)

  if (!targetUrl) {
    ElMessage.warning('未找到可下载的文件')
    return
  }
  
  try {
    const link = document.createElement('a')
    link.href = targetUrl
    link.download = `vector_${index + 1}_${Date.now()}.${result.value.format || 'svg'}`
    link.rel = 'noopener'
    link.style.display = 'none'
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
    ElMessage.success('下载已开始')
  } catch (error) {
    console.error('下载触发失败:', error)
    window.open(targetUrl, '_blank', 'noopener')
  }
}

const transformHistoryItem = (item, index) => {
  const rawPath = item.url || item.path || ''
  const normalized = normalizePath(rawPath)
  const originalFileName = extractFileName(rawPath) || `vector_${index}`
  const fileName = decodeFileName(originalFileName)
  const format = extractExtension(originalFileName || fileName) || 'eps'
  const previewableExt = ['svg', 'png', 'jpg', 'jpeg', 'webp']
  const originalPath = item.image_path || item.original_image_path || ''
  const normalizedOriginal = originalPath ? normalizePath(originalPath) : ''

  return {
    id: `${item.task_id || item.id || index}_${fileName}`,
    task_id: item.task_id || item.id || index,
    url: previewableExt.includes(format) ? normalized : '',
    download_url: resolveDownloadUrl(normalized),
    raw_path: normalized || rawPath,
    file_name: fileName,
    original_file_name: originalFileName,
    format,
    status: item.status || 'completed',
    status_display: item.status_display || '已完成',
    date: item.timestamp || item.created_at ? new Date(item.timestamp || item.created_at) : null,
    completed_at: item.timestamp || item.created_at ? new Date(item.timestamp || item.created_at) : null,
    fromHistory: true,
    image_path: normalizedOriginal || originalPath,
    original_image_path: normalizedOriginal || originalPath
  }
}

const fetchHistory = async () => {
  historyLoading.value = true
  try {
    const response = await api.get('/ai/vectorize/history/')
    if (!response.data.success) {
      throw new Error(response.data.message || '获取历史记录失败')
    }

    historyItems.value = response.data.data.map((item, index) =>
      transformHistoryItem(item, index)
    )
  } catch (error) {
    console.error('获取历史记录失败:', error)
    ElMessage.error(error.message || '获取历史记录失败')
  } finally {
    historyLoading.value = false
  }
}

const viewHistoryItem = (item) => {
  // 关闭抽屉
  showHistoryDrawer.value = false
  if (!item || [TaskStatus.PENDING, TaskStatus.PROCESSING, TaskStatus.QUEUED].includes(item.status)) {
    return
  }
  result.value = null
  selectedHistoryItem.value = { ...item }
}

// 关闭预览图（从历史记录查看的）
const closePreview = () => {
  selectedHistoryItem.value = null
  if (result.value?.fromHistory) {
    result.value = null
  }
}

// 发布到作品广场相关
const showPublishDialog = ref(false)
const publishing = ref(false)
const publishFormRef = ref(null)
const publishImageUrl = ref('')
const publishForm = reactive({
  title: '',
  description: '',
  category: '',
  tagsInput: '',
  tags: [],
  price: 0
})

const publishRules = {
  title: [
    { required: true, message: '请输入作品标题', trigger: 'blur' },
    { min: 1, max: 120, message: '标题长度在 1 到 120 个字符', trigger: 'blur' }
  ]
}

// 处理发布到作品广场
const handlePublishToWorks = () => {
  // 检查用户是否已登录
  if (!userStore.isAuthenticated) {
    ElMessage({
      message: '请先登录再发布作品',
      type: 'warning',
      duration: 2000
    })
    router.push('/login?redirect=' + encodeURIComponent(router.currentRoute.value.fullPath))
    return
  }

  // 获取当前显示的图片URL
  let imageUrl = ''
  
  // 从历史记录项中获取
  if (selectedHistoryItem.value) {
    const rawUrl = selectedHistoryItem.value.url || selectedHistoryItem.value.path || ''
    if (rawUrl) {
      imageUrl = getOriginalImageUrl(rawUrl)
    }
  }
  // 如果结果中有
  else if (result.value) {
    if (result.value.output_paths && result.value.output_paths.length > 0) {
      imageUrl = getOriginalImageUrl(result.value.output_paths[0])
    } else if (result.value.output_path) {
      imageUrl = getOriginalImageUrl(result.value.output_path)
    }
  }
  
  if (!imageUrl) {
    ElMessage.warning('未找到可发布的图片')
    return
  }
  
  // 设置预览图片URL（确保是完整URL）
  if (imageUrl.startsWith('/')) {
    const baseUrl = window.location.origin
    publishImageUrl.value = `${baseUrl}${imageUrl}`
  } else if (imageUrl.startsWith('http://') || imageUrl.startsWith('https://')) {
    publishImageUrl.value = imageUrl
  } else {
    const baseUrl = window.location.origin
    publishImageUrl.value = `${baseUrl}/${imageUrl}`
  }
  
  // 重置表单
  publishForm.title = ''
  publishForm.description = ''
  publishForm.category = ''
  publishForm.tagsInput = ''
  publishForm.tags = []
  publishForm.price = 0
  
  // 打开对话框
  showPublishDialog.value = true
}

// 处理发布标签输入
const handlePublishTagsBlur = () => {
  if (publishForm.tagsInput) {
    publishForm.tags = publishForm.tagsInput
      .split(',')
      .map(tag => tag.trim())
      .filter(tag => tag.length > 0)
  } else {
    publishForm.tags = []
  }
}

// 提交发布
const handlePublishSubmit = async () => {
  if (!publishFormRef.value) return
  
  try {
    await publishFormRef.value.validate()
    
    if (!publishImageUrl.value) {
      ElMessage.error('未找到可发布的图片')
      return
    }
    
    publishing.value = true
    
    // 处理图片URL - 后端需要完整URL
    let imageUrl = publishImageUrl.value
    
    // 如果是相对路径，转换为完整URL
    if (imageUrl.startsWith('/')) {
      imageUrl = `${window.location.origin}${imageUrl}`
    } else if (!imageUrl.startsWith('http://') && !imageUrl.startsWith('https://')) {
      imageUrl = `${window.location.origin}/${imageUrl.replace(/^\/+/, '')}`
    }
    
    // 创建作品
    const workData = {
      title: publishForm.title,
      description: publishForm.description || '',
      cover_url: imageUrl,
      file_url: imageUrl,
      category: publishForm.category || '',
      tags: publishForm.tags,
      price: publishForm.price || 0,
      visibility: 'public'
    }
    
    try {
      const createRes = await api.post('/works/', workData)
      
      // 检查响应状态
      if (createRes.status === 201 || createRes.status === 200) {
        if (createRes.data && (createRes.data.success === false)) {
          const errorMsg = createRes.data.message || createRes.data.error || createRes.data.detail || '发布失败'
          console.error('[发布作品] 创建失败:', createRes.data)
          ElMessage.error(errorMsg)
        } else {
          ElMessage.success('作品发布成功，等待审核')
          
          // 重置表单
          publishForm.title = ''
          publishForm.description = ''
          publishForm.category = ''
          publishForm.tagsInput = ''
          publishForm.tags = []
          publishForm.price = 0
          publishImageUrl.value = ''
          showPublishDialog.value = false
        }
      } else {
        const errorMsg = createRes.data?.message || createRes.data?.error || createRes.data?.detail || '发布失败'
        console.error('[发布作品] 创建失败，状态码:', createRes.status, '数据:', createRes.data)
        ElMessage.error(errorMsg)
      }
    } catch (apiError) {
      console.error('[发布作品] API调用异常:', apiError)
      throw apiError
    }
  } catch (error) {
    console.error('[发布作品] 异常:', error)
    console.error('[发布作品] 错误详情:', {
      message: error.message,
      response: error.response?.data,
      status: error.response?.status,
      statusText: error.response?.statusText
    })
    
    if (error.response?.data) {
      console.error('[发布作品] 响应数据:', JSON.stringify(error.response.data, null, 2))
    }
    
    let errorMsg = '发布失败'
    
    if (error.response?.data) {
      const data = error.response.data
      
      if (typeof data === 'object') {
        errorMsg = data.message || 
                   data.error || 
                   data.detail || 
                   data.non_field_errors?.[0] ||
                   (Array.isArray(data) ? data.join(', ') : null) ||
                   JSON.stringify(data)
      } else if (typeof data === 'string') {
        errorMsg = data
      }
      
      if (data && typeof data === 'object' && !data.message && !data.error && !data.detail) {
        const fieldErrors = Object.entries(data)
          .map(([field, errors]) => {
            const errorText = Array.isArray(errors) ? errors.join(', ') : String(errors)
            return `${field}: ${errorText}`
          })
          .join('; ')
        
        if (fieldErrors) {
          errorMsg = `验证失败: ${fieldErrors}`
        }
      }
    } else if (error.message && error.message !== 'validation failed') {
      errorMsg = error.message
    }
    
    ElMessage.error(errorMsg)
  } finally {
    publishing.value = false
  }
}

const handleDeleteHistory = async (item) => {
  if (!item?.task_id) {
    ElMessage.warning('缺少任务ID，无法删除')
    return
  }
  try {
    const response = await api.delete(`/ai/tasks/${item.task_id}/delete/`)
    if (!response.data.success) {
      throw new Error(response.data.message || '删除失败')
    }
      ElMessage.success('删除成功')
    if (selectedHistoryItem.value?.id === item.id) {
        selectedHistoryItem.value = null
      }
      fetchHistory()
  } catch (error) {
    ElMessage.error(error.message || '删除失败')
  }
}

const formatDisplayDate = (date) => {
  if (!date) return '---'
  const displayDate = date instanceof Date ? date : new Date(date)
  if (Number.isNaN(displayDate.getTime())) return '---'
  return displayDate.toLocaleString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit'
  })
}

// 恢复任务状态和原图
const restoreTaskState = async () => {
  const storageKey = TASK_STORAGE_KEY
  const savedTask = localStorage.getItem(storageKey)
  const savedViewStateRaw = localStorage.getItem(VIEW_STATE_STORAGE_KEY)
  
  if (savedViewStateRaw) {
    try {
      const viewState = JSON.parse(savedViewStateRaw)
      if (viewState.originalImagePath) {
        originalImagePath.value = viewState.originalImagePath
        file.value = viewState.originalImagePath
        setFilePreviewUrl(getDisplayUrl(viewState.originalImagePath))
      } else if (viewState.fileUrl && !viewState.fileUrl.startsWith('blob:')) {
        setFilePreviewUrl(viewState.fileUrl)
      }
      if (viewState.result && !result.value) {
        result.value = viewState.result
      }
      if (Array.isArray(viewState.logs) && viewState.logs.length) {
        logs.value = viewState.logs
      }
      if (typeof viewState.progress === 'number') {
        progress.value = viewState.progress
      }
      if (typeof viewState.loading === 'boolean') {
        loading.value = viewState.loading
      }
      if (viewState.taskId) {
        currentTaskId.value = viewState.taskId
      }
    } catch (error) {
      console.error('恢复矢量化缓存状态失败:', error)
    }
  }
  
  if (savedTask) {
    try {
      const taskInfo = JSON.parse(savedTask)
      const taskId = taskInfo.taskId
      
      // 检查任务是否还在处理中
      const taskResponse = await api.get(`/ai/tasks/${taskId}/`)
      if (taskResponse.data.success && taskResponse.data.data) {
        const taskData = taskResponse.data.data
        
        // 路径转换函数
        const normalizePath = (path) => {
          if (!path) return null
          if (path.startsWith('http://') || path.startsWith('https://')) {
            return path
          }
          if (path.startsWith('/')) {
            return path
          }
          return `/${path}`
        }
        
        // 恢复原图（如果有）
        if (!file.value) {
          if (taskData.backup_path) {
            file.value = normalizePath(taskData.backup_path)
          } else if (taskData.image_path) {
            file.value = normalizePath(taskData.image_path)
          }
        }
        if (taskData.backup_path || taskData.image_path) {
          setOriginalImageFromTask(taskData)
        }
        
        // 如果任务还在处理中，恢复状态
        if ([TaskStatus.QUEUED, TaskStatus.PENDING, TaskStatus.PROCESSING].includes(taskData.status)) {
          currentTaskId.value = taskId
          loading.value = true
          // 不把已有进度往回拉，只保证一个最低值
          const baseProgress = taskData.status === TaskStatus.PROCESSING ? 50 : 20
          if (progress.value < baseProgress) {
            progress.value = baseProgress
          }
          if (!logs.value.length) {
          logs.value = ['正在恢复任务状态...', `任务ID: ${taskId}`, `状态: ${taskData.status_display || taskData.status}`]
          }
          
          // 恢复队列信息
          if (taskData.queue_info) {
            Object.assign(queueInfo, taskData.queue_info)
          }
          
          // 重新开始轮询
          cancelPolling.value = pollTaskStatus(taskId, {
            onUpdate: (updatedTaskData) => {
              const wasQueued = queueInfo.inQueue
              if (updatedTaskData.queue_info) {
                Object.assign(queueInfo, updatedTaskData.queue_info)
              }
              if (updatedTaskData.backup_path || updatedTaskData.image_path) {
                setOriginalImageFromTask(updatedTaskData)
              }
              if (queueInfo.inQueue) {
                // 排队阶段保持或提升进度，不回退
                if (progress.value < 15) {
                  progress.value = 15
                }
                if (!wasQueued) {
                  logs.value.push(`任务已进入排队队列，当前排队 ${queueInfo.queueLength || 1} 个任务`)
                }
                return
              }
              if (wasQueued && !queueInfo.inQueue) {
                logs.value.push('排队结束，AI 已开始处理任务...')
                progress.value = Math.max(progress.value, 25)
              }
              
              if (updatedTaskData.status === TaskStatus.PROCESSING) {
                if (progress.value < 90) {
                  progress.value = Math.min(90, progress.value + 5)
                }
              }
            },
            onComplete: (completedTaskData) => {
              progress.value = 100
              // 处理结果恢复逻辑
              const normalizePath = (path) => {
                if (!path) return null
                if (path.startsWith('http://') || path.startsWith('https://')) {
                  return path
                }
                if (path.startsWith('/')) {
                  return path
                }
                return `/${path}`
              }
              
              const outputPath = normalizePath(completedTaskData.output_path)
              if (outputPath) {
                result.value = buildVectorMeta(outputPath, {
                  format: completedTaskData.format || form.format,
                  completed_at: new Date(),
                  fromHistory: false
                })
                logs.value.push('任务完成！')
                ElMessage.success('处理完成')
              }
              if (completedTaskData.backup_path || completedTaskData.image_path) {
                setOriginalImageFromTask(completedTaskData)
              }
              
              // 恢复原图（如果有）
              if (!file.value) {
                if (completedTaskData.backup_path) {
                  file.value = normalizePath(completedTaskData.backup_path)
                } else if (completedTaskData.image_path) {
                  file.value = normalizePath(completedTaskData.image_path)
                }
              }
              
              loading.value = false
              resetQueueInfo()
              fetchHistory()
              localStorage.removeItem(storageKey)
              // 恢复完成时也把最终状态写入本地缓存
              saveTaskStateToStorage()
            },
            onError: (error) => {
              progress.value = 0
              logs.value.push(`处理失败: ${error.message || '未知错误'}`)
              ElMessage.error(error.message || '处理失败')
              loading.value = false
              resetQueueInfo()
              // 不再清除 TASK_STORAGE_KEY，避免因为暂时的网络错误把任务ID丢失
              saveTaskStateToStorage()
            }
          })
          
          ElMessage.info('已恢复正在处理的任务')
        } else if (taskData.status === TaskStatus.COMPLETED) {
          // 任务已完成，恢复结果
          const normalizePath = (path) => {
            if (!path) return null
            if (path.startsWith('http://') || path.startsWith('https://')) {
              return path
            }
            if (path.startsWith('/')) {
              return path
            }
            return `/${path}`
          }
          
          const outputPath = normalizePath(taskData.output_path)
          if (outputPath) {
            result.value = buildVectorMeta(outputPath, {
              format: taskData.format || form.format,
              completed_at: new Date(),
              fromHistory: false
            })
            progress.value = 100
            loading.value = false
            currentTaskId.value = taskId
            logs.value = ['任务已完成']
          }
          
          // 恢复原图（如果有）
          if (!file.value) {
            if (taskData.backup_path) {
              file.value = normalizePath(taskData.backup_path)
            } else if (taskData.image_path) {
              file.value = normalizePath(taskData.image_path)
            }
          }
          
          localStorage.removeItem(storageKey)
        } else {
          localStorage.removeItem(storageKey)
        }
      }
    } catch (error) {
      console.error('恢复任务状态失败:', error)
      // 出错时不移除 TASK_STORAGE_KEY，下次进入页面时仍可继续尝试恢复
      saveTaskStateToStorage()
    }
  }
}

onMounted(() => {
  // 判断是否为本浏览器会话首次打开矢量化页面
  const isFirstVisitThisSession = !sessionStorage.getItem(PAGE_LOADED_KEY)
  if (isFirstVisitThisSession) {
    // 标记本会话已访问过矢量化页面
    sessionStorage.setItem(PAGE_LOADED_KEY, 'true')
    // 浏览器重启 / 首次打开时，清空持久化缓存（任务ID + 视图状态）
    localStorage.removeItem(TASK_STORAGE_KEY)
    clearSavedTaskState()
  }

  // 恢复配置和历史记录
  restoreConfig()
  fetchHistory()
  // 同一浏览器会话内，允许在功能间切换时恢复任务状态
  restoreTaskState()
})

// 组件激活时恢复任务状态
onActivated(() => {
  restoreTaskState()
})

onBeforeUnmount(() => {
  if (cancelPolling.value) {
    cancelPolling.value()
    cancelPolling.value = null
  }
  // 卸载前保证当前最新状态落盘一次
  try {
    saveTaskStateToStorage()
  } catch (e) {
    console.error('卸载前保存矢量化状态失败:', e)
  }
  if (saveStateTimeout) {
    clearTimeout(saveStateTimeout)
  }
  cleanupObjectUrl()
})
</script>

<style scoped>
.ai-feature {
  width: 100%;
  display: flex;
  flex-direction: column;
}

/* 紧凑标题样式 */
.compact-header :deep(.feature-header) {
  padding: 12px 16px;
  margin-bottom: 0 !important;
}

.compact-header {
  margin-bottom: 0 !important;
}

.compact-header :deep(.header-content) {
  gap: 8px;
}

.compact-header :deep(.icon-wrapper) {
  width: 36px;
  height: 36px;
}

.compact-header :deep(.feature-icon) {
  font-size: 18px;
}

.compact-header :deep(.header-text h1) {
  font-size: 16px;
  line-height: 1.2;
}

.compact-header :deep(.header-text p) {
  font-size: 11px;
  line-height: 1.3;
  margin-top: 2px;
}

.compact-header :deep(.header-actions .el-tag) {
  font-size: 11px;
  padding: 4px 8px;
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

.glass-card:hover {
  transform: translateY(-2px);
  box-shadow: 
    0 12px 40px rgba(0, 0, 0, 0.15),
    0 4px 12px rgba(0, 0, 0, 0.1),
    inset 0 1px 0 rgba(255, 255, 255, 0.4);
  border-color: rgba(255, 255, 255, 0.35);
}

.format-group :deep(.el-radio-button__inner) {
  width: 100px;
  text-align: center;
}

.vector-result-card {
  border: 1px solid var(--border-color);
  border-radius: 16px;
  padding: 20px;
  background: rgba(255, 255, 255, 0.9);
  transition: all 0.3s ease;
}

.vector-preview {
  border: 1px dashed var(--border-color);
  border-radius: 12px;
  background: rgba(255, 255, 255, 0.8);
  padding: 12px;
  margin-bottom: 16px;
}

.vector-preview-image {
  width: 100%;
  max-height: min(70vh, 720px);
  border-radius: 8px;
  border: 1px solid var(--border-color);
}

.vector-preview-fallback {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  width: 100%;
  height: 200px;
  color: #6b7280;
  gap: 8px;
}

.hover-lift {
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
}

.hover-lift:hover {
  transform: translateY(-4px);
  box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.1), 0 10px 10px -5px rgba(0, 0, 0, 0.04);
}

.tips-card {
  font-size: 13px;
}

.modern-submit-btn {
  background: #4876ff;
  border: none;
  border-radius: 9999px !important;
  box-shadow: 
    0 8px 24px rgba(72, 118, 255, 0.4),
    0 4px 12px rgba(72, 118, 255, 0.3),
    inset 0 1px 0 rgba(255, 255, 255, 0.2);
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  font-weight: 600;
  letter-spacing: 0.5px;
  position: relative;
  overflow: hidden;
}

.modern-submit-btn :deep(*) {
  border-radius: 9999px !important;
}

.modern-submit-btn::before {
  content: '';
  position: absolute;
  top: 0;
  left: -100%;
  width: 100%;
  height: 100%;
  background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.3), transparent);
  transition: left 0.5s ease;
}

.modern-submit-btn:hover:not(:disabled) {
  transform: translateY(-3px);
  background: #3a62e0;
  box-shadow: 
    0 12px 32px rgba(72, 118, 255, 0.5),
    0 6px 16px rgba(72, 118, 255, 0.4),
    inset 0 1px 0 rgba(255, 255, 255, 0.3);
}

.modern-submit-btn:hover:not(:disabled)::before {
  left: 100%;
}

.modern-submit-btn:active:not(:disabled) {
  transform: translateY(-1px);
}

/* 历史记录触发按钮样式 */
.history-trigger-btn {
  color: #ffffff;
  font-weight: 500;
  transition: all 0.3s ease;
  position: relative;
  z-index: 20;
  border-radius: 9999px !important;
  background: #4876ff !important;
  padding: 6px 14px !important;
  box-shadow: 0 2px 8px rgba(72, 118, 255, 0.3);
}

.history-trigger-btn :deep(*) {
  border-radius: 9999px !important;
}

.history-trigger-btn:hover {
  color: #ffffff;
  background: #3a62e0 !important;
  border-radius: 9999px !important;
  box-shadow: 0 4px 12px rgba(72, 118, 255, 0.4);
}

/* 历史记录抽屉样式 - 在处理结果容器内 */
.history-drawer-inner {
  background: transparent !important;
  background-color: transparent !important;
  --el-drawer-bg-color: transparent !important;
}

.history-drawer-inner :deep(.el-drawer),
.history-drawer-inner.el-drawer {
  position: absolute !important;
  top: 0 !important;
  right: 0 !important;
  bottom: 0 !important;
  height: 100% !important;
  background: transparent !important;
  background-color: transparent !important;
  --el-drawer-bg-color: transparent !important;
  box-shadow: -4px 0 16px rgba(0, 0, 0, 0.15);
  z-index: 5;
}

.history-drawer-inner :deep(.el-drawer *) {
  --el-drawer-bg-color: transparent !important;
}

.history-drawer-inner :deep(.el-overlay) {
  position: absolute !important;
  top: 0 !important;
  left: 0 !important;
  right: 0 !important;
  bottom: 0 !important;
  z-index: 4;
  background: transparent !important;
  background-color: transparent !important;
  pointer-events: none !important;
}

.history-drawer-inner :deep(.el-drawer__body) {
  padding: 0 !important;
  height: 100% !important;
  overflow: hidden;
  display: flex;
  flex-direction: column;
  background: transparent !important;
  background-color: transparent !important;
}

.history-drawer-content {
  height: 100%;
  display: flex;
  flex-direction: column;
  overflow: hidden;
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

.preview-panel {
  border: 1px solid var(--border-color);
  border-radius: 16px;
  background: rgba(255, 255, 255, 0.9);
  display: flex;
  flex-direction: column;
}

.preview-panel__header {
  padding: 12px 16px;
  border-bottom: 1px solid var(--border-color);
  font-size: 14px;
  font-weight: 600;
  color: #4b5563;
  background: rgba(249, 250, 251, 0.85);
  border-top-left-radius: 16px;
  border-top-right-radius: 16px;
}

.preview-panel__body {
  flex: 1;
  padding: 16px;
  display: flex;
  justify-content: center;
  align-items: center;
}

.preview-image {
  width: 100%;
  max-height: 100%;
  border-radius: 12px;
  border: 1px solid var(--border-color);
}

.image-preview-placeholder {
  width: 100%;
  height: 100%;
  min-height: 220px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  color: #9ca3af;
  gap: 8px;
}

.preview-placeholder {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 8px;
  color: #9ca3af;
}

.intro-panel {
  background: linear-gradient(135deg, rgba(72, 118, 255, 0.9), rgba(99, 102, 241, 0.9));
  color: #fff;
}

/* 上传文件区域自定义滚动条 - 细且美观，不破坏布局 */
.upload-scroll-area {
  scrollbar-width: thin;
  scrollbar-color: rgba(255, 255, 255, 0.3) transparent;
}

.upload-scroll-area::-webkit-scrollbar {
  width: 6px;
}

.upload-scroll-area::-webkit-scrollbar-track {
  background: transparent;
  border-radius: 3px;
}

.upload-scroll-area::-webkit-scrollbar-thumb {
  background: rgba(255, 255, 255, 0.3);
  border-radius: 3px;
  transition: background 0.2s ease;
}

.upload-scroll-area::-webkit-scrollbar-thumb:hover {
  background: rgba(255, 255, 255, 0.5);
}
</style>
