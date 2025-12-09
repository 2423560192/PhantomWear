<!--
  印花提取功能页面 - 统一入口
  作用：整合标准版、进阶版、进阶Pro版提取功能，通过标签页切换
  功能：
  - 标签页切换（标准/进阶/进阶Pro）
  - 根据选择的标签页显示对应的参数配置
  - 共享结果展示和历史记录功能
-->
<template>
  <div class="ai-feature">
    <!-- 主要内容区域 -->
    <div class="grid grid-cols-1 lg:grid-cols-12 gap-2">
      <!-- 左侧上传和表单区域 -->
      <div class="lg:col-span-3 flex flex-col gap-2 h-[calc(100vh-152px)]">
        <!-- 功能标题 - 放在左侧区域上方 -->
    <AIFeatureHeader
      :title="'印花提取'"
      :description="'智能提取印花图案,支持多种版本和参数调节,让AI为您打造完美的印花设计'"
      :icon="Picture"
      :cost-tag="''"
      :tooltip="getCurrentTooltip()"
      variant="default"
      class="compact-header flex-shrink-0"
    />
        
        <div class="glass-card p-3 rounded-xl flex-1 flex flex-col min-h-0 overflow-hidden">
          <div class="flex-1 overflow-y-auto upload-scroll-area space-y-3">
            <!-- 切换按钮 -->
            <el-tabs v-model="activeTab" class="extract-tabs mb-3" @tab-change="handleTabChange">
              <el-tab-pane label="普通版" name="basic" />
              <el-tab-pane label="进阶版" name="premium" />
              <el-tab-pane label="增强版" name="enhanced" />
              <el-tab-pane label="进阶版Pro" name="advanced" />
              <el-tab-pane label="多模态提取" name="comprehensive" />
            </el-tabs>
            
            <!-- 上传框组件 -->
            <ImageUploadBox 
              v-model="file"
              @change="handleFileChange"
            />
            
            <div class="mt-3">
              <h3 class="text-sm font-medium mb-2 text-black">生成设置</h3>
              
              <!-- 生成数量选择 - 根据版本显示不同选项 -->
              <div class="mb-3" v-if="activeTab !== 'enhanced' && activeTab !== 'comprehensive'">
                <label class="block text-sm font-medium mb-2 text-black">生成数量</label>
                <div class="w-full flex justify-between gap-2">
                  <!-- 标准版：1张或2张 -->
                  <template v-if="activeTab === 'basic'">
                    <button
                      type="button"
                      :class="['option-button', { 'option-button-active': form.count === 1 }]"
                      @click="form.count = 1"
                    >
                      <div class="flex flex-col items-center">
                        <span>1张</span>
                        <span class="text-xs">(3积分)</span>
                      </div>
                    </button>
                    <button
                      type="button"
                      :class="['option-button', { 'option-button-active': form.count === 2 }]"
                      @click="form.count = 2"
                    >
                      <div class="flex flex-col items-center">
                        <span>2张</span>
                        <span class="text-xs">(5积分)</span>
                      </div>
                    </button>
                  </template>
                  <!-- 进阶版和进阶Pro版：1张、2张或4张 -->
                  <template v-else>
                    <button
                      type="button"
                      :class="['option-button', { 'option-button-active': form.count === 1 }]"
                      @click="form.count = 1"
                    >
                      <div class="flex flex-col items-center">
                        <span>1张</span>
                        <span class="text-xs">({{ getCountCost(1) }}积分)</span>
                      </div>
                    </button>
                    <button
                      type="button"
                      :class="['option-button', { 'option-button-active': form.count === 2 }]"
                      @click="form.count = 2"
                    >
                      <div class="flex flex-col items-center">
                        <span>2张</span>
                        <span class="text-xs">({{ getCountCost(2) }}积分)</span>
                      </div>
                    </button>
                    <button
                      type="button"
                      :class="['option-button', { 'option-button-active': form.count === 4 }]"
                      @click="form.count = 4"
                    >
                      <div class="flex flex-col items-center">
                        <span>4张</span>
                        <span class="text-xs">({{ getCountCost(4) }}积分)</span>
                      </div>
                    </button>
                  </template>
                </div>
              </div>
              
              <!-- 多模态提取说明 -->
              <div v-if="activeTab === 'comprehensive'" class="mb-3">
                <div class="text-sm text-black bg-blue-50 p-3 rounded-lg border border-blue-200">
                  <p class="font-medium mb-1">多模态提取说明</p>
                  <p class="text-xs">同时使用多种模型方式处理，生成4张图片(周定15积分)</p>
                </div>
              </div>
              
              <!-- 分辨率选择 - 仅进阶Pro版显示 -->
              <div v-if="activeTab === 'advanced'" class="mb-3">
                <label class="block text-sm font-medium mb-2 text-black">图片分辨率</label>
                <div class="w-full flex justify-between gap-2">
                  <button
                    type="button"
                    :class="['option-button', { 'option-button-active': form.resolution === '1K' }]"
                    @click="form.resolution = '1K'"
                  >
                    <div class="flex flex-col items-center">
                      <span>1K标准</span>
                      <span class="text-xs">快速</span>
                    </div>
                  </button>
                  <button
                    type="button"
                    :class="['option-button', { 'option-button-active': form.resolution === '2K' }]"
                    @click="form.resolution = '2K'"
                  >
                    <div class="flex flex-col items-center">
                      <span>2K高清</span>
                      <span class="text-xs">推荐</span>
                    </div>
                  </button>
                  <button
                    type="button"
                    :class="['option-button', { 'option-button-active': form.resolution === '4K' }]"
                    @click="form.resolution = '4K'"
                  >
                    <div class="flex flex-col items-center">
                      <span>4K超清</span>
                      <span class="text-xs">最佳质量</span>
                    </div>
                  </button>
                </div>
                <div class="mt-2 text-xs text-black">
                  最终分辨率: {{ getFinalResolution() }}
                </div>
              </div>
              
              <!-- 提示词设置 - 根据版本使用不同的配置 -->
              <div class="prompt-settings-wrapper">
                <div class="flex items-center justify-between mb-2">
                  <h3 class="text-sm font-medium text-black">提示词设置</h3>
                  <el-tag 
                    size="small" 
                    effect="plain"
                    class="cost-tag-inline text-xs py-0.5 px-2 bg-gray-100 dark:bg-gray-800 text-black border-gray-300 dark:border-gray-600 rounded-full"
                  >
                    {{ getCurrentCostTag() }}
                  </el-tag>
                </div>
              <PromptSettings
                :prompt="promptInput"
                :selected-style="selectedStyle"
                :selected-ratio="selectedRatio"
                :styles="getCurrentStyles()"
                :ratios="getCurrentRatios()"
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
                v-if="showEnhancedQueueAlert"
                type="warning"
                :closable="false"
                show-icon
                class="queue-alert mt-4"
              >
                <template #default>
                  <p v-for="line in enhancedQueueAlertLines" :key="line">{{ line }}</p>
                </template>
              </el-alert>
              
            </div>
            
            <ProcessingLogs :logs="currentState.logs" />
          </div>
          <div class="pt-3 flex justify-center">
            <el-button
              type="primary"
              size="default"
              :loading="currentState.loading"
              :disabled="!file"
              @click="handleSubmit"
              class="modern-submit-btn w-full max-w-[240px]"
            >
              <span class="flex items-center gap-2">
                <el-icon><MagicStick /></el-icon>
                开始提取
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
          
          <div class="flex-1 overflow-hidden min-h-0">
            <!-- 显示历史记录图片 -->
            <div v-if="currentState.selectedHistoryItem && !currentState.loading && !currentState.result" class="h-full flex flex-col">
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
              <div class="flex-1 min-h-0 overflow-hidden">
                <HistoryImageViewer :item="currentState.selectedHistoryItem" />
              </div>
            </div>
            
            <!-- 空状态提示 - 左右分屏布局 -->
            <div v-if="!currentState.result && !currentState.loading && !currentState.selectedHistoryItem" class="h-full grid grid-cols-2 gap-4">
              <!-- 左边：原图区域 -->
              <div class="flex flex-col h-full border border-dashed border-gray-300 rounded-lg">
                <div class="text-center py-2 border-b border-gray-200 bg-gray-50/50 rounded-t-lg">
                  <span class="text-sm font-medium text-gray-600">上传的预览图</span>
                </div>
                <div class="flex-1 flex items-center justify-center p-4">
                  <div v-if="originalPreviewUrl" class="w-full h-full flex items-center justify-center">
                    <el-image :src="originalPreviewUrl" fit="contain" class="max-h-full max-w-full rounded" />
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
                  <p class="text-white font-medium">上传图片并点击"开始提取"按钮开始处理</p>
                  <p class="text-sm text-white/80 mt-2">或从右侧历史记录中选择图片查看</p>
                </div>
              </div>
            </div>
            
            <!-- 处理中状态 - 左右分屏布局 -->
            <div v-if="currentState.loading" class="h-full grid grid-cols-2 gap-4">
              <!-- 左边：原图区域 -->
              <div class="flex flex-col h-full border border-dashed border-gray-300 rounded-lg">
                <div class="text-center py-2 border-b border-gray-200 bg-gray-50/50 rounded-t-lg">
                  <span class="text-sm font-medium text-gray-600">上传的预览图</span>
                </div>
                <div class="flex-1 flex items-center justify-center p-4">
                  <div v-if="originalPreviewUrl" class="w-full h-full flex items-center justify-center">
                    <el-image :src="originalPreviewUrl" fit="contain" class="max-h-full max-w-full rounded" />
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
              :progress="currentState.progress"
              :show-progress="true"
            />
                </div>
              </div>
            </div>
            
            <!-- 有结果状态 - 左右分屏布局 -->
            <div v-if="currentState.result && !currentState.loading" class="h-full flex flex-col">
              <div class="flex-1 grid grid-cols-2 gap-4 min-h-0">
                <!-- 左边：原图区域 -->
                <div class="flex flex-col h-full border border-gray-200 rounded-lg overflow-hidden">
                  <div class="text-center py-2 border-b border-gray-200 bg-gray-50/50">
                    <span class="text-sm font-medium text-gray-600">上传的预览图</span>
                  </div>
                  <div class="flex-1 flex items-center justify-center p-4 overflow-hidden">
                    <el-image 
                      v-if="originalPreviewUrl" 
                      :src="originalPreviewUrl" 
                      fit="contain" 
                      class="max-h-full max-w-full rounded"
                      :preview-src-list="[originalPreviewUrl]"
                    />
                  </div>
                </div>
                <!-- 右边：结果区域 -->
                <div class="flex flex-col h-full border border-gray-200 rounded-lg overflow-hidden">
                  <div class="text-center py-2 border-b border-gray-200 bg-gray-50/50">
                    <span class="text-sm font-medium text-gray-600">处理的结果图</span>
                  </div>
                  <div class="flex-1 flex items-center justify-center p-4 overflow-hidden">
                    <!-- 多模态提取：2x2网格展示 -->
                    <div v-if="activeTab === 'comprehensive' && currentState.result.output_paths && currentState.result.output_paths.length >= 2" class="w-full h-full overflow-y-auto">
                      <div class="grid grid-cols-2 gap-3">
                        <div v-for="(path, index) in currentState.result.output_paths.slice(0, 4)" :key="index" class="flex flex-col">
                          <div class="text-xs text-center mb-1 text-gray-600 font-medium">
                            {{ getComprehensiveVersionLabel(index) }}
                          </div>
                          <div class="aspect-square border border-gray-200 rounded-lg overflow-hidden bg-gray-50">
                            <el-image 
                              :src="path" 
                              fit="contain" 
                              class="w-full h-full rounded cursor-pointer"
                              :preview-src-list="currentState.result.output_paths"
                              :initial-index="index"
                            />
                          </div>
                        </div>
                      </div>
                    </div>
                    <!-- 多图结果（非多模态提取） -->
                    <div v-else-if="currentState.result.output_paths && currentState.result.output_paths.length > 1" class="w-full h-full overflow-y-auto">
                      <div class="grid grid-cols-2 gap-2">
                        <div v-for="(path, index) in currentState.result.output_paths" :key="index" class="aspect-square">
                          <el-image 
                            :src="path" 
                            fit="contain" 
                            class="w-full h-full rounded cursor-pointer"
                            :preview-src-list="currentState.result.output_paths"
                            :initial-index="index"
                          />
                        </div>
                      </div>
                    </div>
                    <!-- 单图结果 -->
                    <el-image 
                      v-else-if="currentState.result.output_path || (currentState.result.output_paths && currentState.result.output_paths.length === 1)"
                      :src="currentState.result.output_path || currentState.result.output_paths[0]" 
                      fit="contain" 
                      class="max-h-full max-w-full rounded cursor-pointer"
                      :preview-src-list="[currentState.result.output_path || currentState.result.output_paths[0]]"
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
                  v-if="!currentState.result.output_paths || currentState.result.output_paths.length <= 1"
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
                  v-for="(path, index) in (currentState.result.output_paths && currentState.result.output_paths.length > 1 ? currentState.result.output_paths : [])" 
                  :key="index"
                  type="primary" 
                  size="default"
                  @click="handleDownloadResult(index)"
                  class="flex-shrink-0"
                >
                  <span class="flex items-center gap-2">
                    <el-icon><Download /></el-icon>
                    {{ activeTab === 'comprehensive' ? `下载${getComprehensiveVersionLabel(index)}` : `下载结果${index + 1}` }}
                  </span>
                </el-button>
                <el-button @click="resetForm" class="flex-shrink-0">
                  <span class="flex items-center gap-2">
                    <el-icon><RefreshRight /></el-icon>
                    重新提取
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
      class="publish-work-dialog"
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
import { ref, reactive, onMounted, onActivated, onBeforeUnmount, watch, computed, nextTick } from 'vue'
import { useRoute, useRouter } from 'vue-router'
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
  EXTRACT_STYLE_PROMPTS,
  BUILTIN_PROMPTS_PREMIUM,
  BUILTIN_PROMPTS_ADVANCED,
  BUILTIN_PROMPTS_ENHANCED,
  OUTPUT_RATIO_OPTIONS
} from '../../config/ai'
import { pollTaskStatus, TaskStatus } from '../../utils/taskPolling'
import { getOriginalImageUrl } from '../../utils/imageUrl'

const route = useRoute()
const router = useRouter()
const ACTIVE_STATUSES = [TaskStatus.PENDING, TaskStatus.PROCESSING, TaskStatus.QUEUED]

const createQueueInfo = () => ({
  inQueue: false,
  position: 0,
  queueLength: 0,
  activeSlots: 0,
  maxSlots: 2
})

const createInitialTabState = () => ({
  loading: false,
  result: null,
  logs: [],
  progress: 0,
  currentTaskId: null,
  cancelPolling: null,
  selectedHistoryItem: null,
  queueInfo: createQueueInfo(),
  file: null,  // 当前标签页的上传文件
  fileUrl: '',  // 当前标签页的文件预览URL
  filePreviewUrl: '', // 可持久化的文件预览（data URL 或后端地址）
  tempObjectUrl: null, // 临时 object URL，便于及时 revoke
  imageWidth: 0,
  imageHeight: 0,
  // 表单参数配置
  formConfig: {
    count: 1,
    resolution: '4K'  // 仅进阶Pro版使用，默认4K
  },
  // 选择的模板和比例
  selectedStyle: '',
  selectedRatio: '自动比例',
  autoDetectedRatioLabel: '',
  // 提示词输入
  promptInput: '',
  isTemplateSelected: false
})

const tabStates = reactive({
  basic: createInitialTabState(),
  premium: createInitialTabState(),
  advanced: createInitialTabState(),
  enhanced: createInitialTabState(),  // 添加增强版的状态
  comprehensive: createInitialTabState()  // 添加多模态提取的状态
})

// 当前选中的标签页，支持从路由参数读取
const activeTab = ref(route.query.tab || 'basic')

const currentState = computed(() => tabStates[activeTab.value] || tabStates.basic)
// 统一的原图预览URL：优先使用当前标签页的fileUrl/filePreviewUrl，其次回退到任务/历史记录中的原图路径
const originalPreviewUrl = computed(() => {
  const state = currentState.value
  if (!state) return ''
  // 1. 直接使用当前标签页的预览URL
  if (state.filePreviewUrl) {
    return state.filePreviewUrl
  }
  if (state.fileUrl) {
    return state.fileUrl
  }
  // 2. 如果有结果，尝试从结果中恢复原图路径
  if (state.result) {
    const result = state.result
    if (result.backup_path) {
      return result.backup_path
    }
    if (result.image_path) {
      return result.image_path
    }
    if (result.original_image_path) {
      return result.original_image_path
    }
  }
  // 3. 如果正在查看历史记录项，从历史记录条目中恢复原图
  if (state.selectedHistoryItem) {
    const item = state.selectedHistoryItem
    return item.image_path || item.original_image_path || ''
  }
  return ''
})
const isEnhancedTab = computed(() => activeTab.value === 'enhanced')

const resetTabState = (tab) => {
  const prevState = tabStates[tab]
  if (prevState?.cancelPolling) {
    prevState.cancelPolling()
  }
  tabStates[tab] = createInitialTabState()
}

const ensureQueueInfo = (state) => {
  if (!state.queueInfo) {
    state.queueInfo = createQueueInfo()
  }
  return state.queueInfo
}

const convertFileToDataUrl = (file) => {
  return new Promise((resolve, reject) => {
    const reader = new FileReader()
    reader.onload = () => resolve(reader.result)
    reader.onerror = (error) => reject(error)
    reader.readAsDataURL(file)
  })
}

const revokeTempObjectUrl = (state) => {
  if (state?.tempObjectUrl) {
    URL.revokeObjectURL(state.tempObjectUrl)
    state.tempObjectUrl = null
  }
}

const preparePersistentPreview = async (file, state) => {
  if (!file || typeof file === 'string') return
  try {
    const dataUrl = await convertFileToDataUrl(file)
    if (state.file !== file) {
      return
    }
    state.filePreviewUrl = dataUrl
    state.fileUrl = dataUrl
    revokeTempObjectUrl(state)
  } catch (error) {
    console.error('生成文件预览失败:', error)
  }
}

const isFileLikeObject = (value) => {
  if (!value) return false
  if (typeof File !== 'undefined' && value instanceof File) return true
  if (typeof Blob !== 'undefined' && value instanceof Blob) return true
  return false
}

const resetQueueInfo = (state) => {
  const info = ensureQueueInfo(state)
  info.inQueue = false
  info.position = 0
  info.queueLength = 0
  info.activeSlots = 0
  info.maxSlots = 2
}

const updateQueueInfo = (state, meta = {}) => {
  if (!meta) return
  const info = ensureQueueInfo(state)
  const prevQueued = info.inQueue
  const queueSize = meta.queue_size ?? meta.queueSize
  const queuePosition = meta.queue_position ?? meta.queuePosition
  const inQueue = meta.in_queue ?? meta.inQueue
  const activeSlots = meta.active_slots ?? meta.activeSlots
  const maxSlots = meta.max_slots ?? meta.maxSlots

  if (typeof maxSlots === 'number' && maxSlots > 0) {
    info.maxSlots = maxSlots
  }
  if (typeof activeSlots === 'number') {
    info.activeSlots = activeSlots
  }
  if (typeof queueSize === 'number') {
    info.queueLength = queueSize
  }
  if (typeof queuePosition === 'number') {
    info.position = queuePosition
  }
  if (typeof inQueue === 'boolean') {
    info.inQueue = inQueue
  } else {
    info.inQueue = info.queueLength > 0 && info.position > 0
  }

  if (!info.inQueue && info.queueLength === 0) {
    info.position = 0
  }

  if (prevQueued && !info.inQueue) {
    state.logs.push('排队完成，任务正在开始处理...')
  }
}

// 获取当前标签页的存储键（任务ID）——仅用于保存任务ID等轻量信息
const getTaskStorageKey = (tab = activeTab.value) => {
  return `ai_extract_pattern_${tab}_task`
}

// 获取当前标签页的视图状态存储键（完整界面状态）
const getViewStateStorageKey = (tab = activeTab.value) => {
  return `ai_extract_pattern_${tab}_state`
}

// 保存当前标签页的任务状态到localStorage
const saveTaskStateToStorage = (tab = activeTab.value) => {
  const state = tabStates[tab]
  if (!state) return
  
  const taskStorageKey = getTaskStorageKey(tab)
  const viewStateStorageKey = getViewStateStorageKey(tab)
  try {
    // 获取文件URL - 确保是后端路径，不是blob URL
    let fileUrl = state.filePreviewUrl || state.fileUrl
    if (fileUrl && fileUrl.startsWith('blob:')) {
      // blob URL不能持久化，需要从任务数据中获取
      fileUrl = null
    }
    
    // 视图状态：用于恢复界面（文件、结果、进度、日志等）
    const viewState = {
      taskId: state.currentTaskId,
      fileUrl: fileUrl,
      filePreviewUrl: fileUrl,
      // 确保 result 对象包含完整的 output_paths 数组
      result: state.result ? {
        ...state.result,
        // 确保 output_paths 是数组，即使只有单图也要保存为数组格式
        output_paths: Array.isArray(state.result.output_paths) && state.result.output_paths.length > 0
          ? state.result.output_paths
          : (state.result.output_path ? [state.result.output_path] : [])
      } : null,
      loading: state.loading,
      progress: state.progress,
      logs: state.logs ? [...state.logs] : [],
      timestamp: Date.now(),
      tab: tab
    }
    
    // 如果有任务ID（处理中）或结果（已完成），都保存视图状态
    // 处理中状态（loading=true 且有 taskId）也要保存
    if (viewState.taskId || viewState.result || (viewState.loading && viewState.taskId) || viewState.fileUrl) {
      localStorage.setItem(viewStateStorageKey, JSON.stringify(viewState))
    } else {
      // 如果没有需要保存的内容，清除视图状态
      localStorage.removeItem(viewStateStorageKey)
    }

    // 任务键：只保存轻量的任务信息（用于刷新后去后端查询）
    if (state.currentTaskId) {
      const taskMeta = {
        taskId: state.currentTaskId,
        timestamp: Date.now(),
        tab
      }
      localStorage.setItem(taskStorageKey, JSON.stringify(taskMeta))
    } else {
      localStorage.removeItem(taskStorageKey)
    }
  } catch (error) {
    console.error(`[保存状态] ${tab}标签页失败:`, error)
  }
}

// 清除当前标签页的保存状态
const clearTaskStateFromStorage = (tab = activeTab.value) => {
  const taskStorageKey = getTaskStorageKey(tab)
  const viewStateStorageKey = getViewStateStorageKey(tab)
  localStorage.removeItem(taskStorageKey)
  localStorage.removeItem(viewStateStorageKey)
}

// 恢复正在处理的任务状态
const restoreTaskState = async () => {
  const state = currentState.value
  const taskStorageKey = getTaskStorageKey(activeTab.value)
  const viewStateStorageKey = getViewStateStorageKey(activeTab.value)
  const savedTask = localStorage.getItem(taskStorageKey)
  const savedViewState = localStorage.getItem(viewStateStorageKey)
  
  // 检查是页面刷新还是功能切换
  const isPageRefresh = !sessionStorage.getItem('ai_extract_pattern_page_loaded')
  
  // 先尝试恢复视图状态（文件 / 结果 / 日志等），不依赖任务接口
  if (savedViewState) {
    try {
      const viewState = JSON.parse(savedViewState)
      const persistedFileUrl = viewState.filePreviewUrl || viewState.fileUrl
      if (persistedFileUrl) {
        state.filePreviewUrl = persistedFileUrl
        state.fileUrl = persistedFileUrl
        if (!state.file || typeof state.file === 'string' || !isFileLikeObject(state.file)) {
          state.file = persistedFileUrl
        }
      }
      // 恢复结果（包括多图结果的 output_paths 数组）
      if (viewState.result) {
        // 确保 output_paths 数组被正确恢复
        state.result = {
          ...viewState.result,
          // 确保 output_paths 是数组
          output_paths: Array.isArray(viewState.result.output_paths) 
            ? viewState.result.output_paths 
            : (viewState.result.output_path ? [viewState.result.output_path] : [])
        }
        // 如果没有 output_path 但有 output_paths，使用第一个作为 output_path
        if (!state.result.output_path && state.result.output_paths && state.result.output_paths.length > 0) {
          state.result.output_path = state.result.output_paths[0]
        }
      }
      if (Array.isArray(viewState.logs) && viewState.logs.length > 0) {
        state.logs = viewState.logs
      }
      if (typeof viewState.progress === 'number') {
        state.progress = viewState.progress
      }
      if (typeof viewState.loading === 'boolean') {
        state.loading = viewState.loading
      }
      if (viewState.taskId) {
        state.currentTaskId = viewState.taskId
      }
    } catch (e) {
      console.error('解析视图状态失败:', e)
    }
  }
  
  if (savedTask) {
    try {
      const taskInfo = JSON.parse(savedTask)
      const taskId = taskInfo.taskId
      
      // 如果没有taskId，检查是否有已完成的结果
      if (!taskId) {
        // 如果是页面刷新，清除已完成的结果
        if (isPageRefresh) {
          if (taskInfo.result) {
            clearTaskStateFromStorage(activeTab.value)
            return
          }
        } else {
          // 如果是功能切换，恢复已完成的结果（即使没有 fileUrl，只要有 result 就恢复）
          if (taskInfo.result) {
            // 确保 output_paths 数组被正确恢复
            state.result = {
              ...taskInfo.result,
              // 确保 output_paths 是数组
              output_paths: Array.isArray(taskInfo.result.output_paths) 
                ? taskInfo.result.output_paths 
                : (taskInfo.result.output_path ? [taskInfo.result.output_path] : [])
            }
            // 如果没有 output_path 但有 output_paths，使用第一个作为 output_path
            if (!state.result.output_path && state.result.output_paths && state.result.output_paths.length > 0) {
              state.result.output_path = state.result.output_paths[0]
            }
            if (taskInfo.fileUrl) {
            state.fileUrl = taskInfo.fileUrl
          state.filePreviewUrl = taskInfo.fileUrl
          if (!state.file || typeof state.file === 'string' || !isFileLikeObject(state.file)) {
            state.file = taskInfo.fileUrl
              }
          }
            state.loading = false
            state.progress = 100
            state.currentTaskId = null
            state.logs = taskInfo.logs && taskInfo.logs.length > 0 ? taskInfo.logs : ['任务已完成']
            if (!file.value && typeof viewState?.originalImagePath === 'string') {
          file.value = viewState.originalImagePath
        }
            // 保存状态以确保一致性
            nextTick(() => {
              saveTaskStateToStorage(activeTab.value)
            })
            return
          }
        }
        // 如果没有结果也没有任务ID，清除localStorage
        clearTaskStateFromStorage(activeTab.value)
        return
      }
      
      // 检查任务是否还在处理中
      const taskResponse = await api.get(`/ai/tasks/${taskId}/`)
      if (taskResponse.data.success && taskResponse.data.data) {
        const taskData = taskResponse.data.data
        
        // 恢复原图（如果有）- 优先使用 backup_path，其次使用 image_path
        // 注意：后端返回的路径已经是转换后的URL格式
        if (!state.fileUrl) {
          let imageUrl = null
          
          // 优先使用 backup_path（原图备份路径）
          if (taskData.backup_path) {
            imageUrl = taskData.backup_path
          } 
          // 其次使用 image_path（上传的原图路径）
          else if (taskData.image_path) {
            imageUrl = taskData.image_path
          }
          
          if (imageUrl) {
            // 后端已经返回了转换后的URL，直接使用
            state.fileUrl = imageUrl
            state.filePreviewUrl = imageUrl
            if (!state.file || typeof state.file === 'string' || !isFileLikeObject(state.file)) {
              state.file = imageUrl
            }
          }
        }
        
        // 如果任务已完成，恢复结果
        if (taskData.status === TaskStatus.COMPLETED) {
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
          if (taskData.output_paths && Array.isArray(taskData.output_paths)) {
            outputPaths = taskData.output_paths.map(normalizePath).filter(Boolean)
          }
          
          let outputPath = normalizePath(taskData.output_path)
          if (!outputPath && outputPaths.length > 0) {
            outputPath = outputPaths[0]
          }
          
          if (outputPath || outputPaths.length > 0) {
            state.result = {
              output_path: outputPath,
              backup_path: normalizePath(taskData.backup_path),
              output_paths: outputPaths
            }
            state.progress = 100
            state.loading = false
            state.currentTaskId = taskId
            
            // 确保原图URL被保存（使用后端路径）
            if (!state.fileUrl || state.fileUrl.startsWith('blob:')) {
              let imageUrl = null
              if (taskData.backup_path) {
                imageUrl = normalizePath(taskData.backup_path)
              } else if (taskData.image_path) {
                imageUrl = normalizePath(taskData.image_path)
              }
              if (imageUrl) {
                state.fileUrl = imageUrl
                state.filePreviewUrl = imageUrl
                if (!state.file || typeof state.file === 'string' || !isFileLikeObject(state.file)) {
                  state.file = imageUrl
                }
              }
            }
            
            state.logs = taskInfo.logs && taskInfo.logs.length > 0 ? taskInfo.logs : ['任务已完成']
            
            // 如果是页面刷新，清除已完成的结果
            if (isPageRefresh) {
              clearTaskStateFromStorage(activeTab.value)
            } else {
              // 如果是功能切换，保存完成状态
              nextTick(() => {
                saveTaskStateToStorage(activeTab.value)
              })
            }
          }
        }
        // 如果任务还在处理中，恢复状态
        else if ([TaskStatus.QUEUED, TaskStatus.PENDING, TaskStatus.PROCESSING].includes(taskData.status)) {
          state.currentTaskId = taskId
          state.loading = true
          // 恢复时只保证一个最低值，不回退已经有的进度
          const baseProgress = taskData.status === TaskStatus.PROCESSING ? 50 : 20
          if (state.progress < baseProgress) {
            state.progress = baseProgress
          }
          state.logs = taskInfo.logs && taskInfo.logs.length > 0 ? [...taskInfo.logs] : ['正在恢复任务状态...', `任务ID: ${taskId}`, `状态: ${taskData.status_display || taskData.status}`]
          
          // 恢复队列信息（如果是增强版）
          if (activeTab.value === 'enhanced' && taskData.queue_info) {
            updateQueueInfo(state, taskData)
          } else if (activeTab.value === 'enhanced' && taskInfo.queueInfo) {
            Object.assign(state.queueInfo, taskInfo.queueInfo)
          }
          
          // 立即保存恢复的处理中状态
          nextTick(() => {
            saveTaskStateToStorage(activeTab.value)
          })
          
          // 重新开始轮询
          state.cancelPolling = pollTaskStatus(taskId, {
            onUpdate: (updatedTaskData) => {
              if (activeTab.value === 'enhanced') {
                const wasQueued = state.queueInfo.inQueue
                updateQueueInfo(state, updatedTaskData)
                if (state.queueInfo.inQueue) {
                  state.progress = Math.min(state.progress, 15)
                  if (!wasQueued) {
                    state.logs.push(`任务已进入排队队列，当前排队 ${state.queueInfo.queueLength || 1} 个任务`)
                  }
                  return
                }
                if (wasQueued && !state.queueInfo.inQueue) {
                  state.logs.push('排队结束，AI 已开始处理任务...')
                  state.progress = Math.max(state.progress, 25)
                }
              }
              
              // 更新进度和日志
              if (updatedTaskData.status === TaskStatus.PROCESSING) {
                if (state.progress < 90) {
                  state.progress = Math.min(90, state.progress + 5)
                }
              }
              
              // 处理中状态变化时也要保存
              nextTick(() => {
                saveTaskStateToStorage(activeTab.value)
              })
            },
            onComplete: (completedTaskData) => {
              // 任务完成处理逻辑（与handleSubmit中的onComplete相同）
              state.progress = 100
              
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
              
              state.selectedHistoryItem = null
              
              if (outputPath || outputPaths.length > 0) {
                state.result = {
                  output_path: outputPath,
                  backup_path: normalizePath(completedTaskData.backup_path),
                  output_paths: outputPaths
                }
                state.logs.push('任务完成！')
                ElMessage.success('处理完成')
                
                // 如果还没有恢复原图，现在恢复
                if (!state.fileUrl) {
                  let imageUrl = null
                  // 后端返回的路径已经是转换后的URL，直接使用
                  if (completedTaskData.backup_path) {
                    imageUrl = completedTaskData.backup_path
                  } else if (completedTaskData.image_path) {
                    imageUrl = completedTaskData.image_path
                  }
                  if (imageUrl) {
                    state.fileUrl = imageUrl
                    state.filePreviewUrl = imageUrl
                    if (!state.file || typeof state.file === 'string' || !isFileLikeObject(state.file)) {
                      state.file = imageUrl
                    }
                  }
                }
              } else {
                state.logs.push('任务完成，但未找到输出结果')
                ElMessage.warning('任务完成，但未找到输出结果，请检查任务状态')
              }
              
              state.loading = false
              if (activeTab.value === 'enhanced') {
                resetQueueInfo(state)
              }
              
              // 如果是页面刷新，清除已完成的结果
              const isPageRefresh = !sessionStorage.getItem('ai_extract_pattern_page_loaded')
              if (isPageRefresh) {
                clearTaskStateFromStorage(activeTab.value)
              } else {
                // 如果是功能切换，保存完成状态
                nextTick(() => {
                  saveTaskStateToStorage(activeTab.value)
                })
              }
            },
            onError: (error) => {
              state.progress = 0
              state.logs.push(`处理失败: ${error.message || '未知错误'}`)
              ElMessage.error(error.message || '处理失败')
              state.loading = false
              if (activeTab.value === 'enhanced') {
                resetQueueInfo(state)
              }
              
              // 任务失败时清除状态
              clearTaskStateFromStorage(activeTab.value)
            }
          })
          
          ElMessage.info('已恢复正在处理的任务')
        } else {
          // 任务已完成或失败，尝试从localStorage恢复已完成的结果
          // 如果是页面刷新，清除已完成的结果
          if (isPageRefresh) {
            clearTaskStateFromStorage(activeTab.value)
          } else {
            // 如果是功能切换，尝试恢复已完成的结果（优先使用视图状态键）
            try {
              const savedState = localStorage.getItem(viewStateStorageKey)
              if (savedState) {
                const stateData = JSON.parse(savedState)
                // 只要有 result 就恢复（即使没有 fileUrl，多图结果也应该恢复）
                if (stateData.result) {
                  // 确保 output_paths 数组被正确恢复
                  state.result = {
                    ...stateData.result,
                    // 确保 output_paths 是数组
                    output_paths: Array.isArray(stateData.result.output_paths) 
                      ? stateData.result.output_paths 
                      : (stateData.result.output_path ? [stateData.result.output_path] : [])
                  }
                  // 如果没有 output_path 但有 output_paths，使用第一个作为 output_path
                  if (!state.result.output_path && state.result.output_paths && state.result.output_paths.length > 0) {
                    state.result.output_path = state.result.output_paths[0]
                  }
                  if (stateData.fileUrl) {
                  state.fileUrl = stateData.fileUrl
                  state.filePreviewUrl = stateData.fileUrl
                  if (!state.file || typeof state.file === 'string' || !isFileLikeObject(state.file)) {
                    state.file = stateData.fileUrl
                    }
                  }
                  state.loading = false
                  state.progress = 100
                  state.currentTaskId = stateData.taskId || null
                  state.logs = stateData.logs && stateData.logs.length > 0 ? stateData.logs : ['任务已完成']
                  // 保存状态以确保一致性
                  nextTick(() => {
                    saveTaskStateToStorage(activeTab.value)
                  })
                  return
                }
              }
            } catch (e) {
              console.error('从localStorage恢复状态失败:', e)
            }
            // 如果无法恢复，清除localStorage
            clearTaskStateFromStorage(activeTab.value)
          }
        }
      }
    } catch (error) {
      console.error('恢复任务状态失败:', error)
      // 如果是页面刷新，清除已完成的结果
      if (isPageRefresh) {
        clearTaskStateFromStorage(activeTab.value)
      } else {
        // 如果是功能切换，尝试从localStorage恢复已完成的结果
        try {
          const savedState = localStorage.getItem(viewStateStorageKey)
          if (savedState) {
            const stateData = JSON.parse(savedState)
            // 只要有 result 就恢复（即使没有 fileUrl，多图结果也应该恢复）
            if (stateData.result) {
              // 确保 output_paths 数组被正确恢复
              state.result = {
                ...stateData.result,
                // 确保 output_paths 是数组
                output_paths: Array.isArray(stateData.result.output_paths) 
                  ? stateData.result.output_paths 
                  : (stateData.result.output_path ? [stateData.result.output_path] : [])
              }
              // 如果没有 output_path 但有 output_paths，使用第一个作为 output_path
              if (!state.result.output_path && state.result.output_paths && state.result.output_paths.length > 0) {
                state.result.output_path = state.result.output_paths[0]
              }
              if (stateData.fileUrl) {
              state.fileUrl = stateData.fileUrl
              state.filePreviewUrl = stateData.fileUrl
              if (!state.file || typeof state.file === 'string' || !isFileLikeObject(state.file)) {
                state.file = stateData.fileUrl
                }
              }
              state.loading = false
              state.progress = 100
              state.currentTaskId = stateData.taskId || null
              state.logs = stateData.logs && stateData.logs.length > 0 ? stateData.logs : ['任务已完成（从缓存恢复）']
              // 保存状态以确保一致性
              nextTick(() => {
                saveTaskStateToStorage(activeTab.value)
              })
              return
            }
          }
        } catch (e) {
          console.error('从localStorage恢复状态失败:', e)
        }
        // 如果无法恢复，清除localStorage
        clearTaskStateFromStorage(activeTab.value)
      }
    }
  } else {
    // 如果没有任务ID，尝试从localStorage恢复已完成的结果（仅功能切换时）
    if (!isPageRefresh) {
      try {
        const savedState = localStorage.getItem(viewStateStorageKey)
        if (savedState) {
          const stateData = JSON.parse(savedState)
          // 只要有 result 就恢复（即使没有 fileUrl，多图结果也应该恢复）
          if (stateData.result) {
            // 确保 output_paths 数组被正确恢复
            state.result = {
              ...stateData.result,
              // 确保 output_paths 是数组
              output_paths: Array.isArray(stateData.result.output_paths) 
                ? stateData.result.output_paths 
                : (stateData.result.output_path ? [stateData.result.output_path] : [])
            }
            // 如果没有 output_path 但有 output_paths，使用第一个作为 output_path
            if (!state.result.output_path && state.result.output_paths && state.result.output_paths.length > 0) {
              state.result.output_path = state.result.output_paths[0]
            }
            if (stateData.fileUrl) {
            state.fileUrl = stateData.fileUrl
            state.filePreviewUrl = stateData.fileUrl
            if (!state.file || typeof state.file === 'string' || !isFileLikeObject(state.file)) {
              state.file = stateData.fileUrl
              }
            }
            state.loading = false
            state.progress = 100
            state.currentTaskId = stateData.taskId || null
            state.logs = stateData.logs && stateData.logs.length > 0 ? stateData.logs : ['任务已完成']
            // 保存状态以确保一致性
            nextTick(() => {
              saveTaskStateToStorage(activeTab.value)
            })
          }
        }
      } catch (e) {
        console.error('从localStorage恢复状态失败:', e)
      }
    }
  }
}

// 恢复标签页配置（使用sessionStorage，只在切换功能时保持）
const restoreTabConfig = (tab) => {
  const state = tabStates[tab] || createInitialTabState()
  const storageKey = `ai_extract_pattern_${tab}_config`
  const savedConfig = sessionStorage.getItem(storageKey)
  
  if (savedConfig) {
    try {
      const config = JSON.parse(savedConfig)
      if (config.formConfig) {
        state.formConfig = config.formConfig
      }
      if (config.selectedStyle) {
        state.selectedStyle = config.selectedStyle
      } else {
        state.selectedStyle = getDefaultStyleForTab(tab)
      }
      if (config.selectedRatio) {
        state.selectedRatio = config.selectedRatio
      } else {
        state.selectedRatio = '自动比例'
      }
      if (config.promptInput !== undefined) {
        state.promptInput = config.promptInput
      }
      if (config.isTemplateSelected !== undefined) {
        state.isTemplateSelected = config.isTemplateSelected
      }
    } catch (error) {
      console.error('恢复标签页配置失败:', error)
    }
  }
  
  // 确保 tabStates 中有该标签页的状态
  if (!tabStates[tab]) {
    tabStates[tab] = state
  }
}

// 保存标签页配置到sessionStorage（只在切换功能时保持）
const saveTabConfig = (tab) => {
  const state = tabStates[tab]
  if (state) {
    const storageKey = `ai_extract_pattern_${tab}_config`
    sessionStorage.setItem(storageKey, JSON.stringify({
      formConfig: state.formConfig || { count: 1, resolution: '4K' },
      selectedStyle: state.selectedStyle || getDefaultStyleForTab(tab),
      selectedRatio: state.selectedRatio || '自动比例',
      promptInput: state.promptInput || '',
      isTemplateSelected: state.isTemplateSelected || false
    }))
  }
}

// 定期保存定时器
let autoSaveInterval = null

// 页面加载时，如果有路由参数，使用路由参数
onMounted(() => {
  // 检查是页面刷新还是功能切换
  const isPageRefresh = !sessionStorage.getItem('ai_extract_pattern_page_loaded')
  
  if (isPageRefresh) {
    // 首次加载或刷新页面，设置标记
    sessionStorage.setItem('ai_extract_pattern_page_loaded', 'true')
    
    // 刷新时：清除配置（配置只在切换功能时保持）
    Object.keys(tabStates).forEach(tab => {
      sessionStorage.removeItem(`ai_extract_pattern_${tab}_config`)
    })
    
    // 清除已完成的任务状态（但保留处理中的任务）
    Object.keys(tabStates).forEach(tab => {
      const viewStateKey = getViewStateStorageKey(tab)
      const savedTask = localStorage.getItem(viewStateKey)
      if (savedTask) {
        try {
          const taskInfo = JSON.parse(savedTask)
          // 如果没有任务ID或任务已完成，清除状态
          if (!taskInfo.taskId || (!taskInfo.loading && taskInfo.result)) {
            clearTaskStateFromStorage(tab)
          }
        } catch (e) {
          console.error(`[onMounted] 解析 ${tab} 标签页状态失败:`, e)
        }
      }
    })
  } else {
    // 不是刷新，可能是从其他页面切换回来，恢复配置
    restoreTabConfig('basic')
    restoreTabConfig('premium')
    restoreTabConfig('advanced')
    restoreTabConfig('enhanced')
    restoreTabConfig('comprehensive')
  }
  
  if (route.query.tab && ['basic', 'premium', 'advanced', 'enhanced', 'comprehensive'].includes(route.query.tab)) {
    activeTab.value = route.query.tab
  }
  
  // 从后端获取所有模板名称列表
  Promise.all([
    fetchTemplateNames('extract_basic'),
    fetchTemplateNames('extract_premium'),
    fetchTemplateNames('extract_enhanced'),
    fetchTemplateNames('extract_advanced'),
    fetchTemplateNames('extract_comprehensive')  // 多模态提取的模板
  ]).then(() => {
  // 如果配置还没有恢复，现在恢复当前标签页的配置
  if (!isPageRefresh) {
    restoreTabConfig(activeTab.value)
  }
  
  fetchHistory()
  // 恢复任务状态（如果有处理中的任务，会恢复；如果是已完成的结果且不是刷新，也会恢复）
  restoreTaskState()
  })
  
  // 定期保存状态（每30秒保存一次，作为备份）
  autoSaveInterval = setInterval(() => {
    Object.keys(tabStates).forEach(tab => {
      const state = tabStates[tab]
      if (state && (state.currentTaskId || state.result || state.fileUrl)) {
        saveTaskStateToStorage(tab)
      }
    })
  }, 30000) // 30秒
})

// 组件激活时（从其他页面返回时）恢复任务状态
onActivated(() => {
  // 先保存当前标签页的状态（防止切换页面时丢失）
  saveTaskStateToStorage(activeTab.value)
  // 恢复配置（切换功能时保持）
  restoreTabConfig(activeTab.value)
  // 然后恢复状态
  restoreTaskState()
})

// 组件卸载前保存状态
onBeforeUnmount(() => {
  // 清除定时器
  if (saveStateTimer) {
    clearTimeout(saveStateTimer)
    saveStateTimer = null
  }
  // 保存所有标签页的状态
  Object.keys(tabStates).forEach(tab => {
    const state = tabStates[tab]
    if (state && (state.currentTaskId || state.result || state.fileUrl)) {
      saveTaskStateToStorage(tab)
    }
  })
  
  // 验证保存是否成功
  Object.keys(tabStates).forEach(tab => {
    const viewStateKey = getViewStateStorageKey(tab)
    const saved = localStorage.getItem(viewStateKey)
  })
})

// 处理标签页切换
const handleTabChange = (tabName) => {
  // 保存旧标签页的状态（只有在有实际内容时才保存）
  const oldTab = activeTab.value
  if (oldTab && tabStates[oldTab]) {
    const oldState = tabStates[oldTab]
    // 只有在有任务ID、结果或原图时才保存
    if (oldState.currentTaskId || oldState.result || oldState.fileUrl) {
      saveTaskStateToStorage(oldTab)
    }
  }
  
  activeTab.value = tabName
  // 更新路由参数，但不刷新页面
  router.replace({
    query: { ...route.query, tab: tabName }
  })
  // 切换标签页时不重置状态，保留每个标签页的独立状态
  // 只重新获取历史记录
  fetchHistory()
  // 恢复当前标签页的任务状态（如果有）
  restoreTaskState()
}

// 获取当前版本的积分消耗标签
const getCurrentCostTag = () => {
  switch (activeTab.value) {
    case 'basic':
      return `消耗: ${form.count === 1 ? '3' : '5'}积分`
    case 'premium':
      return `消耗: ${getCountCost(form.count)}积分`
    case 'enhanced':
      return '消耗: 10积分'
    case 'advanced':
      return `消耗: ${getCountCost(form.count)}积分`
    case 'comprehensive':
      return '消耗: 15积分'
    default:
      return '消耗: 3-5积分'
  }
}

// 获取当前版本的提示信息
const getCurrentTooltip = () => {
  switch (activeTab.value) {
    case 'basic':
      return '标准版提取，适合处理简单的图案提取任务，如印花图案、简单线条等'
    case 'premium':
      return '进阶版提取，适合处理复杂的图案提取任务，如多层纹理和精细细节等'
    case 'enhanced':
      return '增强版提取使用RunningHub工作流，适合复杂图案和高精度修复'
    case 'advanced':
      return '进阶Pro提取，使用Gemini原生格式，支持1K/2K/4K分辨率，适合高质量图案提取'
    case 'comprehensive':
      return '多模态提取提取，同时使用四种方式处理，一次生成4张图片，方便对比不同版本的效果'
    default:
      return '标准版提取，适合处理简单的图案提取任务'
  }
}

// 存储从后端获取的模板名称列表
const templateNames = ref({
  extract_basic: [],
  extract_premium: [],
  extract_enhanced: [],
  extract_advanced: [],
  extract_comprehensive: [],  // 多模态提取的模板
  seamless: []
})

// 从后端获取模板名称列表
const fetchTemplateNames = async (templateType) => {
  try {
    const response = await api.get('/ai/prompt-templates/', {
      params: { type: templateType }
    })
    if (response.data?.success && response.data?.data?.template_names) {
      // 将模板名称数组转换为对象，用于下拉选择（key 和 value 都是模板名称）
      const namesObj = {}
      response.data.data.template_names.forEach(name => {
        namesObj[name] = name
      })
      templateNames.value[templateType] = namesObj
      return namesObj
    }
    return {}
  } catch (error) {
    console.error(`获取模板列表失败 (${templateType}):`, error)
    return {}
  }
}

// 获取当前版本的风格选项（从后端获取的模板名称列表）
const getCurrentStyles = () => {
  switch (activeTab.value) {
    case 'basic':
      return templateNames.value.extract_basic || {}
    case 'premium':
      return templateNames.value.extract_premium || {}
    case 'enhanced':
      return templateNames.value.extract_enhanced || {}
    case 'advanced':
      return templateNames.value.extract_advanced || {}
    case 'comprehensive':
      return templateNames.value.extract_comprehensive || {}  // 多模态提取使用专门的模板
    default:
      return templateNames.value.extract_basic || {}
  }
}

// 获取当前版本的比例选项
const getCurrentRatios = () => {
  if (activeTab.value === 'advanced') {
    // 进阶Pro版使用特殊的比例预设
    return ADVANCED_RATIO_PRESETS.map(item => item.label)
  }
  if (activeTab.value === 'comprehensive') {
    // 多模态提取使用普通比例选项
    return OUTPUT_RATIO_OPTIONS
  }
  // 标准版和进阶版使用普通比例选项
  return OUTPUT_RATIO_OPTIONS
}

// 多模态提取：统一展示为“多模态1/2/3/4”
const getComprehensiveVersionLabel = (index) => `多模态${index + 1}`

// 进阶版Pro比例选项（用于展示和宽高比映射）
const ADVANCED_RATIO_PRESETS = [
  { label: '自动比例', ratio: null, ratioOption: '自动比例' },
  { label: '方形 1:1 常用', ratio: '1:1', ratioOption: '正方图【1:1】' },
  { label: '横版 16:9 影院', ratio: '16:9', ratioOption: '横版16:9【16:9】' },
  { label: '竖版 9:16 竖屏', ratio: '9:16', ratioOption: '竖版9:16【9:16】' },
  { label: '横版 4:3 标准', ratio: '4:3', ratioOption: '横版4:3【4:3】' },
  { label: '竖版 3:4 经典', ratio: '3:4', ratioOption: '竖版3:4【3:4】' },
  { label: '横版 3:2 经典', ratio: '3:2', ratioOption: '横着图【3:2】' },
  { label: '竖版 2:3 经典', ratio: '2:3', ratioOption: '竖着图【2:3】' },
  { label: '影院 21:9 超宽屏', ratio: '21:9', ratioOption: '影院21:9【21:9】' },
  { label: '横版 5:4 传统', ratio: '5:4', ratioOption: '横版5:4【5:4】' },
  { label: '竖版 4:5 经典', ratio: '4:5', ratioOption: '竖版4:5【4:5】' }
]

const findRatioPreset = (label) => ADVANCED_RATIO_PRESETS.find(item => item.label === label)

const getEffectiveRatioLabel = () => {
  if (activeTab.value !== 'advanced') {
    return selectedRatio.value
  }
  if (selectedRatio.value === '自动比例') {
    return autoDetectedRatioLabel.value || '自动比例'
  }
  return selectedRatio.value
}

const getSelectedAspectRatio = () => {
  if (activeTab.value !== 'advanced') {
    return null
  }
  const matched = findRatioPreset(getEffectiveRatioLabel())
  return matched?.ratio || null
}

const getEffectiveRatioPreset = () => {
  if (activeTab.value !== 'advanced') {
    return null
  }
  return findRatioPreset(getEffectiveRatioLabel())
}

const defaultProcessingMessage = '正在处理中...'
const defaultProcessingSubMessage = '请耐心等待，处理时间约10-30秒'

const processingMessage = computed(() => {
  if (!isEnhancedTab.value) {
    return defaultProcessingMessage
  }
  return currentState.value.queueInfo?.inQueue ? '排队中，请稍候...' : defaultProcessingMessage
})

const processingSubMessage = computed(() => {
  if (!isEnhancedTab.value) {
    return defaultProcessingSubMessage
  }
  const info = currentState.value.queueInfo
  if (info?.inQueue) {
    const ahead = Math.max((info.position || 1) - 1, 0)
    return ahead > 0 ? `前面还有 ${ahead} 个任务，系统会自动开始处理` : '即将开始处理，请不要关闭页面'
  }
  return '请耐心等待，处理时间约30-60秒'
})

const enhancedQueueAlertLines = computed(() => {
  if (!isEnhancedTab.value) {
    return []
  }
  const info = currentState.value.queueInfo
  if (!info?.inQueue) {
    return []
  }
  const lines = []
  if (info.queueLength > 0) {
    lines.push(`当前排队人数：${info.queueLength}`)
  }
  lines.push(`您排在第 ${info.position || 1} 位，请稍候`)
  return lines
})

const showEnhancedQueueAlert = computed(() => enhancedQueueAlertLines.value.length > 0)

const parseRatioValue = (ratioStr) => {
  if (!ratioStr || !ratioStr.includes(':')) return null
  const [w, h] = ratioStr.split(':').map(Number)
  if (!w || !h) return null
  return w / h
}

const detectClosestRatioLabel = (width, height) => {
  if (!width || !height) return ''
  const actual = width / height
  let bestPreset = null
  let minDiff = Number.POSITIVE_INFINITY
  ADVANCED_RATIO_PRESETS.forEach(preset => {
    if (!preset.ratio) return
    const value = parseRatioValue(preset.ratio)
    if (!value) return
    const diff = Math.abs(value - actual)
    if (diff < minDiff) {
      minDiff = diff
      bestPreset = preset
    }
  })
  return bestPreset?.label || ''
}

const updateAutoDetectedRatio = () => {
  if (activeTab.value !== 'advanced' || selectedRatio.value !== '自动比例') {
    autoDetectedRatioLabel.value = ''
    return
  }

  if (imageWidth.value && imageHeight.value) {
    autoDetectedRatioLabel.value = detectClosestRatioLabel(imageWidth.value, imageHeight.value)
  } else {
    autoDetectedRatioLabel.value = ''
  }
}

// 根据分辨率和数量计算积分消耗
const getCountCost = (count) => {
  if (activeTab.value === 'premium') {
    const premiumCosts = {
      1: 3,
      2: 5,
      4: 10
    }
    return premiumCosts[count] || 3
  } else if (activeTab.value === 'advanced') {
    // 进阶Pro：1K / 2K 与 4K 使用不同的积分档位
    const is4K = form.resolution === '4K'
    if (is4K) {
      // 4K 分辨率：1张 10积分，2张 18积分，4张 30积分
      const advanced4KCosts = {
        1: 10,
        2: 18,
        4: 30
      }
      return advanced4KCosts[count] || 10
    } else {
      // 1K / 2K 分辨率：1张 7积分，2张 12积分，4张 20积分
    const advancedCosts = {
      1: 7,
      2: 12,
      4: 20
    }
    return advancedCosts[count] || 7
    }
  }
  return 3
}

// 获取最终分辨率显示（仅进阶Pro版）
const getFinalResolution = () => {
  if (activeTab.value !== 'advanced') {
    return ''
  }
  
  const resolutionMap = {
    '1:1': {
      '1K': '1024×1024',
      '2K': '2048×2048', 
      '4K': '4096×4096'
    },
    '16:9': {
      '1K': '1376×768',
      '2K': '2752×1536',
      '4K': '5504×3072'
    },
    '9:16': {
      '1K': '768×1376',
      '2K': '1536×2752',
      '4K': '3072×5504'
    },
    '4:3': {
      '1K': '1200×896',
      '2K': '2400×1792',
      '4K': '4800×3584'
    },
    '3:4': {
      '1K': '896×1200',
      '2K': '1792×2400',
      '4K': '3584×4800'
    },
    '21:9': {
      '1K': '1584×672',
      '2K': '3168×1344',
      '4K': '6336×2688'
    }
  }
  
  const preset = getEffectiveRatioPreset()
  const ratioValue = preset?.ratio
  if (!ratioValue) {
    return `${form.resolution}（自动匹配原图比例）`
  }
  
  const finalResolution = resolutionMap[ratioValue]?.[form.resolution]
  if (finalResolution) {
    return `${preset.label} · ${finalResolution}`
  }
  return `${preset.label} · ${form.resolution}`
}

// 文件相关变量 - 使用计算属性从当前标签页状态获取
const currentFile = computed({
  get: () => currentState.value.file,
  set: (val) => { currentState.value.file = val }
})

const currentFileUrl = computed({
  get: () => currentState.value.fileUrl,
  set: (val) => { currentState.value.fileUrl = val }
})

const currentImageWidth = computed({
  get: () => currentState.value.imageWidth,
  set: (val) => { currentState.value.imageWidth = val }
})

const currentImageHeight = computed({
  get: () => currentState.value.imageHeight,
  set: (val) => { currentState.value.imageHeight = val }
})

// 为了兼容性，保留 file 和 fileUrl 的引用（指向当前标签页的状态）
const file = computed({
  get: () => currentState.value.file,
  set: (val) => { currentState.value.file = val }
})

const fileUrl = computed({
  get: () => currentState.value.fileUrl,
  set: (val) => { currentState.value.fileUrl = val }
})

// 监听文件变化获取图片尺寸
watch(() => currentState.value.file, (newFile) => {
  if (!newFile) {
    currentState.value.imageWidth = 0
    currentState.value.imageHeight = 0
    if (activeTab.value === 'advanced') {
      autoDetectedRatioLabel.value = ''
      selectedRatio.value = '自动比例'
    }
    return
  }

    const img = new Image()
  // File/Blob -> 使用 createObjectURL，字符串 URL -> 直接使用
  if (typeof newFile === 'string') {
    img.src = newFile
  } else {
    img.src = URL.createObjectURL(newFile)
  }

    img.onload = () => {
      currentState.value.imageWidth = img.width
      currentState.value.imageHeight = img.height
      if (activeTab.value === 'advanced') {
        updateAutoDetectedRatio()
      }
    if (typeof newFile !== 'string') {
      URL.revokeObjectURL(img.src)
    }
  }
})

const historyLoading = ref(false)
const historyItems = ref([])
const showHistoryDrawer = ref(false)

const getDefaultStyleForTab = (tab) => {
  switch (tab) {
    case 'basic':
      return '默认描述词通用（还原度极高）'
    case 'premium':
      return '默认描述词（还原度极高）'
    case 'enhanced':
      return '默认描述词（增强版）'
    case 'advanced':
      return '默认描述词（还原度极高）'
    case 'comprehensive':
      return '默认描述词（多模态提取）'  // 多模态提取的默认模板
    default:
      return '默认描述词通用（还原度极高）'
  }
}

// 表单参数 - 使用 reactive 对象，但值从当前标签页状态获取和设置
const form = reactive({
  get count() {
    const state = currentState.value
    if (!state.formConfig) {
      state.formConfig = { count: 1, resolution: '4K' }
    }
    return state.formConfig.count
  },
  set count(val) {
    const state = currentState.value
    if (!state.formConfig) {
      state.formConfig = { count: 1, resolution: '4K' }
    }
    state.formConfig.count = val
    saveTabConfig(activeTab.value)
  },
  get resolution() {
    const state = currentState.value
    if (!state.formConfig) {
      state.formConfig = { count: 1, resolution: '4K' }
    }
    return state.formConfig.resolution
  },
  set resolution(val) {
    const state = currentState.value
    if (!state.formConfig) {
      state.formConfig = { count: 1, resolution: '4K' }
    }
    state.formConfig.resolution = val
    saveTabConfig(activeTab.value)
  }
})

// 选择的模板和比例 - 使用计算属性从当前标签页状态获取
const selectedStyle = computed({
  get: () => {
    const state = currentState.value
    if (!state.selectedStyle) {
      state.selectedStyle = getDefaultStyleForTab(activeTab.value)
    }
    return state.selectedStyle
  },
  set: (val) => {
    currentState.value.selectedStyle = val
  }
})

const selectedRatio = computed({
  get: () => {
    const state = currentState.value
    if (!state.selectedRatio) {
      state.selectedRatio = '自动比例'
    }
    return state.selectedRatio
  },
  set: (val) => {
    currentState.value.selectedRatio = val
  }
})

const autoDetectedRatioLabel = computed({
  get: () => {
    return currentState.value.autoDetectedRatioLabel || ''
  },
  set: (val) => {
    currentState.value.autoDetectedRatioLabel = val
  }
})

// 模板选择状态
const isTemplateSelected = computed({
  get: () => {
    return currentState.value.isTemplateSelected || false
  },
  set: (val) => {
    currentState.value.isTemplateSelected = val
  }
})

const promptInput = computed({
  get: () => {
    return currentState.value.promptInput || ''
  },
  set: (val) => {
    currentState.value.promptInput = val || ''
  }
})

// 监听标签页切换，保存和恢复对应标签页的参数配置
watch(activeTab, (newTab, oldTab) => {
  // 保存旧标签页的参数配置和任务状态
  if (oldTab) {
    saveTabConfig(oldTab)
    // 保存旧标签页的任务状态（只有在有实际内容时才保存）
    if (tabStates[oldTab]) {
      const oldState = tabStates[oldTab]
      // 只有在有任务ID、结果或原图时才保存
      if (oldState.currentTaskId || oldState.result || oldState.fileUrl) {
        saveTaskStateToStorage(oldTab)
      }
    }
  }
  
  // 恢复新标签页的参数配置
  restoreTabConfig(newTab)
}, { immediate: false })

// 监听关键状态变化，自动保存（带防抖）
let saveStateTimer = null

// 监听当前标签页的关键状态变化
watch(() => {
  const state = currentState.value
  return {
    taskId: state.currentTaskId,
    fileUrl: state.fileUrl,
    result: state.result,
    loading: state.loading,
    progress: state.progress
  }
}, () => {
  // 减少防抖时间，确保处理中状态能及时保存
  if (saveStateTimer) {
    clearTimeout(saveStateTimer)
  }
  saveStateTimer = setTimeout(() => {
    const state = currentState.value
    if (state && (state.currentTaskId || state.result || state.fileUrl)) {
      saveTaskStateToStorage(activeTab.value)
    }
  }, 200)
}, { deep: true })

const handlePromptInputChange = (value) => {
  promptInput.value = value || ''
  if (promptInput.value.trim()) {
    isTemplateSelected.value = false
  }
  // 保存配置到localStorage
  saveTabConfig(activeTab.value)
}

// 处理风格选择更新
const handleSelectedStyleUpdate = (value) => {
  selectedStyle.value = value
  // 保存配置到localStorage
  saveTabConfig(activeTab.value)
}

// 处理比例选择更新
const handleSelectedRatioUpdate = (value) => {
  selectedRatio.value = value
  if (activeTab.value === 'advanced' && value !== '自动比例') {
    autoDetectedRatioLabel.value = ''
  } else if (activeTab.value === 'advanced' && value === '自动比例') {
    updateAutoDetectedRatio()
  }
  // 保存配置到localStorage
  saveTabConfig(activeTab.value)
}

// form 已经是 reactive，不需要额外的 watch

// 处理风格选择变化
const handleStyleChange = (style) => {
  const styles = getCurrentStyles()
  if (style && styles[style]) {
    isTemplateSelected.value = true
    // 选择模板时，清空自定义提示词输入框（因为会使用模板名称）
      promptInput.value = ''
  }
}

// 处理比例选择变化
const handleRatioChange = () => {
  if (activeTab.value === 'advanced' && selectedRatio.value === '自动比例') {
    updateAutoDetectedRatio()
  }
}

const userStore = useUserStore()

// 文件上传处理
const handleFileChange = async (uploadFile) => {
  const state = currentState.value
  
  // 情况 1：真正的新上传文件（File / Blob）→ 视为新任务，清理旧状态
  if (uploadFile && typeof uploadFile !== 'string') {
    revokeTempObjectUrl(state)
    
    state.result = null
    state.loading = false
    state.logs = []
    state.progress = 0
    state.currentTaskId = null
    state.filePreviewUrl = ''
    
    if (state.cancelPolling) {
      state.cancelPolling()
      state.cancelPolling = null
    }
    
    // 上传新图片时清除之前保存的任务状态
    clearTaskStateFromStorage(activeTab.value)
    
    state.file = uploadFile
    const objectUrl = URL.createObjectURL(uploadFile)
    state.fileUrl = objectUrl
    state.tempObjectUrl = objectUrl
    preparePersistentPreview(uploadFile, state)
  }
  // 情况 2：字符串 URL（从缓存 / 后端恢复）→ 只更新展示，不清理任务
  else if (typeof uploadFile === 'string') {
    state.file = uploadFile
    state.fileUrl = uploadFile
    state.filePreviewUrl = uploadFile
  }
  // 情况 3：清空文件
  else {
    revokeTempObjectUrl(state)
    state.file = null
    state.fileUrl = ''
    state.filePreviewUrl = ''
    state.imageWidth = 0
    state.imageHeight = 0
  }
}

// 获取当前版本的API端点
const getCurrentApiEndpoint = (tab = activeTab.value) => {
  switch (tab) {
    case 'basic':
      return '/ai/extract-basic/'
    case 'premium':
      return '/ai/extract-premium/'
    case 'enhanced':
      return '/ai/extract-enhanced/'
    case 'advanced':
      return '/ai/extract-advanced/'
    case 'comprehensive':
      return '/ai/extract-comprehensive/'
    default:
      return '/ai/extract-basic/'
  }
}

// 获取当前版本的历史记录API端点
const getCurrentHistoryEndpoint = (tab = activeTab.value) => {
  switch (tab) {
    case 'basic':
      return '/ai/extract-basic/history/'
    case 'premium':
      return '/ai/extract-premium/history/'
    case 'enhanced':
      return '/ai/extract-enhanced/history/'
    case 'advanced':
      return '/ai/extract-advanced/history/'
    case 'comprehensive':
      return '/ai/extract-comprehensive/history/'
    default:
      return '/ai/extract-basic/history/'
  }
}

// 获取当前版本的积分同步功能标识
const getCurrentScoreFeature = (tab = activeTab.value) => {
  switch (tab) {
    case 'basic':
      return 'EXTRACT'
    case 'premium':
      return 'PREMIUM_EXTRACT'
    case 'enhanced':
      return 'WORKFLOW_EXTRACT'
    case 'advanced':
      return 'ADVANCED_EXTRACT'
    case 'comprehensive':
      return 'MULTI_MODAL_EXTRACT'
    default:
      return 'EXTRACT'
  }
}

// URL 处理函数
const getDefaultBaseUrl = () => {
  const baseUrl = import.meta.env.VITE_API_BASE_URL
  if (baseUrl) {
    return baseUrl
  }
  if (window.location.origin) {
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
    return `${window.location.protocol}${normalized}`
  }
  if (normalized.startsWith('/')) {
    return normalized
  }
  return `/${normalized.replace(/^\/+/, '')}`
}

const resolveDownloadUrl = (url) => {
  if (!url) return ''
  const baseUrl = getDefaultBaseUrl()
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

// 提交处理
const handleSubmit = async () => {
  const state = currentState.value
  const submissionTab = activeTab.value
  const isEnhancedSubmission = submissionTab === 'enhanced'

  if (!state.file) {
    ElMessage.warning('请先上传图片')
    return
  }
  
  // 优先使用上传区的 File 对象，只有当是字符串路径时才从 URL 获取
  let fileToUpload = state.file
  let isFileFromUrl = false // 标记文件是否从 URL 获取
  
  // 如果 state.file 是 File/Blob 对象，直接使用（用户上传的文件）
  if (isFileLikeObject(state.file)) {
    // 直接使用上传区的文件对象，不需要从 URL 获取
    fileToUpload = state.file
  }
  // 如果 state.file 是字符串（从恢复状态来的），尝试从该路径获取文件对象
  else if (typeof state.file === 'string') {
    try {
      const filePath = typeof state.file === 'string' ? state.file : ''
      if (!filePath) {
        ElMessage.warning('文件路径为空，请重新上传图片')
        return
      }
      
      // 使用 normalizePath 和 resolveDownloadUrl 构建完整的URL（与显示逻辑一致）
      const normalized = normalizePath(filePath)
      let fileUrl = resolveDownloadUrl(normalized)
      
      // 如果 resolveDownloadUrl 返回空或无效，尝试直接构建URL
      if (!fileUrl || (!fileUrl.startsWith('http://') && !fileUrl.startsWith('https://'))) {
        if (filePath.startsWith('http://') || filePath.startsWith('https://')) {
          fileUrl = filePath
        } else {
          const baseUrl = import.meta.env.VITE_API_BASE_URL || window.location.origin
          fileUrl = filePath.startsWith('/') ? `${baseUrl}${filePath}` : `${baseUrl}/${filePath}`
        }
      }
      
      // 如果是 blob 或 data URL，无法重新获取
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
            console.warn('文件不存在（404），原始路径:', filePath, '解析后的URL:', fileUrl)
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
            console.warn('文件不存在（404），原始路径:', filePath, '解析后的URL:', fileUrl)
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
  } else {
    // 既不是 File 对象也不是字符串，无法处理
    ElMessage.warning('文件格式不正确，请重新上传图片')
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
  state.selectedHistoryItem = null
  if (isEnhancedSubmission) {
    resetQueueInfo(state)
  }
  
  // 开始新任务，清除之前的结果
  state.result = null
  state.loading = true
  state.logs = ['开始上传图片...']
  state.progress = 5
  
  // 取消之前的轮询
  if (state.cancelPolling) {
    state.cancelPolling()
    state.cancelPolling = null
  }
  
  // 清除之前保存的任务状态（开始新任务时）
  clearTaskStateFromStorage(activeTab.value)
  
  const formData = new FormData()
  formData.append('image_file', fileToUpload)
  
  // 传递模板名称或自定义提示词：优先用户输入，其次模板名称
  if (promptInput.value && promptInput.value.trim()) {
    formData.append('prompt', promptInput.value.trim())
  } else if (isTemplateSelected.value && selectedStyle.value) {
    // 使用模板名称，后端会处理比例标签
    formData.append('template_name', selectedStyle.value)
  }
  
  // 处理比例选项
  if (activeTab.value === 'advanced') {
    // 进阶Pro版使用特殊的比例处理
    const ratioPreset = getEffectiveRatioPreset()
    if (
      ratioPreset &&
      ratioPreset.ratioOption &&
      ratioPreset.ratioOption !== '自动比例' &&
      !formData.has('ratio_option')
    ) {
      formData.append('ratio_option', ratioPreset.ratioOption)
    }
    // 添加分辨率和宽高比参数
    formData.append('resolution', form.resolution)
    const aspectRatio = ratioPreset?.ratio || '1:1'
    formData.append('aspect_ratio', aspectRatio)
  } else if (activeTab.value === 'comprehensive') {
    // 多模态提取使用普通比例选项
    if (selectedRatio.value && selectedRatio.value !== '自动比例' && !formData.has('ratio_option')) {
      formData.append('ratio_option', selectedRatio.value)
    }
    // 多模态提取不传递count（固定4张）
  } else {
    // 标准版和进阶版使用普通比例选项
    if (selectedRatio.value && selectedRatio.value !== '自动比例' && !formData.has('ratio_option')) {
      formData.append('ratio_option', selectedRatio.value)
    }
  }
  
  if (submissionTab !== 'enhanced' && submissionTab !== 'comprehensive') {
    formData.append('count', form.count)
  }
  
  try {
    state.logs.push('正在上传图片并创建任务...')
    state.progress = 15
    
    const apiEndpoint = getCurrentApiEndpoint(submissionTab)
    // 如果文件是从 URL 获取的，设置 withCredentials: false 避免携带过大的 cookies 导致 431 错误
    const requestConfig = {
      headers: {
        'Content-Type': 'multipart/form-data'
      }
    }
    if (isFileFromUrl) {
      requestConfig.withCredentials = false
    }
    const response = await api.post(apiEndpoint, formData, requestConfig)
    
    if (response.data.success && response.data.data.task_id) {
      const taskId = response.data.data.task_id
      state.currentTaskId = taskId
      
      // 立即保存任务状态（包括处理中状态）
      nextTick(() => {
        saveTaskStateToStorage(activeTab.value)
      })
      
      // 立即更新积分显示（如果后端返回了remaining_score）
      if (response.data.data.remaining_score !== undefined) {
        if (userStore.user) {
          userStore.user.count = response.data.data.remaining_score
        }
      }
      emitScoreChanged({ feature: getCurrentScoreFeature(submissionTab) })
      
      if (isEnhancedSubmission) {
        updateQueueInfo(state, response.data.data)
        if (state.queueInfo.inQueue) {
          state.logs.push(`任务已加入队列，当前排队 ${state.queueInfo.queueLength || 1} 个任务`)
          state.progress = Math.max(state.progress, 10)
        } else {
          state.logs.push('任务已创建，正在处理中...')
          state.progress = 20
        }
      } else {
        state.logs.push('任务已创建，正在处理中...')
        state.progress = 20
      }
      
      // 开始轮询任务状态
      state.cancelPolling = pollTaskStatus(taskId, {
        onUpdate: (taskData) => {
          if (isEnhancedSubmission) {
            const wasQueued = state.queueInfo.inQueue
            updateQueueInfo(state, taskData)
            if (state.queueInfo.inQueue) {
              state.progress = Math.min(state.progress, 15)
              if (!wasQueued) {
                state.logs.push(`任务已进入排队队列，当前排队 ${state.queueInfo.queueLength || 1} 个任务`)
              }
              // 处理中状态也要保存
              nextTick(() => {
                saveTaskStateToStorage(activeTab.value)
              })
              return
            }
            if (wasQueued && !state.queueInfo.inQueue) {
              state.logs.push('排队结束，AI 已开始处理任务...')
              state.progress = Math.max(state.progress, 25)
            }
          }

          // 更新进度和日志
          if (taskData.status === TaskStatus.PROCESSING) {
            // 处理中，模拟进度（20-90%）
            if (state.progress < 90) {
              state.progress = Math.min(90, state.progress + 5)
            }
          }
          
          // 更新日志
          if (taskData.logs && taskData.logs.length > 0) {
            const newLogs = taskData.logs.slice(state.logs.length)
            newLogs.forEach(log => {
              if (typeof log === 'string') {
                state.logs.push(log)
              }
            })
          } else {
            // 根据状态显示日志
            if (taskData.status === TaskStatus.PROCESSING && state.logs.length < 3) {
              state.logs.push('图片上传完成，正在创建AI任务...')
            }
          }
          
          // 处理中状态变化时也要保存
          nextTick(() => {
            saveTaskStateToStorage(activeTab.value)
          })
        },
        onComplete: (taskData) => {
          // 任务完成
          state.progress = 100
          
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
          state.selectedHistoryItem = null
          
          state.result = {
            output_path: outputPath,
            backup_path: normalizePath(taskData.backup_path),
            output_paths: outputPaths
          }
          
          // 确保原图URL被保存（使用后端路径，不是blob URL）
          let imageUrl = null
          if (taskData.backup_path) {
            imageUrl = normalizePath(taskData.backup_path)
          } else if (taskData.image_path) {
            imageUrl = normalizePath(taskData.image_path)
          }
          if (imageUrl) {
            // 更新为后端路径（替换blob URL）
            state.fileUrl = imageUrl
            state.filePreviewUrl = imageUrl
            if (!state.file || typeof state.file === 'string' || !isFileLikeObject(state.file)) {
              state.file = imageUrl
            }
          }
          
          if (outputPath || (taskData.output_paths && taskData.output_paths.length > 0)) {
            if (form.count > 1 && state.result.output_paths && state.result.output_paths.length > 1) {
              state.logs.push(`处理成功，已生成${state.result.output_paths.length}张图像`)
            } else {
              state.logs.push('处理成功，已获取结果')
            }
            ElMessage.success('处理完成')
          } else {
            state.logs.push('任务完成，但未找到输出结果')
            ElMessage.warning('任务完成，但未找到输出结果，请检查任务状态')
          }
          
          state.loading = false
          if (isEnhancedSubmission) {
            resetQueueInfo(state)
          }
          
          // 如果是页面刷新，清除已完成的结果
          const isPageRefresh = !sessionStorage.getItem('ai_extract_pattern_page_loaded')
          if (isPageRefresh) {
            clearTaskStateFromStorage(activeTab.value)
          } else {
            // 如果是功能切换，保存完成状态
            nextTick(() => {
              saveTaskStateToStorage(activeTab.value)
            })
          }
          
          // 刷新历史记录
          fetchHistory()
          
          // 清除轮询
          state.cancelPolling = null
        },
        onError: (error) => {
          // 任务失败
          state.progress = 0
          state.logs.push(`处理失败: ${error.message || '未知错误'}`)
          ElMessage.error(error.message || '处理失败')
          state.loading = false
          if (isEnhancedSubmission) {
            resetQueueInfo(state)
          }
          
          // 任务失败时清除状态
          clearTaskStateFromStorage(activeTab.value)
          state.cancelPolling = null
        }
      })
    } else {
      // 创建任务失败
      state.logs.push(`处理失败: ${response.data.message || '未知错误'}`)
      ElMessage.error(response.data.message || '处理失败')
      state.loading = false
    }
  } catch (error) {
    state.logs.push(`处理出错: ${error.message || '请求异常'}`)
    ElMessage.error('处理失败，请重试')
    console.error('处理失败:', error)
    state.loading = false
    if (isEnhancedSubmission) {
      resetQueueInfo(state)
    }
  }
}

// 重置表单
const resetForm = () => {
  // 取消当前标签页的轮询
  const state = currentState.value
  if (state.cancelPolling) {
    state.cancelPolling()
    state.cancelPolling = null
  }
  
  // 清除文件
  revokeTempObjectUrl(state)
  state.file = null
  state.fileUrl = ''
  state.filePreviewUrl = ''
  state.imageWidth = 0
  state.imageHeight = 0
  
  // 重置其他状态
  state.loading = false
  state.result = null
  state.logs = []
  state.progress = 0
  state.currentTaskId = null
  state.selectedHistoryItem = null
  resetQueueInfo(state)
  
  // 清除保存的状态（用户主动重置）
  clearTaskStateFromStorage(activeTab.value)
  
  selectedRatio.value = '自动比例'
  autoDetectedRatioLabel.value = ''
  if (activeTab.value === 'advanced') {
    form.resolution = '4K'
  }
  // 重置提示词相关
  promptInput.value = ''
  isTemplateSelected.value = false
}

// 下载结果
// index: 可选参数，指定下载第几张图片（从0开始）。如果不提供，则下载所有图片（向后兼容）
const handleDownloadResult = async (index = null) => {
  const state = currentState.value

  if (!state.result) {
    ElMessage.warning('没有可下载的结果')
    return
  }
  
  // 收集所有可用的路径
  const paths = []
  
  // 优先使用 output_paths（多图）
  if (state.result.output_paths && Array.isArray(state.result.output_paths) && state.result.output_paths.length > 0) {
    paths.push(...state.result.output_paths.filter(p => p))
  }
  // 其次使用 output_path（单图）
  else if (state.result.output_path) {
    paths.push(state.result.output_path)
  }
  
  // 如果还是没有路径，尝试从任务数据中获取
  if (paths.length === 0 && state.currentTaskId) {
    try {
      const taskResponse = await api.get(`/ai/tasks/${state.currentTaskId}/`)
      if (taskResponse.data.success && taskResponse.data.data) {
        const taskData = taskResponse.data.data
        if (taskData.output_paths && Array.isArray(taskData.output_paths) && taskData.output_paths.length > 0) {
          paths.push(...taskData.output_paths.filter(p => p))
        } else if (taskData.output_path) {
          paths.push(taskData.output_path)
        }
      }
    } catch (error) {
      console.error('获取任务数据失败:', error)
    }
  }
  
  if (paths.length === 0) {
    console.error('下载失败: state.result =', state.result)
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
  
  // 判断是否需要转换为JPG格式（进阶版和进阶版Pro）
  const needConvertToJpg = activeTab.value === 'premium' || activeTab.value === 'advanced'
  
  // 下载指定的图片
  for (let i = 0; i < downloadPaths.length; i++) {
    const path = downloadPaths[i]
    if (!path) continue
    
    try {
      // 如果是相对路径，转换为完整URL
      let downloadUrl = path
      if (path.startsWith('/')) {
        downloadUrl = `${window.location.origin}${path}`
      } else if (!path.startsWith('http://') && !path.startsWith('https://')) {
        downloadUrl = `${window.location.origin}/${path}`
      }
      
      // 如果需要转换为JPG格式（进阶版和进阶版Pro）
      if (needConvertToJpg) {
        // 加载图片并转换为JPG
        const img = new Image()
        img.crossOrigin = 'anonymous'
        
        await new Promise((resolve, reject) => {
          img.onload = () => {
            try {
              // 创建canvas并绘制图片
              const canvas = document.createElement('canvas')
              canvas.width = img.width
              canvas.height = img.height
              const ctx = canvas.getContext('2d')
              ctx.drawImage(img, 0, 0)
              
              // 转换为JPG格式（质量0.95）
              canvas.toBlob((blob) => {
                if (!blob) {
                  reject(new Error('图片转换失败'))
                  return
                }
                
                // 生成新的文件名（.jpg）
                const originalFileName = path.split('/').pop() || 'image'
                const fileName = originalFileName.replace(/\.(png|jpg|jpeg)$/i, '') + '.jpg'
                
                // 创建下载链接
                const url = URL.createObjectURL(blob)
                const link = document.createElement('a')
                link.href = url
                link.download = fileName
                link.style.display = 'none'
                document.body.appendChild(link)
                link.click()
                document.body.removeChild(link)
                
                // 释放URL对象
                setTimeout(() => URL.revokeObjectURL(url), 100)
                
                resolve()
              }, 'image/jpeg', 0.95)
            } catch (error) {
              reject(error)
            }
          }
          
          img.onerror = () => {
            reject(new Error('图片加载失败'))
          }
          
          img.src = downloadUrl
        })
      } else {
        // 标准版直接下载原文件
      const link = document.createElement('a')
      link.href = downloadUrl
      link.download = '' // 让浏览器自动使用文件名
      link.target = '_blank'
      link.style.display = 'none'
      document.body.appendChild(link)
      link.click()
      document.body.removeChild(link)
      }
      
      // 如果有多张图片，添加延迟避免浏览器阻止多个下载
      if (downloadPaths.length > 1) {
        await new Promise(resolve => setTimeout(resolve, 300))
      }
    } catch (error) {
      console.error('下载失败:', error)
      ElMessage.error(`下载失败: ${error.message}`)
    }
  }
  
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
    const historyEndpoint = getCurrentHistoryEndpoint()
    const response = await api.get(historyEndpoint)
    
    if (response.data.success) {
      // 先统计每个 task_id 的总条数（用于多模态提取按数量映射版本标签）
      const totalCountMap = {}
      response.data.data.forEach((raw, idx) => {
        const baseId = raw.task_id || raw.id || idx
        totalCountMap[baseId] = (totalCountMap[baseId] || 0) + 1
      })

      // 用于跟踪相同 task_id 的出现次数（序号 1..N）
      const taskIdCountMap = {}
      
      historyItems.value = response.data.data.map((item, index) => {
        const baseId = item.task_id || item.id || index
        const path = item.path || item.url || ''

        const totalCount = totalCountMap[baseId] || 1
        const orderIndex = (taskIdCountMap[baseId] = (taskIdCountMap[baseId] || 0) + 1)
        
        // 如果有路径，使用路径文件名生成较稳定的唯一 ID；否则退回到序号
        let uniqueId
        if (path) {
          const pathParts = path.split(/[/\\]/)
          const fileName = pathParts[pathParts.length - 1] || ''
          uniqueId = fileName ? `${baseId}_${fileName}` : `${baseId}_${orderIndex}`
        } else {
          uniqueId = `${baseId}_${orderIndex}`
        }
        
        const originalUrl = item.image_path || ''

        // 多模态提取：优先使用后端返回的版本标签，避免有失败图片时错位
        let versionLabel = item.version_label || ''
        if (!versionLabel && activeTab.value === 'comprehensive') {
          versionLabel = getComprehensiveVersionLabel(orderIndex - 1)
        }
        
        return {
          id: uniqueId, // 唯一ID
          task_id: baseId,
          url: item.url,
          path: path, // 保存路径用于唯一标识
          date: new Date(item.timestamp || item.created_at),
          status: item.status || 'completed',
          status_display: item.status_display || '已完成',
          image_path: originalUrl,
          original_image_path: originalUrl,
          version_label: versionLabel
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
  
  // 切换到历史记录查看时，清空当前标签页的缓存状态（不再恢复这次任务）
  clearTaskStateFromStorage(activeTab.value)

  // 清除当前处理结果和任务状态，显示历史记录图片
  const state = currentState.value
  revokeTempObjectUrl(state)
  state.result = null
  state.loading = false
  state.currentTaskId = null
  state.progress = 0
  state.logs = []
  state.selectedHistoryItem = item
  state.file = null
  state.fileUrl = ''
  state.filePreviewUrl = ''
  state.imageWidth = 0
  state.imageHeight = 0
}

// 关闭预览图（从历史记录查看的）
const closePreview = () => {
  currentState.value.selectedHistoryItem = null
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
  const state = currentState.value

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
  if (state.result) {
    if (state.result.output_paths && state.result.output_paths.length > 0) {
      imageUrl = getOriginalImageUrl(state.result.output_paths[0])
    } else if (state.result.output_path) {
      imageUrl = getOriginalImageUrl(state.result.output_path)
    }
  }
  // 如果结果中没有，从历史记录项中获取
  else if (state.selectedHistoryItem) {
    const rawUrl = state.selectedHistoryItem.url || state.selectedHistoryItem.path || ''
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
    // 多模态提取（综合版）：只删除当前这一条结果，不删除整组任务
    let url = `/ai/tasks/${item.task_id}/delete/`
    if (activeTab.value === 'comprehensive' && item.path) {
      const encodedPath = encodeURIComponent(item.path)
      url += `?path=${encodedPath}`
    }

    const response = await api.delete(url)
    
    if (response.data.success) {
      ElMessage.success('删除成功')
      // 如果删除的是当前选中的项，清空选择
      Object.keys(tabStates).forEach(tabKey => {
        const targetState = tabStates[tabKey]
        if (targetState.selectedHistoryItem && targetState.selectedHistoryItem.id === item.id) {
          targetState.selectedHistoryItem = null
        }
      })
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

onMounted(() => {
  fetchHistory()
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

/* 标签页样式 - 放在上传区域内 */
.extract-tabs {
  background: linear-gradient(135deg, rgba(255, 255, 255, 0.15) 0%, rgba(255, 255, 255, 0.08) 100%);
  backdrop-filter: blur(15px);
  -webkit-backdrop-filter: blur(15px);
  border: 1px solid rgba(255, 255, 255, 0.2);
  border-radius: 9999px;
  padding: 4px;
  width: 100%;
  display: block !important;
  visibility: visible !important;
}

.extract-tabs :deep(.el-tabs__header) {
  margin: 0;
  border-bottom: none;
  display: block !important;
  visibility: visible !important;
}

.extract-tabs :deep(.el-tabs__nav-wrap) {
  padding: 0 4px;
  position: relative;
}

.extract-tabs :deep(.el-tabs__nav-wrap::after) {
  display: none;
}

/* 标签页导航区域 */
.extract-tabs :deep(.el-tabs__nav) {
  display: flex;
  width: 100%;
  align-items: stretch;
  gap: 6px;
  padding: 0;
}

.extract-tabs :deep(.el-tabs__item) {
  padding: 8px 0;
  font-size: 13px;
  font-weight: 500;
  color: #ffffff !important;
  border-radius: 9999px;
  transition: all 0.3s ease;
  background-color: rgba(139, 92, 246, 0.25);
  flex: 1 1 0;
  text-align: center;
  display: flex !important;
  align-items: center;
  justify-content: center;
  line-height: 1;
  min-height: 38px;
  visibility: visible !important;
  opacity: 1 !important;
}

.extract-tabs :deep(.el-tabs__item:last-child) {
  margin-right: 0;
}

.extract-tabs :deep(.el-tabs__item:hover) {
  color: #ffffff;
  background-color: rgba(139, 92, 246, 0.5);
}

.extract-tabs :deep(.el-tabs__item.is-active) {
  color: #ffffff;
  background: #4876ff;
  font-weight: 600;
  box-shadow: 
    0 4px 12px rgba(72, 118, 255, 0.4),
    inset 0 1px 0 rgba(255, 255, 255, 0.2);
}

.extract-tabs :deep(.el-tabs__active-bar) {
  display: none;
}

.tab-label {
  display: inline-block;
  padding: 2px 0;
  font-size: 13px;
}

/* 标签页内容区域 */
.extract-tabs :deep(.el-tabs__content) {
  padding: 0;
  margin-top: 0;
  display: none;
}

/* 选项按钮样式 */
.option-button {
  flex: 1;
  padding: 10px 8px;
  border: none;
  border-radius: 12px;
  background: rgba(255, 255, 255, 0.3);
  backdrop-filter: blur(10px);
  -webkit-backdrop-filter: blur(10px);
  cursor: pointer;
  transition: all 0.3s ease;
  font-size: 13px;
  font-weight: 500;
  color: #333;
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: 60px;
}

.option-button:hover {
  background: rgba(72, 118, 255, 0.2);
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(72, 118, 255, 0.2);
}

.option-button-active {
  background: #4876ff;
  color: #ffffff;
  font-weight: 600;
  box-shadow: 
    0 4px 12px rgba(72, 118, 255, 0.4),
    inset 0 1px 0 rgba(255, 255, 255, 0.2);
}

.option-button-active:hover {
  background: #3d6ae8;
  box-shadow: 
    0 6px 16px rgba(72, 118, 255, 0.5),
    inset 0 1px 0 rgba(255, 255, 255, 0.2);
}

.option-button span {
  display: block;
  line-height: 1.4;
}

.option-button-active span {
  color: #ffffff;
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


/* 图片数量选择器样式 */
.el-radio-group {
  width: 100%;
  display: flex;
  gap: 8px;
}

.el-radio-group .el-radio.is-bordered {
  flex: 1;
  margin-right: 0;
  padding: 12px 6px;
  text-align: center;
  min-height: 48px;
}

.el-radio-group .el-radio.is-bordered .el-radio__label {
  padding-left: 0;
  width: 100%;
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

.queue-alert {
  border-radius: 12px;
  background: rgba(255, 215, 141, 0.12);
  border: 1px solid rgba(255, 195, 96, 0.4);
  color: #795500;
  font-size: 12px;
  line-height: 1.4;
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

/* 发布对话框样式 */
.publish-image-preview {
  width: 100%;
  max-height: 300px;
  border: 1px dashed #dcdfe6;
  border-radius: 8px;
  overflow: hidden;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #f5f7fa;
}

.preview-image {
  max-width: 100%;
  max-height: 300px;
  object-fit: contain;
}

.preview-placeholder {
  padding: 40px;
  text-align: center;
  color: #909399;
}

.preview-placeholder p {
  margin-top: 10px;
  font-size: 14px;
}

/* 移除发布对话框关闭按钮的黑色背景 */
.publish-work-dialog :deep(.el-dialog__headerbtn),
.publish-work-dialog :deep(.el-dialog__headerbtn button),
.publish-work-dialog :deep(.el-dialog__headerbtn .el-dialog__close) {
  background: transparent !important;
  border: none !important;
  backdrop-filter: none !important;
  -webkit-backdrop-filter: none !important;
  padding: 0 !important;
  border-radius: 0 !important;
  font-size: inherit !important;
  font-weight: inherit !important;
  cursor: pointer !important;
  transition: color 0.3s ease !important;
}

.publish-work-dialog :deep(.el-dialog__close) {
  background: transparent !important;
  border: none !important;
  color: var(--text-primary, #606266) !important;
}

.publish-work-dialog :deep(.el-dialog__close:hover) {
  background: transparent !important;
  color: var(--text-primary, #303133) !important;
}

/* 响应式样式 - 平板设备 (768px - 1024px) */
@media (max-width: 1024px) {
  .extract-tabs {
    padding: 3px;
  }

  .extract-tabs :deep(.el-tabs__item) {
    padding: 6px 12px;
    font-size: 12px;
    margin-right: 3px;
  }

  .tab-label {
    font-size: 12px;
  }
}

/* 响应式样式 - 移动设备 (最大 768px) */
@media (max-width: 768px) {
  .extract-tabs {
    padding: 3px;
    border-radius: 10px;
  }

  .extract-tabs :deep(.el-tabs__nav-wrap) {
    padding: 0 2px;
  }

  .extract-tabs :deep(.el-tabs__item) {
    padding: 6px 8px;
    font-size: 11px;
    margin-right: 2px;
    border-radius: 5px;
  }

  .tab-label {
    font-size: 11px;
  }
}

/* 响应式样式 - 小屏移动设备 (最大 640px) */
@media (max-width: 640px) {
  .extract-tabs {
    padding: 2px;
    border-radius: 8px;
  }

  .extract-tabs :deep(.el-tabs__header) {
    margin: 0;
  }

  .extract-tabs :deep(.el-tabs__nav-wrap) {
    padding: 0 2px;
  }

  .extract-tabs :deep(.el-tabs__item) {
    padding: 5px 6px;
    font-size: 10px;
    margin-right: 2px;
    border-radius: 4px;
  }

  .tab-label {
    font-size: 10px;
  }
}

/* 动画效果 - 标签页切换 */
.extract-tabs :deep(.el-tabs__item) {
  position: relative;
  overflow: hidden;
}

.extract-tabs :deep(.el-tabs__item::before) {
  content: '';
  position: absolute;
  top: 0;
  left: -100%;
  width: 100%;
  height: 100%;
  background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.2), transparent);
  transition: left 0.5s ease;
}

.extract-tabs :deep(.el-tabs__item:hover::before) {
  left: 100%;
}

/* 标签页激活时的动画 */
.extract-tabs :deep(.el-tabs__item.is-active) {
  animation: tabActivate 0.3s ease;
}

@keyframes tabActivate {
  0% {
    transform: scale(0.95);
  }
  50% {
    transform: scale(1.05);
  }
  100% {
    transform: scale(1);
  }
}

/* 深色模式适配 */
@media (prefers-color-scheme: dark) {
  .extract-tabs {
    background: linear-gradient(135deg, rgba(0, 0, 0, 0.3) 0%, rgba(0, 0, 0, 0.2) 100%);
    border-color: rgba(255, 255, 255, 0.15);
  }

  .extract-tabs :deep(.el-tabs__item) {
    background-color: rgba(139, 92, 246, 0.2);
  }

  .extract-tabs :deep(.el-tabs__item:hover) {
    background-color: rgba(139, 92, 246, 0.4);
  }
}

</style>
