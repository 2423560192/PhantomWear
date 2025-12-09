<!--
  AI工作区页面
  作用：统一的AI功能工作空间，集成多个AI功能
  功能：
  - 多个AI功能切换
  - 图片上传和参数设置
  - AI处理任务提交
  - 结果展示
  - 历史记录管理
-->
<template>
  <div class="ai-workspace">
    <!-- 顶部功能导航 -->
    <header class="top-nav glass-effect">
      <div class="nav-tabs">
        <button
          v-for="func in functions"
          :key="func.id"
          :class="['nav-tab', { active: activeFunction === func.id }]"
          @click="selectFunction(func.id)"
        >
          <el-icon><component :is="func.icon" /></el-icon>
          <span>{{ func.name }}</span>
        </button>
      </div>
    </header>

    <!-- 主工作区 -->
    <div class="workspace-container">
      <!-- 左侧：上传和参数面板 -->
      <aside class="left-panel glass-card">
        <!-- 上传区域 -->
        <section class="upload-section">
          <h3 class="section-title">上传图片</h3>
          <div
            v-if="!uploadedImage"
            class="upload-area"
            @click="triggerUpload"
            @dragover.prevent
            @drop.prevent="handleDrop"
          >
            <input
              ref="fileInput"
              type="file"
              accept="image/*"
              style="display: none"
              @change="handleFileSelect"
            />
            <el-icon class="upload-icon" :size="48"><Upload /></el-icon>
            <p class="upload-hint">点击或拖拽图片到此处</p>
            <p class="upload-tips">支持 JPG、PNG，最大 20MB</p>
          </div>
          <div v-else class="image-preview">
            <img :src="uploadedImage" alt="上传的图片" />
            <button class="remove-btn" @click="removeImage">
              <el-icon><Close /></el-icon>
            </button>
          </div>
        </section>

        <!-- 参数调整区域 -->
        <section class="params-section">
          <h3 class="section-title">参数设置</h3>
          
          <!-- 动态参数列表 -->
          <div class="param-group" v-for="param in currentParams" :key="param.id">
            <label class="param-label">{{ param.label }}</label>
            
            <!-- 滑块参数 -->
            <div v-if="param.type === 'slider'" class="param-slider">
              <el-slider
                v-model="param.value"
                :min="param.min"
                :max="param.max"
                :step="param.step"
                show-input
              />
            </div>
            
            <!-- 选择器参数 -->
            <div v-if="param.type === 'select'" class="param-select">
              <el-select v-model="param.value" placeholder="请选择">
                <el-option
                  v-for="option in param.options"
                  :key="option.value"
                  :label="option.label"
                  :value="option.value"
                />
              </el-select>
            </div>
            
            <!-- 开关参数 -->
            <div v-if="param.type === 'switch'" class="param-switch">
              <el-switch v-model="param.value" />
            </div>

            <!-- 按钮组参数 -->
            <div v-if="param.type === 'buttons'" class="param-buttons">
              <button
                v-for="btn in param.options"
                :key="btn.value"
                :class="['param-btn', { active: param.value === btn.value }]"
                @click="param.value = btn.value"
              >
                {{ btn.label }}
              </button>
            </div>
          </div>

          <!-- 执行按钮 -->
          <button
            class="execute-btn btn-primary glow"
            :disabled="!uploadedImage || processing"
            @click="executeProcess"
          >
            <el-icon v-if="processing" class="loading"><Loading /></el-icon>
            <span>{{ processing ? '处理中...' : '开始处理' }}</span>
          </button>
        </section>
      </aside>

      <!-- 右侧：结果展示和历史记录 -->
      <main class="right-panel">
        <!-- 结果展示区 -->
        <section class="result-section glass-card">
          <div class="section-header">
            <h3 class="section-title">处理结果</h3>
            <div class="result-actions" v-if="resultImage">
              <button class="action-btn" @click="downloadResult">
                <el-icon><Download /></el-icon>
                下载
              </button>
              <button class="action-btn" @click="compareImages">
                <el-icon><View /></el-icon>
                对比
              </button>
            </div>
          </div>

          <div v-if="!resultImage" class="empty-result">
            <el-icon :size="80" class="empty-icon"><Picture /></el-icon>
            <p class="empty-text">上传图片并设置参数后，点击"开始处理"查看结果</p>
          </div>

          <div v-else class="result-display">
            <img :src="resultImage" alt="处理结果" class="result-image" />
            <div class="result-info">
              <span class="info-item">
                <el-icon><Clock /></el-icon>
                处理时间: {{ processTime }}s
              </span>
              <span class="info-item">
                <el-icon><Document /></el-icon>
                尺寸: {{ resultSize }}
              </span>
            </div>
          </div>
        </section>

        <!-- 历史记录区 -->
        <section class="history-section glass-card">
          <div class="section-header">
            <h3 class="section-title">历史记录</h3>
            <button class="clear-history-btn" @click="clearHistory" v-if="history.length > 0">
              <el-icon><Delete /></el-icon>
              清空
            </button>
          </div>

          <div v-if="history.length === 0" class="empty-history">
            <el-icon :size="40"><Clock /></el-icon>
            <p>暂无历史记录</p>
          </div>

          <div v-else class="history-list">
            <div
              v-for="item in history"
              :key="item.id"
              class="history-item"
              @click="loadHistory(item)"
            >
              <img :src="item.thumbnail" alt="缩略图" class="history-thumb" />
              <div class="history-info">
                <div class="history-name">{{ item.name }}</div>
                <div class="history-time">{{ item.time }}</div>
              </div>
              <button class="history-delete" @click.stop="deleteHistory(item.id)">
                <el-icon><Close /></el-icon>
              </button>
            </div>
          </div>
        </section>
      </main>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { ElMessage } from 'element-plus'
import {
  Upload, Close, Download, View, Picture, Clock, Document, Delete, Loading,
  MagicStick, Crop, Filter, Expand, Setting
} from '@element-plus/icons-vue'

// 功能列表
const functions = [
  { id: 'extract', name: '抠图提取', icon: MagicStick },
  { id: 'crop', name: '智能裁剪', icon: Crop },
  { id: 'enhance', name: '图像增强', icon: Filter },
  { id: 'resize', name: '尺寸调整', icon: Expand },
  { id: 'style', name: '风格转换', icon: Setting },
]

const activeFunction = ref('extract')

// 参数配置（根据不同功能动态变化）
const paramsConfig = {
  extract: [
    {
      id: 'mode',
      label: '抠图模式',
      type: 'buttons',
      value: 'auto',
      options: [
        { label: '自动', value: 'auto' },
        { label: '人像', value: 'portrait' },
        { label: '物体', value: 'object' }
      ]
    },
    {
      id: 'precision',
      label: '精度',
      type: 'slider',
      value: 80,
      min: 0,
      max: 100,
      step: 1
    },
    {
      id: 'smooth',
      label: '边缘平滑',
      type: 'switch',
      value: true
    }
  ],
  crop: [
    {
      id: 'ratio',
      label: '裁剪比例',
      type: 'select',
      value: '1:1',
      options: [
        { label: '1:1 正方形', value: '1:1' },
        { label: '4:3 标准', value: '4:3' },
        { label: '16:9 宽屏', value: '16:9' },
        { label: '9:16 竖屏', value: '9:16' }
      ]
    },
    {
      id: 'smart',
      label: '智能识别主体',
      type: 'switch',
      value: true
    }
  ],
  enhance: [
    {
      id: 'brightness',
      label: '亮度',
      type: 'slider',
      value: 50,
      min: 0,
      max: 100,
      step: 1
    },
    {
      id: 'contrast',
      label: '对比度',
      type: 'slider',
      value: 50,
      min: 0,
      max: 100,
      step: 1
    },
    {
      id: 'saturation',
      label: '饱和度',
      type: 'slider',
      value: 50,
      min: 0,
      max: 100,
      step: 1
    }
  ],
  resize: [
    {
      id: 'width',
      label: '宽度 (px)',
      type: 'slider',
      value: 1920,
      min: 100,
      max: 4096,
      step: 1
    },
    {
      id: 'height',
      label: '高度 (px)',
      type: 'slider',
      value: 1080,
      min: 100,
      max: 4096,
      step: 1
    },
    {
      id: 'keepRatio',
      label: '保持比例',
      type: 'switch',
      value: true
    }
  ],
  style: [
    {
      id: 'styleType',
      label: '风格类型',
      type: 'buttons',
      value: 'anime',
      options: [
        { label: '动漫', value: 'anime' },
        { label: '油画', value: 'oil' },
        { label: '素描', value: 'sketch' },
        { label: '水彩', value: 'watercolor' }
      ]
    },
    {
      id: 'intensity',
      label: '强度',
      type: 'slider',
      value: 70,
      min: 0,
      max: 100,
      step: 1
    }
  ]
}

const currentParams = computed(() => paramsConfig[activeFunction.value] || [])

// 上传相关
const fileInput = ref(null)
const uploadedImage = ref(null)
const resultImage = ref(null)
const processing = ref(false)
const processTime = ref(0)
const resultSize = ref('')

// 历史记录
const history = ref([])

// 功能选择
const selectFunction = (funcId) => {
  activeFunction.value = funcId
  // 清空结果
  resultImage.value = null
}

// 触发文件选择
const triggerUpload = () => {
  fileInput.value?.click()
}

// 文件选择
const handleFileSelect = (event) => {
  const file = event.target.files[0]
  if (file) {
    processFile(file)
  }
}

// 拖拽上传
const handleDrop = (event) => {
  const file = event.dataTransfer.files[0]
  if (file && file.type.startsWith('image/')) {
    processFile(file)
  } else {
    ElMessage.warning('请上传图片文件')
  }
}

// 处理文件
const processFile = (file) => {
  if (file.size > 20 * 1024 * 1024) {
    ElMessage.error('图片大小不能超过 20MB')
    return
  }

  const reader = new FileReader()
  reader.onload = (e) => {
    uploadedImage.value = e.target.result
    ElMessage.success('图片上传成功')
  }
  reader.readAsDataURL(file)
}

// 移除图片
const removeImage = () => {
  uploadedImage.value = null
  resultImage.value = null
  if (fileInput.value) {
    fileInput.value.value = ''
  }
}

// 执行处理
const executeProcess = async () => {
  if (!uploadedImage.value) {
    ElMessage.warning('请先上传图片')
    return
  }

  processing.value = true
  const startTime = Date.now()

  try {
    // 模拟处理（实际应该调用 API）
    await new Promise(resolve => setTimeout(resolve, 2000))
    
    // 模拟结果
    resultImage.value = uploadedImage.value
    processTime.value = ((Date.now() - startTime) / 1000).toFixed(2)
    resultSize.value = '1920 x 1080'

    // 添加到历史记录
    addToHistory()

    ElMessage.success('处理完成')
  } catch (error) {
    ElMessage.error('处理失败: ' + error.message)
  } finally {
    processing.value = false
  }
}

// 添加到历史记录
const addToHistory = () => {
  const historyItem = {
    id: Date.now(),
    name: `${functions.find(f => f.id === activeFunction.value)?.name} - ${new Date().toLocaleTimeString()}`,
    time: new Date().toLocaleString(),
    thumbnail: resultImage.value,
    params: JSON.parse(JSON.stringify(currentParams.value)),
    function: activeFunction.value
  }
  history.value.unshift(historyItem)
  
  // 最多保留 20 条记录
  if (history.value.length > 20) {
    history.value = history.value.slice(0, 20)
  }
}

// 加载历史记录
const loadHistory = (item) => {
  activeFunction.value = item.function
  resultImage.value = item.thumbnail
  ElMessage.success('已加载历史记录')
}

// 删除历史记录
const deleteHistory = (id) => {
  history.value = history.value.filter(item => item.id !== id)
  ElMessage.success('已删除')
}

// 清空历史记录
const clearHistory = () => {
  history.value = []
  ElMessage.success('已清空历史记录')
}

// 下载结果
const downloadResult = () => {
  if (!resultImage.value) return
  
  const link = document.createElement('a')
  link.href = resultImage.value
  link.download = `result_${Date.now()}.png`
  link.click()
  ElMessage.success('开始下载')
}

// 对比图片
const compareImages = () => {
  ElMessage.info('对比功能开发中...')
}
</script>

<style scoped>
.ai-workspace {
  min-height: 100vh;
  padding: 20px;
  display: flex;
  flex-direction: column;
  gap: 20px;
}

/* 顶部导航 */
.top-nav {
  padding: 16px 24px;
  border-radius: 16px;
}

.nav-tabs {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}

.nav-tab {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 12px 24px;
  border: 1px solid var(--border-color);
  background: var(--btn-secondary-bg);
  color: var(--text-primary);
  border-radius: 12px;
  cursor: pointer;
  transition: all 0.3s ease;
  font-size: 15px;
  font-weight: 500;
}

.nav-tab:hover {
  background: var(--bg-card-hover);
  transform: translateY(-2px);
}

.nav-tab.active {
  background: var(--btn-primary-bg);
  color: white;
  border-color: transparent;
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.3);
}

/* 工作区容器 */
.workspace-container {
  display: grid;
  grid-template-columns: 380px 1fr;
  gap: 20px;
  flex: 1;
}

/* 左侧面板 */
.left-panel {
  display: flex;
  flex-direction: column;
  gap: 24px;
  padding: 24px;
  max-height: calc(100vh - 140px);
  overflow-y: auto;
}

/* 上传区域 */
.upload-section {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.section-title {
  font-size: 16px;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0;
}

.upload-area {
  border: 2px dashed var(--border-color);
  border-radius: 12px;
  padding: 40px 20px;
  text-align: center;
  cursor: pointer;
  transition: all 0.3s ease;
}

.upload-area:hover {
  border-color: #667eea;
  background: rgba(102, 126, 234, 0.05);
}

.upload-icon {
  color: var(--text-tertiary);
  margin-bottom: 12px;
}

.upload-hint {
  color: var(--text-primary);
  font-size: 14px;
  margin: 0 0 8px 0;
}

.upload-tips {
  color: var(--text-tertiary);
  font-size: 12px;
  margin: 0;
}

.image-preview {
  position: relative;
  border-radius: 12px;
  overflow: hidden;
}

.image-preview img {
  width: 100%;
  display: block;
  border-radius: 12px;
}

.remove-btn {
  position: absolute;
  top: 8px;
  right: 8px;
  width: 32px;
  height: 32px;
  border-radius: 50%;
  background: rgba(0, 0, 0, 0.6);
  border: none;
  color: white;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.3s ease;
}

.remove-btn:hover {
  background: rgba(255, 0, 0, 0.8);
  transform: scale(1.1);
}

/* 参数区域 */
.params-section {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.param-group {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.param-label {
  font-size: 14px;
  font-weight: 500;
  color: var(--text-secondary);
}

.param-buttons {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}

.param-btn {
  flex: 1;
  min-width: 80px;
  padding: 8px 16px;
  border: 1px solid var(--border-color);
  background: var(--btn-secondary-bg);
  color: var(--text-primary);
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.3s ease;
  font-size: 13px;
}

.param-btn:hover {
  background: var(--bg-card-hover);
}

.param-btn.active {
  background: var(--btn-primary-bg);
  color: white;
  border-color: transparent;
}

.execute-btn {
  width: 100%;
  padding: 14px 24px;
  font-size: 16px;
  font-weight: 600;
  border-radius: 12px;
  cursor: pointer;
  transition: all 0.3s ease;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  margin-top: 8px;
}

.execute-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

/* 右侧面板 */
.right-panel {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

/* 结果展示 */
.result-section {
  padding: 24px;
  flex: 1;
  min-height: 400px;
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.result-actions {
  display: flex;
  gap: 8px;
}

.action-btn {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 8px 16px;
  border: 1px solid var(--border-color);
  background: var(--btn-secondary-bg);
  color: var(--text-primary);
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.3s ease;
  font-size: 13px;
}

.action-btn:hover {
  background: var(--bg-card-hover);
  transform: translateY(-1px);
}

.empty-result {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 100%;
  min-height: 300px;
  color: var(--text-tertiary);
}

.empty-icon {
  margin-bottom: 16px;
  opacity: 0.5;
}

.empty-text {
  font-size: 14px;
  text-align: center;
  max-width: 300px;
}

.result-display {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.result-image {
  width: 100%;
  border-radius: 12px;
  box-shadow: 0 4px 12px var(--shadow-color);
}

.result-info {
  display: flex;
  gap: 24px;
  padding: 12px;
  background: var(--input-bg);
  border-radius: 8px;
}

.info-item {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 13px;
  color: var(--text-secondary);
}

/* 历史记录 */
.history-section {
  padding: 20px;
  max-height: 400px;
  overflow-y: auto;
}

.clear-history-btn {
  display: flex;
  align-items: center;
  gap: 4px;
  padding: 6px 12px;
  border: 1px solid var(--border-color);
  background: transparent;
  color: var(--text-tertiary);
  border-radius: 6px;
  cursor: pointer;
  transition: all 0.3s ease;
  font-size: 12px;
}

.clear-history-btn:hover {
  color: #f56c6c;
  border-color: #f56c6c;
}

.empty-history {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 40px 20px;
  color: var(--text-tertiary);
  gap: 12px;
}

.history-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.history-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px;
  background: var(--input-bg);
  border: 1px solid var(--border-color);
  border-radius: 10px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.history-item:hover {
  background: var(--bg-card-hover);
  transform: translateX(4px);
}

.history-thumb {
  width: 60px;
  height: 60px;
  object-fit: cover;
  border-radius: 8px;
  flex-shrink: 0;
}

.history-info {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.history-name {
  font-size: 14px;
  font-weight: 500;
  color: var(--text-primary);
}

.history-time {
  font-size: 12px;
  color: var(--text-tertiary);
}

.history-delete {
  width: 28px;
  height: 28px;
  border-radius: 50%;
  border: none;
  background: transparent;
  color: var(--text-tertiary);
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.3s ease;
  flex-shrink: 0;
}

.history-delete:hover {
  background: rgba(245, 108, 108, 0.1);
  color: #f56c6c;
}

/* 响应式 */
@media (max-width: 1200px) {
  .workspace-container {
    grid-template-columns: 320px 1fr;
  }
}

@media (max-width: 768px) {
  .workspace-container {
    grid-template-columns: 1fr;
  }
  
  .left-panel {
    max-height: none;
  }
}
</style>
