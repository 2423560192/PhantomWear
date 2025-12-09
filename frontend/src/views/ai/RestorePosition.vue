<!--
  AI接回位功能页面
  作用：使用RunningHub工作流进行增强图像提取，适合复杂图案处理
  功能：
  - 图片上传
  - 提示词设置
  - AI图像提取处理
  - 结果展示和下载
  - 历史记录查看
-->
<template>
  <div class="ai-feature">
    <!-- 主要内容区域 -->
    <div class="grid grid-cols-1 lg:grid-cols-12 gap-2">
      <!-- 左侧上传和表单区域 -->
      <div class="lg:col-span-3 flex flex-col gap-2 h-[calc(100vh-152px)]">
        <!-- 功能标题 - 放在左侧区域上方 -->
    <AIFeatureHeader
      :title="'AI接回位'"
      :description="'使用RunningHub工作流进行图像接回位处理，适合复杂图案的修复与回位'"
      :icon="Picture"
      :cost-tag="''"
      :tooltip="'AI接回位使用RunningHub工作流，可实现复杂纹理的修复和回位处理'"
      variant="default"
      class="compact-header flex-shrink-0"
    />
        
        <div class="glass-card p-3 rounded-xl flex-1 flex flex-col min-h-0 overflow-hidden">
          <div class="flex-1 overflow-y-auto upload-scroll-area space-y-3">
            <!-- 上传框组件 -->
            <ImageUploadBox 
              v-model="file"
              @change="handleFileChange"
            />
            
            <div class="mt-3">
              <h3 class="text-sm font-medium mb-2">生成设置</h3>
              
              <div class="prompt-settings-wrapper">
                <div class="flex items-center justify-between mb-2">
                  <h3 class="text-sm font-medium text-black">提示词设置</h3>
                  <el-tag 
                    size="small" 
                    effect="plain"
                    class="cost-tag-inline text-xs py-0.5 px-2 bg-gray-100 dark:bg-gray-800 text-black border-gray-300 dark:border-gray-600 rounded-full"
                  >
                    消耗: 10积分
                  </el-tag>
                </div>
              <PromptSettings
                :prompt="promptInput"
                :selected-style="selectedStyle"
                :selected-ratio="selectedRatio"
                :styles="BUILTIN_PROMPTS_SEAMLESS"
                :ratios="OUTPUT_RATIO_OPTIONS"
                :prompt-placeholder="'请输入提示词（可选，留空使用默认）'"
                  :show-title="false"
                @update:prompt="handlePromptInputChange"
                @update:selectedStyle="handleSelectedStyleUpdate"
                @update:selectedRatio="handleSelectedRatioUpdate"
                @style-change="handleStyleChange"
                @ratio-change="handleRatioChange"
              />
              </div>
              
              <el-alert
                v-if="showQueueAlert"
                type="warning"
                :closable="false"
                show-icon
                class="queue-alert mt-4"
              >
                <template #default>
                  <p v-for="line in queueAlertLines" :key="line">{{ line }}</p>
                </template>
              </el-alert>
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
                开始接回位
              </span>
            </el-button>
          </div>
        </div>
      </div>
      
      <!-- 中间结果展示区域 -->
      <div class="lg:col-span-9 h-[calc(100vh-152px)]">
        <div class="glass-card p-3 rounded-xl h-full flex flex-col relative">
          <div class="flex items-center justify-between mb-3 flex-shrink-0 relative z-30">
            <h3 class="text-lg font-medium">处理结果</h3>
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
          
          <div class="flex-1 overflow-y-auto min-h-0">
            <!-- 显示历史记录图片 -->
            <div v-if="selectedHistoryItem && !loading && !result" class="h-full flex flex-col">
              <div class="flex justify-end mb-2 flex-shrink-0 gap-2">
                <el-button
                  type="primary"
                  size="large"
                  @click="handlePublishToWorks"
                >
                  <span class="flex items-center gap-2">
                    <el-icon><Promotion /></el-icon>
                    发布到作品广场
                  </span>
                </el-button>
                <el-button
                  type="primary"
                  size="large"
                  @click="closePreview"
                >
                  <span class="flex items-center gap-2">
                    <el-icon><Close /></el-icon>
                    关闭预览
                  </span>
                </el-button>
              </div>
              <div class="flex-1 min-h-0">
                <HistoryImageViewer :item="selectedHistoryItem" />
              </div>
            </div>
            
            <!-- 空状态提示 - 左右分屏布局 -->
            <div v-if="!result && !loading && !selectedHistoryItem" class="h-full grid grid-cols-2 gap-4">
              <!-- 左边：原图区域 -->
              <div class="flex flex-col h-full border border-dashed border-gray-300 rounded-lg">
                <div class="text-center py-2 border-b border-gray-200 bg-gray-50/50 rounded-t-lg">
                  <span class="text-sm font-medium text-gray-600">上传的预览图</span>
                </div>
                <div class="flex-1 flex items-center justify-center p-4">
                  <div v-if="fileUrl" class="w-full h-full flex items-center justify-center">
                    <el-image :src="fileUrl" fit="contain" class="max-h-full max-w-full rounded" />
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
                  <p class="text-white font-medium">上传图片并点击"开始接回位"按钮开始处理</p>
                  <p class="text-sm text-white/80 mt-2">或从右侧历史记录中选择图片查看</p>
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
                  <div v-if="fileUrl" class="w-full h-full flex items-center justify-center">
                    <el-image :src="fileUrl" fit="contain" class="max-h-full max-w-full rounded" />
                  </div>
                </div>
              </div>
              <!-- 右边：处理中 -->
              <div class="flex flex-col h-full border border-dashed border-gray-300 rounded-lg">
                <div class="text-center py-2 border-b border-gray-200 bg-gray-50/50 rounded-t-lg">
                  <span class="text-sm font-medium text-gray-600">处理的结果图</span>
                </div>
                <div class="flex-1 flex items-center justify-center p-4">
                  <ProcessingDisplay
                    :message="processingMessage"
                    :sub-message="processingSubMessage"
                    :progress="progress"
                    :show-progress="true"
                  />
                </div>
              </div>
            </div>
            
            <!-- 有结果状态 - 左右分屏布局 -->
            <div v-if="result && !loading" class="h-full flex flex-col">
              <div class="flex-1 grid grid-cols-2 gap-4 min-h-0">
                <!-- 左边：原图区域 -->
                <div class="flex flex-col h-full border border-gray-200 rounded-lg overflow-hidden">
                  <div class="text-center py-2 border-b border-gray-200 bg-gray-50/50">
                    <span class="text-sm font-medium text-gray-600">上传的预览图</span>
                  </div>
                  <div class="flex-1 flex items-center justify-center p-4 overflow-hidden">
                    <el-image 
                      v-if="fileUrl" 
                      :src="fileUrl" 
                      fit="contain" 
                      class="max-h-full max-w-full rounded"
                      :preview-src-list="[fileUrl]"
                    />
                  </div>
                </div>
                <!-- 右边：结果区域 -->
                <div class="flex flex-col h-full border border-gray-200 rounded-lg overflow-hidden">
                  <div class="text-center py-2 border-b border-gray-200 bg-gray-50/50">
                    <span class="text-sm font-medium text-gray-600">处理的结果图</span>
                  </div>
                  <div class="flex-1 flex items-center justify-center p-4 overflow-hidden">
                    <!-- 多图结果 -->
                    <div v-if="result.output_paths && result.output_paths.length > 1" class="w-full h-full overflow-y-auto">
                      <div class="grid grid-cols-2 gap-2">
                        <div v-for="(path, index) in result.output_paths" :key="index" class="aspect-square">
                          <el-image 
                            :src="path" 
                            fit="contain" 
                            class="w-full h-full rounded cursor-pointer"
                            :preview-src-list="result.output_paths"
                            :initial-index="index"
                          />
                        </div>
                      </div>
                    </div>
                    <!-- 单图结果 -->
                    <el-image 
                      v-else-if="result.output_path || (result.output_paths && result.output_paths.length === 1)"
                      :src="result.output_path || result.output_paths[0]" 
                      fit="contain" 
                      class="max-h-full max-w-full rounded cursor-pointer"
                      :preview-src-list="[result.output_path || result.output_paths[0]]"
                    />
                  </div>
                </div>
              </div>
              <!-- 操作按钮 -->
              <div class="flex justify-center items-center mt-4 gap-2 flex-nowrap overflow-x-auto result-actions flex-shrink-0">
                <el-button type="primary" @click="handlePublishToWorks" class="flex-shrink-0">
                  <span class="flex items-center gap-2">
                    <el-icon><Promotion /></el-icon>
                    发布到作品广场
                  </span>
                </el-button>
                <!-- 单图结果：显示单个下载按钮 -->
                <el-button 
                  v-if="!result.output_paths || result.output_paths.length <= 1"
                  type="primary" 
                  @click="handleDownloadResult()"
                  class="flex-shrink-0"
                >
                  <span class="flex items-center gap-2">
                    <el-icon><Download /></el-icon>
                    下载结果
                  </span>
                </el-button>
                <!-- 多图结果：显示多个下载按钮 -->
                <el-button 
                  v-for="(path, index) in (result.output_paths && result.output_paths.length > 1 ? result.output_paths : [])" 
                  :key="index"
                  type="primary" 
                  size="default"
                  @click="handleDownloadResult(index)"
                  class="flex-shrink-0"
                >
                  <span class="flex items-center gap-2">
                    <el-icon><Download /></el-icon>
                    下载结果{{ index + 1 }}
                  </span>
                </el-button>
                <el-button @click="resetForm" class="flex-shrink-0">
                  <span class="flex items-center gap-2">
                    <el-icon><RefreshRight /></el-icon>
                    重新接回位
                  </span>
                </el-button>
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
import { ref, reactive, computed, onMounted, onActivated, watch } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { 
  Picture, 
  MagicStick,
  Document,
  Close,
  Download,
  RefreshRight,
  Promotion
} from '@element-plus/icons-vue'
import api from '../../api'
import { useUserStore } from '../../stores/user'
import AIHistoryPanel from '../../components/ai/AIHistoryPanel.vue'
import HistoryImageViewer from '../../components/ai/HistoryImageViewer.vue'
import ImageUploadBox from '../../components/ai/ImageUploadBox.vue'
import AIFeatureHeader from '../../components/ai/AIFeatureHeader.vue'
import PromptSettings from '../../components/ai/PromptSettings.vue'
import ProcessingLogs from '../../components/ai/ProcessingLogs.vue'
import ProcessingDisplay from '../../components/ai/ProcessingDisplay.vue'
import { emitScoreChanged } from '../../utils/scoreSync'
import {
  BUILTIN_PROMPTS_SEAMLESS,
  OUTPUT_RATIO_OPTIONS
} from '../../config/ai'
import { pollTaskStatus, TaskStatus } from '../../utils/taskPolling'
import { getOriginalImageUrl } from '../../utils/imageUrl'

// 文件相关变量
const file = ref(null)
const fileUrl = ref('')
const imageWidth = ref(0)
const imageHeight = ref(0)

// 监听文件变化获取图片尺寸
watch(file, (newFile) => {
  if (newFile) {
    const img = new Image()
    img.src = URL.createObjectURL(newFile)
    img.onload = () => {
      imageWidth.value = img.width
      imageHeight.value = img.height
      URL.revokeObjectURL(img.src)
    }
  }
})
const loading = ref(false)
const result = ref(null)
const logs = ref([])
const historyLoading = ref(false)
const historyItems = ref([])
const showHistoryDrawer = ref(false)
const progress = ref(0)
const currentTaskId = ref(null)
const cancelPolling = ref(null)
const queueInfo = reactive({
  inQueue: false,
  position: 0,
  queueLength: 0,
  activeSlots: 0,
  maxSlots: 2
})
const ACTIVE_STATUSES = [TaskStatus.PENDING, TaskStatus.PROCESSING, TaskStatus.QUEUED]

// 历史记录图片查看相关
const selectedHistoryItem = ref(null)
const selectedStyle = ref('默认描述词（接回位）')
const selectedRatio = ref('自动比例')

// 模板选择状态
const isTemplateSelected = ref(false)

const promptInput = ref('')

// 保存配置到sessionStorage（切换功能时保持，刷新后清除）
const saveConfig = () => {
  const config = {
    selectedStyle: selectedStyle.value,
    selectedRatio: selectedRatio.value,
    promptInput: promptInput.value,
    isTemplateSelected: isTemplateSelected.value
  }
  sessionStorage.setItem('ai_seamless_config', JSON.stringify(config))
}

// 恢复配置从sessionStorage
const restoreConfig = () => {
  const savedConfig = sessionStorage.getItem('ai_seamless_config')
  if (savedConfig) {
    try {
      const config = JSON.parse(savedConfig)
      if (config.selectedStyle) selectedStyle.value = config.selectedStyle
      if (config.selectedRatio) selectedRatio.value = config.selectedRatio
      if (config.promptInput !== undefined) promptInput.value = config.promptInput
      if (config.isTemplateSelected !== undefined) isTemplateSelected.value = config.isTemplateSelected
    } catch (error) {
      console.error('恢复配置失败:', error)
    }
  }
}

// 监听参数变化，自动保存
watch(selectedStyle, () => saveConfig())
watch(selectedRatio, () => saveConfig())
watch(promptInput, () => saveConfig())
watch(isTemplateSelected, () => saveConfig())
// 注意：fileUrl 不监听，因为原图不应该保存到配置中

const handlePromptInputChange = (value) => {
  promptInput.value = value || ''
  if (promptInput.value.trim()) {
    isTemplateSelected.value = false
  }
}

const resetQueueInfo = () => {
  queueInfo.inQueue = false
  queueInfo.position = 0
  queueInfo.queueLength = 0
  queueInfo.activeSlots = 0
}

const updateQueueInfo = (meta = {}) => {
  if (!meta) return
  const prevQueued = queueInfo.inQueue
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
  } else {
    queueInfo.inQueue = queueInfo.queueLength > 0 && queueInfo.position > 0
  }

  if (!queueInfo.inQueue && queueInfo.queueLength === 0) {
    queueInfo.position = 0
  }

  if (prevQueued && !queueInfo.inQueue) {
    logs.value.push('排队完成，任务正在开始处理...')
  }
}

const processingMessage = computed(() => (queueInfo.inQueue ? '排队中，请稍候...' : '正在处理中...'))

const processingSubMessage = computed(() => {
  if (queueInfo.inQueue) {
    const ahead = Math.max(queueInfo.position - 1, 0)
    return ahead > 0 ? `前面还有 ${ahead} 个任务，系统会自动开始处理` : '即将开始处理，请不要关闭页面'
  }
  return '请耐心等待，处理时间约30-60秒'
})

const showQueueAlert = computed(() => queueInfo.inQueue)
const queueAlertLines = computed(() => {
  if (!showQueueAlert.value) return []
  const lines = []
  if (queueInfo.queueLength > 0) {
    lines.push(`当前排队人数：${queueInfo.queueLength}`)
  }
  if (queueInfo.inQueue) {
    lines.push(`您排在第 ${queueInfo.position || 1} 位，请稍候`)
  }
  return lines
})

// 处理风格选择更新
const handleSelectedStyleUpdate = (value) => {
  selectedStyle.value = value
}

// 处理比例选择更新
const handleSelectedRatioUpdate = (value) => {
  selectedRatio.value = value
}

// 处理风格选择变化
const handleStyleChange = (style) => {
  if (style && BUILTIN_PROMPTS_SEAMLESS[style]) {
    isTemplateSelected.value = true
    if (!promptInput.value) {
      promptInput.value = ''
    }
  }
}

// 处理比例选择变化（不再影响手动提示词）
const handleRatioChange = () => {}

const userStore = useUserStore()
const router = useRouter()

// 文件上传处理
const handleFileChange = async (uploadFile) => {
  if (uploadFile) {
    // 如果之前有文件，先释放URL
    if (fileUrl.value && fileUrl.value.startsWith('blob:')) {
      URL.revokeObjectURL(fileUrl.value)
    }
    
    // 上传了新图片，清除之前的结果和localStorage中的任务ID
    result.value = null
    loading.value = false
    logs.value = []
    progress.value = 0
    currentTaskId.value = null
    
    // 取消之前的轮询
    if (cancelPolling.value) {
      cancelPolling.value()
      cancelPolling.value = null
    }
    
    // 清除之前保存的任务ID和状态（上传新图片时）
    localStorage.removeItem('ai_seamless_task')
    
    file.value = uploadFile
    fileUrl.value = URL.createObjectURL(uploadFile)
    
    // 自动比例不再改写提示词，后端会根据图片自动处理
  } else {
    // 文件被清除
    if (fileUrl.value && fileUrl.value.startsWith('blob:')) {
      URL.revokeObjectURL(fileUrl.value)
    }
    fileUrl.value = ''
    imageWidth.value = 0
    imageHeight.value = 0
  }
}

// 提交处理
const handleSubmit = async () => {
  if (!file.value) {
    ElMessage.warning('请先上传图片')
    return
  }
  
  // 检查用户是否已登录
  if (!userStore.isAuthenticated) {
    ElMessage({
      message: '请先登录再使用AI功能',
      type: 'warning',
      duration: 2000
    })
    router.push('/login?redirect=' + encodeURIComponent(router.currentRoute.value.fullPath))
    return
  }
  
  // 清除选中的历史记录项，显示处理结果
  selectedHistoryItem.value = null
  resetQueueInfo()
  
  // 开始新任务，清除之前的结果和localStorage中的旧任务ID
  result.value = null
  loading.value = true
  logs.value = ['开始上传图片...']
  progress.value = 5
  
  // 取消之前的轮询
  if (cancelPolling.value) {
    cancelPolling.value()
    cancelPolling.value = null
  }
  
  // 清除之前保存的任务ID和状态（开始新任务时）
  localStorage.removeItem('ai_seamless_task')
  
  const formData = new FormData()
  formData.append('image_file', file.value)
  // 传递模板名称或自定义提示词：优先用户输入，其次模板名称
  if (promptInput.value && promptInput.value.trim()) {
    formData.append('prompt', promptInput.value.trim())
  } else if (isTemplateSelected.value && selectedStyle.value) {
    // 使用模板名称，后端会处理比例标签
    formData.append('template_name', selectedStyle.value)
  }
  if (selectedRatio.value && selectedRatio.value !== '自动比例' && !formData.has('ratio_option')) {
    formData.append('ratio_option', selectedRatio.value)
  }
  
  try {
    logs.value.push('正在上传图片并创建任务...')
    progress.value = 15
    
    const response = await api.post('/ai/seamless/', formData, {
      headers: {
        'Content-Type': 'multipart/form-data'
      }
    })
    
    if (response.data.success && response.data.data.task_id) {
      const taskId = response.data.data.task_id
      currentTaskId.value = taskId
      
      // 保存任务ID到localStorage，用于页面刷新后恢复
      localStorage.setItem('ai_seamless_task', JSON.stringify({
        taskId: taskId,
        timestamp: Date.now()
      }))
      
      // 立即更新积分显示（如果后端返回了remaining_score）
      if (response.data.data.remaining_score !== undefined) {
        if (userStore.user) {
          userStore.user.count = response.data.data.remaining_score
        }
      }
      emitScoreChanged({ feature: 'WORKFLOW_SEAMLESS' })
      
      updateQueueInfo(response.data.data)
      if (queueInfo.inQueue) {
        logs.value.push(`任务已加入队列，当前排队 ${queueInfo.queueLength || 1} 个任务`)
        progress.value = Math.max(progress.value, 10)
      } else {
        logs.value.push('任务已创建，正在处理中...')
        progress.value = 20
      }
      
      // 开始轮询任务状态
      cancelPolling.value = pollTaskStatus(taskId, {
        onUpdate: (taskData) => {
          const wasQueued = queueInfo.inQueue
          updateQueueInfo(taskData)
          if (queueInfo.inQueue) {
            progress.value = Math.min(progress.value, 15)
            if (!wasQueued) {
              logs.value.push(`任务已进入排队队列，当前排队 ${queueInfo.queueLength || 1} 个任务`)
            }
            return
          }
          
          if (wasQueued && !queueInfo.inQueue) {
            logs.value.push('排队结束，AI 已开始处理任务...')
            progress.value = Math.max(progress.value, 25)
          }
          
          // 更新进度和日志
          if (taskData.status === TaskStatus.PROCESSING) {
            // 处理中，模拟进度（20-90%）
            if (progress.value < 90) {
              progress.value = Math.min(90, progress.value + 5)
            }
          }
          
          // 更新日志
          if (taskData.logs && taskData.logs.length > 0) {
            const newLogs = taskData.logs.slice(logs.value.length)
            newLogs.forEach(log => {
              if (typeof log === 'string') {
                logs.value.push(log)
              }
            })
          } else {
            // 根据状态显示日志
            if (taskData.status === TaskStatus.PROCESSING && logs.value.length < 3) {
              logs.value.push('图片上传完成，正在创建AI任务...')
            }
          }
        },
        onComplete: (taskData) => {
          // 任务完成
          progress.value = 100
          
          // 处理路径转换：确保所有路径都是可访问的URL
          const normalizePath = (path) => {
            if (!path) return null
            // 如果已经是完整URL，直接返回
            if (path.startsWith('http://') || path.startsWith('https://')) {
              return path
            }
            // 如果已经是相对路径（以/开头），直接返回（Vite代理会处理）
            if (path.startsWith('/')) {
              return path
            }
            // 否则添加/前缀
            return `/${path}`
          }
          
          // 处理 output_paths 数组
          let outputPaths = []
          if (taskData.output_paths && Array.isArray(taskData.output_paths)) {
            outputPaths = taskData.output_paths.map(normalizePath).filter(Boolean)
          }
          
          // 确定输出路径：优先使用 output_path，如果没有则使用 output_paths 的第一个
          let outputPath = normalizePath(taskData.output_path)
          if (!outputPath && outputPaths.length > 0) {
            outputPath = outputPaths[0]
          }
          
          // 确保切换到结果视图，清空历史记录选择
          selectedHistoryItem.value = null
          
          result.value = {
            output_path: outputPath,
            backup_path: normalizePath(taskData.backup_path),
            output_paths: outputPaths
          }
          
          // 更新原图URL：如果当前是blob URL，使用后端返回的原图路径（持久化）
          if (fileUrl.value && fileUrl.value.startsWith('blob:')) {
            // 释放blob URL
            URL.revokeObjectURL(fileUrl.value)
            // 使用后端返回的原图路径
            const originalImagePath = normalizePath(taskData.backup_path) || normalizePath(taskData.image_path)
            if (originalImagePath) {
              fileUrl.value = originalImagePath
            } else {
              fileUrl.value = ''
            }
          } else if (!fileUrl.value) {
            // 如果没有原图URL，尝试从后端获取
            const originalImagePath = normalizePath(taskData.backup_path) || normalizePath(taskData.image_path)
            if (originalImagePath) {
              fileUrl.value = originalImagePath
            }
          }
          
          if (outputPath || (taskData.output_paths && taskData.output_paths.length > 0)) {
            logs.value.push('处理成功，已获取结果')
            ElMessage.success('处理完成')
          } else {
            logs.value.push('任务完成，但未找到输出结果')
            ElMessage.warning('任务完成，但未找到输出结果，请检查任务状态')
          }
          
          loading.value = false
          resetQueueInfo()
          
          // 刷新历史记录
          fetchHistory()
          
          // 任务完成，保存完整状态到localStorage（包括原图和结果图）
          saveTaskStateToStorage()
          
          // 清除轮询
          cancelPolling.value = null
        },
        onError: (error) => {
          // 任务失败
          progress.value = 0
          logs.value.push(`处理失败: ${error.message || '未知错误'}`)
          ElMessage.error(error.message || '处理失败')
          loading.value = false
          resetQueueInfo()
          cancelPolling.value = null
          
          // 任务失败时，也保留localStorage，以便用户查看错误信息
          // localStorage.removeItem('ai_seamless_task') // 注释掉，保留任务状态
        }
      })
    } else {
      // 创建任务失败
      logs.value.push(`处理失败: ${response.data.message || '未知错误'}`)
      ElMessage.error(response.data.message || '处理失败')
      loading.value = false
    }
  } catch (error) {
    logs.value.push(`处理出错: ${error.message || '请求异常'}`)
    ElMessage.error('处理失败，请重试')
    console.error('处理失败:', error)
    loading.value = false
    resetQueueInfo()
  }
}

// 重置表单
const resetForm = () => {
  // 取消轮询
  if (cancelPolling.value) {
    cancelPolling.value()
    cancelPolling.value = null
  }
  
  result.value = null
  currentTaskId.value = null
  file.value = null
  handleFileChange(null)
  // 重置提示词相关
  promptInput.value = ''
  isTemplateSelected.value = false
  logs.value = []
  progress.value = 0
  resetQueueInfo()
  
  // 清除localStorage中的任务状态
  localStorage.removeItem('ai_seamless_task')
}

// 下载结果
// index: 可选参数，指定下载第几张图片（从0开始）。如果不提供，则下载所有图片（向后兼容）
const handleDownloadResult = (index = null) => {
  if (!result.value) {
    ElMessage.warning('没有可下载的结果')
    return
  }
  
  const paths = result.value.output_paths || (result.value.output_path ? [result.value.output_path] : [])
  
  if (paths.length === 0) {
    ElMessage.warning('没有可下载的结果，请检查任务是否已完成')
    return
  }
  
  // 如果指定了索引，只下载该索引的图片
  const downloadPaths = index !== null && index >= 0 && index < paths.length 
    ? [paths[index]] 
    : paths
  
  if (downloadPaths.length === 0) {
    ElMessage.warning('指定的图片不存在')
    return
  }
  
  // 下载指定的图片
  downloadPaths.forEach((path, idx) => {
    if (path) {
      // 如果是相对路径，转换为完整URL
      let downloadUrl = path
      if (path.startsWith('/')) {
        downloadUrl = `${window.location.origin}${path}`
      } else if (!path.startsWith('http://') && !path.startsWith('https://')) {
        downloadUrl = `${window.location.origin}/${path}`
      }
      
      // 添加延迟避免浏览器阻止多个下载
      setTimeout(() => {
        window.open(downloadUrl, '_blank')
      }, idx * 300)
    }
  })
  
  if (downloadPaths.length === 1) {
    ElMessage.success('下载已开始')
  } else {
    ElMessage.success(`已开始下载 ${downloadPaths.length} 张图片`)
  }
}

// 获取历史记录
const fetchHistory = async () => {
  historyLoading.value = true
  
  try {
    const response = await api.get('/ai/seamless/history/')
    
    if (response.data.success) {
      // 用于跟踪相同task_id的出现次数
      const taskIdCountMap = {}
      
      historyItems.value = response.data.data.map((item, index) => {
        const baseId = item.task_id || item.id || index
        const path = item.path || item.url || ''
        
        // 如果有路径，使用路径哈希来生成唯一ID（只取路径的最后部分作为标识）
        let uniqueId
        if (path) {
          // 使用路径的文件名部分作为唯一标识（更短更稳定）
          const pathParts = path.split(/[/\\]/)
          const fileName = pathParts[pathParts.length - 1] || ''
          // 如果有文件名，组合task_id和文件名；否则使用索引
          uniqueId = fileName ? `${baseId}_${fileName}` : `${baseId}_${index}`
        } else {
          // 没有路径时，使用计数来确保唯一性
          const count = (taskIdCountMap[baseId] = (taskIdCountMap[baseId] || 0) + 1)
          uniqueId = `${baseId}_${count}`
        }
        
        const originalUrl = item.image_path || ''
        
        return {
          id: uniqueId, // 唯一ID
          task_id: baseId,
          url: item.url,
          path: path, // 保存路径用于唯一标识
          date: new Date(item.timestamp || item.created_at),
          status: item.status || 'completed',
          status_display: item.status_display || '已完成',
          image_path: originalUrl,
          original_image_path: originalUrl
        }
      })
    } else {
      ElMessage.warning('获取历史记录失败')
    }
  } catch (error) {
    console.error('获取历史记录失败:', error)
  } finally {
    historyLoading.value = false
  }
}

// 查看历史记录项（在中间区域展示）
const viewHistoryItem = (item) => {
  // 关闭抽屉
  showHistoryDrawer.value = false
  
  if (!item.url) return
  
  // 如果任务还在处理中，不打开
  if (ACTIVE_STATUSES.includes(item.status)) {
    return
  }
  
  // 清除当前处理结果，显示历史记录图片
  result.value = null
  selectedHistoryItem.value = item
}

// 关闭预览图（从历史记录查看的）
const closePreview = () => {
  selectedHistoryItem.value = null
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
  
  // 优先从结果中获取
  if (result.value) {
    if (result.value.output_paths && result.value.output_paths.length > 0) {
      imageUrl = getOriginalImageUrl(result.value.output_paths[0])
    } else if (result.value.output_path) {
      imageUrl = getOriginalImageUrl(result.value.output_path)
    }
  }
  // 如果结果中没有，从历史记录项中获取
  else if (selectedHistoryItem.value) {
    const rawUrl = selectedHistoryItem.value.url || selectedHistoryItem.value.path || ''
    if (rawUrl) {
      imageUrl = getOriginalImageUrl(rawUrl)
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

// 删除历史记录项
const handleDeleteHistory = async (item) => {
  if (!item.task_id) {
    ElMessage.warning('无法删除：缺少任务ID')
    return
  }
  
  try {
    const response = await api.delete(`/ai/tasks/${item.task_id}/delete/`)
    
    if (response.data.success) {
      ElMessage.success('删除成功')
      // 如果删除的是当前选中的项，清空选择
      if (selectedHistoryItem.value && selectedHistoryItem.value.id === item.id) {
        selectedHistoryItem.value = null
      }
      // 刷新历史记录
      fetchHistory()
    } else {
      ElMessage.error(response.data.message || '删除失败')
    }
  } catch (error) {
    console.error('删除历史记录失败:', error)
    ElMessage.error(error.response?.data?.message || '删除失败')
  }
}

// 格式化日期
const formatDate = (date) => {
  if (!date) return ''
  // 如果 date 已经是 Date 对象，直接使用
  if (date instanceof Date) {
  return date.toLocaleString('zh-CN', {
      year: 'numeric',
      month: '2-digit',
      day: '2-digit',
      hour: '2-digit',
      minute: '2-digit'
    })
  }
  // 如果是字符串或其他格式，先转换为 Date 对象
  const dateObj = new Date(date)
  if (isNaN(dateObj.getTime())) return ''
  return dateObj.toLocaleString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit'
  })
}


// 格式化文件大小
const formatFileSize = (bytes) => {
  if (bytes < 1024) return `${bytes} B`
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(2)} KB`
  return `${(bytes / (1024 * 1024)).toFixed(2)} MB`
}

// 保存任务状态到localStorage
const saveTaskStateToStorage = () => {
  const storageKey = 'ai_seamless_task'
  try {
    const stateData = {
      taskId: currentTaskId.value,
      fileUrl: fileUrl.value,
      result: result.value,
      loading: loading.value,
      progress: progress.value,
      logs: logs.value ? [...logs.value] : [],
      timestamp: Date.now()
    }
    
    // 如果有任务ID（处理中）或结果（已完成），都保存
    if (stateData.taskId || stateData.result) {
      localStorage.setItem(storageKey, JSON.stringify(stateData))
    } else if (stateData.fileUrl && stateData.result) {
      // 即使没有taskId，如果有原图和结果，也保存（已完成状态）
      localStorage.setItem(storageKey, JSON.stringify(stateData))
    }
  } catch (error) {
    console.error('[保存状态] Seamless失败:', error)
  }
}

// 恢复任务状态和原图
const restoreTaskState = async () => {
  const storageKey = 'ai_seamless_task'
  const savedTask = localStorage.getItem(storageKey)
  
  // 如果没有保存的任务，清除原图（确保从其他页面进入时不会显示原图）
  if (!savedTask) {
    if (fileUrl.value && fileUrl.value.startsWith('blob:')) {
        URL.revokeObjectURL(fileUrl.value)
      fileUrl.value = ''
    }
    return
  }
  
  try {
    const taskInfo = JSON.parse(savedTask)
    const taskId = taskInfo.taskId
    
    // 检查是否是页面刷新（通过sessionStorage标记）
    const isPageRefresh = !sessionStorage.getItem('ai_seamless_page_loaded')
    
    // 如果没有taskId，尝试从localStorage恢复已完成的结果（只在切换功能时恢复，刷新时不恢复）
    if (!taskId) {
      if (taskInfo.result && taskInfo.fileUrl && !isPageRefresh) {
        // 恢复已完成的结果和原图（只在切换功能时，刷新时不恢复）
        result.value = taskInfo.result
        fileUrl.value = taskInfo.fileUrl
        loading.value = false
        progress.value = 100
        currentTaskId.value = null
        logs.value = taskInfo.logs && taskInfo.logs.length > 0 ? taskInfo.logs : ['任务已完成']
        return
      }
      // 如果没有结果也没有任务ID，认为是无效缓存，清除
      if (!taskInfo.result) {
      localStorage.removeItem(storageKey)
      }
      return
    }
    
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
      
      // 如果任务还在处理中，恢复状态和原图（刷新和切换功能时都要恢复）
      if ([TaskStatus.QUEUED, TaskStatus.PENDING, TaskStatus.PROCESSING].includes(taskData.status)) {
        // 恢复原图（处理中状态时恢复）
        if (!fileUrl.value) {
          let imagePath = null
          if (taskData.backup_path) {
            imagePath = normalizePath(taskData.backup_path)
          } else if (taskData.image_path) {
            imagePath = normalizePath(taskData.image_path)
          } else if (taskInfo.fileUrl) {
            // 如果后端没有返回原图路径，使用保存的fileUrl
            imagePath = taskInfo.fileUrl
          }
          if (imagePath) {
            fileUrl.value = imagePath
          }
        }
        currentTaskId.value = taskId
        loading.value = true
        progress.value = taskData.status === TaskStatus.PROCESSING ? 50 : 20
        logs.value = taskInfo.logs && taskInfo.logs.length > 0 ? [...taskInfo.logs] : ['正在恢复任务状态...', `任务ID: ${taskId}`, `状态: ${taskData.status_display || taskData.status}`]
        
        // 恢复队列信息
        if (taskData.queue_info) {
          Object.assign(queueInfo, taskData.queue_info)
        } else if (taskInfo.queueInfo) {
          Object.assign(queueInfo, taskInfo.queueInfo)
        }
        
        // 重新开始轮询
        cancelPolling.value = pollTaskStatus(taskId, {
          onUpdate: (updatedTaskData) => {
            const wasQueued = queueInfo.inQueue
            updateQueueInfo(updatedTaskData)
            if (queueInfo.inQueue) {
              progress.value = Math.min(progress.value, 15)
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
            
            // 更新日志
            if (updatedTaskData.logs && Array.isArray(updatedTaskData.logs)) {
              const newLogs = updatedTaskData.logs.slice(logs.value.length)
              newLogs.forEach(log => {
                if (typeof log === 'string') {
                  logs.value.push(log)
                }
              })
            }
            
            // 保存状态
            saveTaskStateToStorage()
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
            
            let outputPaths = []
            if (completedTaskData.output_paths && Array.isArray(completedTaskData.output_paths)) {
              outputPaths = completedTaskData.output_paths.map(normalizePath).filter(Boolean)
            }
            
            let outputPath = normalizePath(completedTaskData.output_path)
            if (!outputPath && outputPaths.length > 0) {
              outputPath = outputPaths[0]
            }
            
            if (outputPath || outputPaths.length > 0) {
              result.value = {
                output_path: outputPath,
                backup_path: normalizePath(completedTaskData.backup_path),
                output_paths: outputPaths
              }
              logs.value.push('任务完成！')
              ElMessage.success('处理完成')
            }
            
            loading.value = false
            resetQueueInfo()
            
            // 任务完成，保存完整状态到localStorage（包括原图和结果图）
            saveTaskStateToStorage()
          },
          onError: (error) => {
            progress.value = 0
            logs.value.push(`处理失败: ${error.message || '未知错误'}`)
            ElMessage.error(error.message || '处理失败')
            loading.value = false
            resetQueueInfo()
            
            // 任务失败，清除原图缓存和任务状态
            if (fileUrl.value) {
              if (fileUrl.value.startsWith('blob:')) {
                URL.revokeObjectURL(fileUrl.value)
              }
              fileUrl.value = ''
            }
            
            localStorage.removeItem(storageKey)
          }
        })
        
        ElMessage.info('已恢复正在处理的任务')
      } else {
        // 任务已完成或失败，尝试从localStorage恢复已完成的结果（只在切换功能时，刷新时不恢复）
        if (!isPageRefresh) {
        try {
          const savedState = localStorage.getItem(storageKey)
          if (savedState) {
            const stateData = JSON.parse(savedState)
            if (stateData.result && stateData.fileUrl) {
              // 恢复已完成的结果和原图
              result.value = stateData.result
              fileUrl.value = stateData.fileUrl
              loading.value = false
              progress.value = 100
              currentTaskId.value = stateData.taskId || null
              logs.value = stateData.logs && stateData.logs.length > 0 ? stateData.logs : ['任务已完成']
              return
            }
          }
        } catch (e) {
          console.error('从localStorage恢复状态失败:', e)
          }
        }
        
        // 如果无法恢复或是刷新，清除所有缓存（包括原图）
        if (fileUrl.value) {
          if (fileUrl.value.startsWith('blob:')) {
            URL.revokeObjectURL(fileUrl.value)
          }
          fileUrl.value = ''
        }
        // 清除结果和其他状态
        result.value = null
        progress.value = 0
        loading.value = false
        currentTaskId.value = null
        logs.value = []
        
            // 只有在任务不是已完成时才清除无效缓存
            if (taskData.status !== TaskStatus.COMPLETED) {
        localStorage.removeItem(storageKey)
        }
      }
    } else {
      // 任务不存在或获取失败，尝试从localStorage恢复已完成的结果（只在切换功能时）
      if (!isPageRefresh) {
        try {
          const savedState = localStorage.getItem(storageKey)
          if (savedState) {
            const stateData = JSON.parse(savedState)
            if (stateData.result && stateData.fileUrl) {
              result.value = stateData.result
              fileUrl.value = stateData.fileUrl
              loading.value = false
              progress.value = 100
              currentTaskId.value = stateData.taskId || null
              logs.value = stateData.logs && stateData.logs.length > 0 ? stateData.logs : ['任务已完成（从缓存恢复）']
              return
            }
          }
        } catch (e) {
          console.error('从localStorage恢复状态失败:', e)
        }
      }
      
      // 清除原图和任务状态
      if (fileUrl.value) {
        if (fileUrl.value.startsWith('blob:')) {
          URL.revokeObjectURL(fileUrl.value)
        }
        fileUrl.value = ''
      }
      // 出错时不再强制清除 storageKey，避免短暂异常导致状态丢失
    }
  } catch (error) {
      console.error('恢复任务状态失败:', error)
      // 如果恢复失败，尝试从localStorage恢复（只在切换功能时）
      const isPageRefresh = !sessionStorage.getItem('ai_seamless_page_loaded')
      if (!isPageRefresh) {
      try {
        const savedState = localStorage.getItem(storageKey)
        if (savedState) {
          const stateData = JSON.parse(savedState)
          if (stateData.result && stateData.fileUrl) {
            result.value = stateData.result
            fileUrl.value = stateData.fileUrl
            loading.value = false
            progress.value = 100
            currentTaskId.value = stateData.taskId || null
            logs.value = stateData.logs && stateData.logs.length > 0 ? stateData.logs : ['任务已完成（从缓存恢复）']
            return
          }
        }
      } catch (e) {
        console.error('从localStorage恢复状态失败:', e)
        }
      }
      // 出错时也清除原图
      if (fileUrl.value) {
        if (fileUrl.value.startsWith('blob:')) {
          URL.revokeObjectURL(fileUrl.value)
        }
        fileUrl.value = ''
      }
      // 同样，这里不强制清除 storageKey，以便后续还能尝试恢复
  }
}

onMounted(() => {
  // 检查是否是页面刷新（通过检查 sessionStorage 中的标记）
  const isPageRefresh = !sessionStorage.getItem('ai_seamless_page_loaded')
  
  if (isPageRefresh) {
    // 首次加载或刷新页面，设置标记
    sessionStorage.setItem('ai_seamless_page_loaded', 'true')
    
    // 刷新时：清除配置（配置只在切换功能时保持）
    sessionStorage.removeItem('ai_seamless_config')
    
    // 刷新时：清除已完成的结果和原图（但保留处理中的任务）
    const savedTask = localStorage.getItem('ai_seamless_task')
    if (savedTask) {
      try {
        const taskInfo = JSON.parse(savedTask)
        // 如果没有taskId或任务已完成（有result但没有loading），清除结果和原图
        if (!taskInfo.taskId || (taskInfo.result && !taskInfo.loading)) {
          // 清除已完成的结果，但保留处理中的任务
          if (taskInfo.result && !taskInfo.loading) {
            // 任务已完成，清除结果和原图
  localStorage.removeItem('ai_seamless_task')
            // 清理blob URL
            if (taskInfo.fileUrl && taskInfo.fileUrl.startsWith('blob:')) {
              URL.revokeObjectURL(taskInfo.fileUrl)
            }
          }
        }
        // 如果有taskId且loading为true，说明任务还在处理中，保留任务状态
      } catch (e) {
        console.error('检查任务状态失败:', e)
      }
    }
    
    // 重置配置为默认值
    promptInput.value = ''
    selectedStyle.value = '默认描述词（接回位）'
    selectedRatio.value = '自动比例'
    isTemplateSelected.value = false
  } else {
    // 不是刷新，可能是从其他页面切换回来，恢复配置
    restoreConfig()
  }
  
  // 取消之前的轮询（如果有）
  if (cancelPolling.value) {
    cancelPolling.value()
    cancelPolling.value = null
  }
  
  // 清理文件URL（如果是blob URL，且不是从存储恢复的）
  if (fileUrl.value && fileUrl.value.startsWith('blob:')) {
    URL.revokeObjectURL(fileUrl.value)
  }
  
  // 重置状态变量（如果是从刷新进入，且没有处理中的任务）
  const savedTask = localStorage.getItem('ai_seamless_task')
  if (!savedTask || isPageRefresh) {
    // 只有在没有保存的任务，或者是刷新且没有处理中任务时，才重置
    const hasProcessingTask = savedTask && (() => {
      try {
        const taskInfo = JSON.parse(savedTask)
        return taskInfo.taskId && taskInfo.loading
      } catch {
        return false
      }
    })()
    
    if (!hasProcessingTask) {
  file.value = null
  fileUrl.value = ''
  result.value = null
  loading.value = false
  progress.value = 0
  logs.value = []
  currentTaskId.value = null
  selectedHistoryItem.value = null
  imageWidth.value = 0
  imageHeight.value = 0
  resetQueueInfo()
    }
  }
  
  // 获取历史记录
  fetchHistory()
  
  // 恢复任务状态（如果有处理中的任务，会恢复；如果是已完成的结果且不是刷新，也会恢复）
  if (!isPageRefresh) {
    restoreTaskState()
  } else {
    // 刷新时，只恢复处理中的任务，不恢复已完成的结果
    restoreTaskState()
  }
})

// 组件激活时恢复任务状态
onActivated(() => {
  // 先保存当前状态（防止切换页面时丢失）
  saveTaskStateToStorage()
  // 恢复配置（切换功能时保持）
  restoreConfig()
  // 然后恢复任务状态（包括原图和结果图）
  restoreTaskState()
})

// 监听关键状态变化，自动保存（防抖）
let saveStateTimeout = null
watch([currentTaskId, fileUrl, result, loading], () => {
  if (saveStateTimeout) {
    clearTimeout(saveStateTimeout)
  }
  saveStateTimeout = setTimeout(() => {
    saveTaskStateToStorage()
  }, 500)
}, { deep: true })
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

.feature-header {
  position: relative;
  overflow: hidden;
  padding: 16px;
  background: var(--bg-card);
  border: 1px solid var(--border-color);
}

.feature-icon {
  color: var(--text-primary);
}

.prompt-input {
  width: 100%;
}

.queue-alert :deep(.el-alert__content) {
  line-height: 1.5;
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

