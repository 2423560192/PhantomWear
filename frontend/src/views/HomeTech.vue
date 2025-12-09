<!--
  科技风格首页
  作用：展示平台首页，使用科技风格设计
  功能：
  - 星空背景效果
  - 顶部导航菜单
  - Hero区域展示
  - 功能特性介绍
  - 用户登录/注册入口
-->
<template>
  <div class="tech-layout">
    <!-- 星空背景 -->
    <div class="stars-bg"></div>
    <div class="glow-orb"></div>

    <!-- 顶部导航 -->
    <header class="tech-header">
      <div class="header-container">
        <div class="logo-area">
          <div class="logo-icon">
            <el-icon :size="32"><MagicStick /></el-icon>
          </div>
          <span class="logo-title">神机AI</span>
        </div>

        <nav class="nav-buttons">
          <button class="nav-btn active">方案制作</button>
          <button class="nav-btn">神经搜索</button>
          <button class="nav-btn">神机统治</button>
          <button class="nav-btn">编辑管理</button>
          <button class="nav-btn">以图搜图</button>
        </nav>

        <div class="header-right">
          <button class="icon-btn">
            <el-icon><House /></el-icon>
            <span>社区</span>
          </button>
          <button class="icon-btn" @click="handleUserClick">
            <el-icon><User /></el-icon>
            <span>{{ userStore.isAuthenticated ? userStore.user?.username : '登录' }}</span>
          </button>
          <button class="recharge-btn" @click="$router.push('/scores')">
            充值
          </button>
        </div>
      </div>
    </header>

    <!-- 主内容区 -->
    <div class="main-content">
      <!-- 左侧功能菜单 -->
      <aside class="sidebar-menu">
        <button
          v-for="item in menuItems"
          :key="item.id"
          :class="['menu-item', { active: activeMenu === item.id }]"
          @click="selectMenu(item)"
        >
          {{ item.name }}
        </button>
      </aside>

      <!-- 中间工作区 -->
      <main class="work-section">
        <div class="work-card">
          <!-- 标签页 -->
          <div class="tabs-bar">
            <button
              v-for="tab in tabs"
              :key="tab.id"
              :class="['tab-btn', { active: activeTab === tab.id }]"
              @click="activeTab = tab.id"
            >
              {{ tab.name }}
            </button>
            <div class="tab-info">
              <el-icon><InfoFilled /></el-icon>
              <span>印花文件不能小于1M，不能超过20M，最高分辨率7000 x 7000 px，仅支持JPG和PNG格式，不支持CMYK模式</span>
            </div>
          </div>

          <!-- 输入图像区 -->
          <div class="input-section">
            <div class="section-title">输入图像</div>
            <div
              v-if="!previewImage"
              class="upload-box"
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
              <el-icon class="upload-icon"><Upload /></el-icon>
              <p class="upload-text">单击上传或拖拽图片到此处</p>
            </div>
            <div v-else class="preview-box">
              <img :src="previewImage" alt="预览" />
              <button class="clear-btn" @click="clearImage">
                <el-icon><Close /></el-icon>
              </button>
            </div>
          </div>

          <!-- 结果展示区 -->
          <div class="result-section">
            <div v-if="!resultImage && !processing" class="empty-result">
              <el-icon class="empty-icon"><Picture /></el-icon>
              <p class="empty-text">单击上传，预览或拖拽1个AI提取的图片</p>
              <p class="empty-hint">
                支持JPG、PNG、JPEG、WEBP、BMP、TIFF、ICO、HDR、EXR、HEIC、HEIF格式的图片
              </p>
            </div>
            <div v-else-if="processing" class="processing-box">
              <el-icon class="loading-icon is-loading"><Loading /></el-icon>
              <p>{{ processingMessage }}</p>
            </div>
            <div v-else class="result-box">
              <img :src="resultImage" alt="结果" />
            </div>
          </div>

          <!-- 底部操作栏 -->
          <div class="bottom-bar">
            <div class="bar-left">
              <button class="text-btn">图库</button>
              <span class="divider">|</span>
              <button class="text-btn">模型</button>
              <span class="divider">|</span>
              <button class="text-btn">预设</button>
            </div>
            <div class="bar-right">
              <button class="action-btn secondary" @click="resetAll">重置</button>
              <button
                class="action-btn primary"
                :disabled="!previewImage || processing"
                @click="processImage"
              >
                <el-icon><MagicStick /></el-icon>
                一键生成
              </button>
            </div>
          </div>
        </div>

        <!-- 底部提示 -->
        <div class="bottom-tips">
          <button class="tip-btn">图库</button>
          <button class="tip-btn active">一键生成</button>
          <button class="tip-btn">模型</button>
          <button class="tip-btn">预设</button>
        </div>
      </main>

      <!-- 右侧信息面板 -->
      <aside class="info-sidebar">
        <div class="user-panel">
          <div class="user-avatar">
            <el-icon :size="40"><User /></el-icon>
          </div>
          <div class="user-name">{{ userStore.user?.username || '游客' }}</div>
          <div class="user-score">积分: {{ userStore.user?.count || 0 }}</div>
        </div>

        <div class="info-block">
          <div class="block-title">功能说明</div>
          <ul class="info-list">
            <li>支持多种图片格式</li>
            <li>AI智能识别和提取</li>
            <li>高质量输出结果</li>
            <li>快速处理速度</li>
          </ul>
        </div>

        <div class="info-block">
          <div class="block-title">使用统计</div>
          <div class="stat-row">
            <span>今日使用</span>
            <span class="stat-value">0 次</span>
          </div>
          <div class="stat-row">
            <span>总计使用</span>
            <span class="stat-value">0 次</span>
          </div>
        </div>

        <button class="panel-btn primary" @click="$router.push('/scores')">
          充值积分
        </button>
        <button class="panel-btn" @click="$router.push('/scores')">
          查看历史记录
        </button>
      </aside>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { useUserStore } from '../stores/user'
import {
  MagicStick, House, User, Upload, Picture, Loading,
  Close, InfoFilled
} from '@element-plus/icons-vue'
import api from '../api'

const router = useRouter()
const userStore = useUserStore()

const activeMenu = ref('extract')
const activeTab = ref('fast')
const previewImage = ref(null)
const resultImage = ref(null)
const processing = ref(false)
const processingMessage = ref('')
const fileInput = ref(null)
const currentFile = ref(null)

const menuItems = [
  { id: 'extract', name: '印花提取' },
  { id: 'purify', name: '台清提纯' },
  { id: 'draw', name: 'AI绘画' },
  { id: 'seamless', name: '无缝重构' },
  { id: 'vector', name: '矢量重构' },
  { id: 'repair', name: '生态修复' },
  { id: 'expand', name: '水中扩展' },
  { id: 'mine', name: '图案矿库' },
  { id: 'style', name: '风格转换' }
]

const tabs = [
  { id: 'fast', name: '极速版' },
  { id: 'standard', name: '标准版' },
  { id: 'enhanced', name: '增强版' }
]

const selectMenu = (item) => {
  activeMenu.value = item.id
}

const handleUserClick = () => {
  if (userStore.isAuthenticated) {
    // 显示用户菜单
  } else {
    router.push('/login')
  }
}

const triggerUpload = () => {
  fileInput.value?.click()
}

const handleFileSelect = (e) => {
  const file = e.target.files[0]
  if (file) processFile(file)
}

const handleDrop = (e) => {
  const file = e.dataTransfer.files[0]
  if (file) processFile(file)
}

const processFile = (file) => {
  if (file.size > 20 * 1024 * 1024) {
    ElMessage.error('文件大小不能超过20MB')
    return
  }

  currentFile.value = file
  const reader = new FileReader()
  reader.onload = (e) => {
    previewImage.value = e.target.result
  }
  reader.readAsDataURL(file)
}

const clearImage = () => {
  previewImage.value = null
  resultImage.value = null
  currentFile.value = null
}

const resetAll = () => {
  clearImage()
  activeTab.value = 'fast'
}

const processImage = async () => {
  if (!currentFile.value) {
    ElMessage.warning('请先上传图片')
    return
  }

  if (!userStore.isAuthenticated) {
    ElMessage.warning('请先登录')
    router.push('/login')
    return
  }

  processing.value = true
  processingMessage.value = '正在处理中...'

  try {
    const formData = new FormData()
    formData.append('image_file', currentFile.value)

    const response = await api.post('/ai/extract-basic/', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
      timeout: 180000 // AI生成图片需要较长时间，设置3分钟超时
    })

    if (response.data.success) {
      ElMessage.success('处理完成')
      resultImage.value = response.data.data.output_path
    } else {
      ElMessage.error(response.data.message || '处理失败')
    }
  } catch (error) {
    ElMessage.error('处理失败: ' + (error.response?.data?.message || error.message))
  } finally {
    processing.value = false
  }
}
</script>

<style scoped>
.tech-layout {
  min-height: 100vh;
  position: relative;
  overflow: hidden;
}

/* 星空背景 */
.stars-bg {
  position: fixed;
  inset: 0;
  background-image: 
    radial-gradient(2px 2px at 20% 30%, white, transparent),
    radial-gradient(2px 2px at 60% 70%, white, transparent),
    radial-gradient(1px 1px at 50% 50%, white, transparent),
    radial-gradient(1px 1px at 80% 10%, white, transparent),
    radial-gradient(2px 2px at 90% 60%, white, transparent);
  background-size: 200% 200%;
  animation: stars 20s linear infinite;
  opacity: 0.5;
}

@keyframes stars {
  from { background-position: 0 0; }
  to { background-position: -200% -200%; }
}

.glow-orb {
  position: fixed;
  width: 500px;
  height: 500px;
  right: 10%;
  bottom: 10%;
  background: radial-gradient(circle, rgba(59, 130, 246, 0.3) 0%, transparent 70%);
  border-radius: 50%;
  filter: blur(60px);
  animation: float 8s ease-in-out infinite;
}

@keyframes float {
  0%, 100% { transform: translate(0, 0); }
  50% { transform: translate(30px, -30px); }
}

/* 顶部导航 */
.tech-header {
  background: rgba(15, 23, 42, 0.8);
  backdrop-filter: blur(20px);
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
  padding: 12px 0;
  position: relative;
  z-index: 10;
}

.header-container {
  max-width: 1600px;
  margin: 0 auto;
  padding: 0 24px;
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.logo-area {
  display: flex;
  align-items: center;
  gap: 12px;
}

.logo-icon {
  width: 48px;
  height: 48px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
}

.logo-title {
  font-size: 24px;
  font-weight: 600;
  color: white;
}

.nav-buttons {
  display: flex;
  gap: 8px;
}

.nav-btn {
  padding: 8px 20px;
  background: transparent;
  border: 1px solid transparent;
  border-radius: 8px;
  color: rgba(255, 255, 255, 0.7);
  cursor: pointer;
  transition: all 0.3s;
  font-size: 14px;
}

.nav-btn:hover {
  color: white;
  background: rgba(255, 255, 255, 0.05);
}

.nav-btn.active {
  background: rgba(59, 130, 246, 0.2);
  border-color: rgba(59, 130, 246, 0.5);
  color: white;
}

.header-right {
  display: flex;
  align-items: center;
  gap: 12px;
}

.icon-btn {
  padding: 8px 16px;
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 8px;
  color: rgba(255, 255, 255, 0.8);
  cursor: pointer;
  display: flex;
  align-items: center;
  gap: 6px;
  transition: all 0.3s;
}

.icon-btn:hover {
  background: rgba(255, 255, 255, 0.1);
  color: white;
}

.recharge-btn {
  padding: 8px 24px;
  background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
  border: none;
  border-radius: 8px;
  color: white;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s;
}

.recharge-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(245, 87, 108, 0.4);
}

/* 主内容区 */
.main-content {
  max-width: 1600px;
  margin: 24px auto;
  padding: 0 24px;
  display: flex;
  gap: 20px;
  position: relative;
  z-index: 1;
}

/* 左侧菜单 */
.sidebar-menu {
  width: 90px;
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.menu-item {
  padding: 16px 12px;
  background: var(--btn-secondary-bg);
  border: 1px solid var(--border-color);
  border-radius: 12px;
  color: var(--text-primary);
  cursor: pointer;
  transition: all 0.3s;
  font-size: 14px;
  text-align: center;
  backdrop-filter: blur(10px);
}

.menu-item:hover {
  background: rgba(59, 130, 246, 0.2);
  border-color: rgba(59, 130, 246, 0.5);
  color: white;
}

.menu-item.active {
  background: linear-gradient(135deg, rgba(59, 130, 246, 0.4) 0%, rgba(139, 92, 246, 0.4) 100%);
  border-color: rgba(59, 130, 246, 0.6);
  color: white;
  box-shadow: 0 0 20px rgba(59, 130, 246, 0.3);
}

/* 工作区 */
.work-section {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.work-card {
  background: var(--bg-card);
  backdrop-filter: blur(20px);
  border: 1px solid var(--border-color);
  border-radius: 16px;
  padding: 24px;
}

.tabs-bar {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 24px;
  padding-bottom: 16px;
  border-bottom: 1px solid var(--border-color);
}

.tab-btn {
  padding: 8px 20px;
  background: transparent;
  border: 1px solid var(--border-color);
  border-radius: 8px;
  color: var(--text-secondary);
  cursor: pointer;
  transition: all 0.3s;
}

.tab-btn.active {
  background: rgba(59, 130, 246, 0.2);
  border-color: rgba(59, 130, 246, 0.5);
  color: white;
}

.tab-info {
  flex: 1;
  display: flex;
  align-items: center;
  gap: 8px;
  color: rgba(255, 255, 255, 0.5);
  font-size: 12px;
}

.section-title {
  color: var(--text-primary);
  font-size: 14px;
  margin-bottom: 12px;
}

.upload-box {
  border: 2px dashed var(--border-color);
  border-radius: 12px;
  padding: 60px;
  text-align: center;
  cursor: pointer;
  transition: all 0.3s;
  margin-bottom: 24px;
}

.upload-box:hover {
  border-color: rgba(59, 130, 246, 0.5);
  background: rgba(59, 130, 246, 0.05);
}

.upload-icon {
  font-size: 48px;
  color: var(--text-tertiary);
  margin-bottom: 12px;
}

.upload-text {
  color: var(--text-secondary);
  font-size: 14px;
}

.preview-box {
  position: relative;
  margin-bottom: 24px;
}

.preview-box img {
  width: 100%;
  border-radius: 12px;
}

.clear-btn {
  position: absolute;
  top: 12px;
  right: 12px;
  width: 32px;
  height: 32px;
  background: rgba(0, 0, 0, 0.6);
  border: none;
  border-radius: 50%;
  color: white;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
}

.empty-result {
  text-align: center;
  padding: 80px 20px;
}

.empty-icon {
  font-size: 64px;
  color: rgba(255, 255, 255, 0.2);
  margin-bottom: 16px;
}

.empty-text {
  color: rgba(255, 255, 255, 0.6);
  font-size: 16px;
  margin-bottom: 8px;
}

.empty-hint {
  color: rgba(255, 255, 255, 0.4);
  font-size: 12px;
}

.processing-box {
  text-align: center;
  padding: 80px 20px;
  color: rgba(255, 255, 255, 0.6);
}

.loading-icon {
  font-size: 48px;
  margin-bottom: 16px;
}

.result-box img {
  width: 100%;
  border-radius: 12px;
}

.bottom-bar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-top: 24px;
  padding-top: 24px;
  border-top: 1px solid rgba(255, 255, 255, 0.1);
}

.bar-left {
  display: flex;
  align-items: center;
  gap: 12px;
}

.text-btn {
  background: none;
  border: none;
  color: rgba(255, 255, 255, 0.6);
  cursor: pointer;
  font-size: 14px;
}

.text-btn:hover {
  color: white;
}

.divider {
  color: rgba(255, 255, 255, 0.2);
}

.bar-right {
  display: flex;
  gap: 12px;
}

.action-btn {
  padding: 10px 24px;
  border: none;
  border-radius: 8px;
  cursor: pointer;
  font-size: 14px;
  font-weight: 500;
  display: flex;
  align-items: center;
  gap: 6px;
  transition: all 0.3s;
}

.action-btn.secondary {
  background: rgba(255, 255, 255, 0.1);
  color: white;
}

.action-btn.primary {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
}

.action-btn.primary:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.4);
}

.action-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.bottom-tips {
  display: flex;
  justify-content: center;
  gap: 12px;
  padding: 16px;
  background: rgba(20, 27, 45, 0.5);
  border-radius: 12px;
}

.tip-btn {
  padding: 8px 20px;
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 8px;
  color: rgba(255, 255, 255, 0.7);
  cursor: pointer;
  transition: all 0.3s;
}

.tip-btn.active {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-color: transparent;
  color: white;
}

/* 右侧面板 */
.info-sidebar {
  width: 280px;
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.user-panel {
  background: var(--bg-card);
  backdrop-filter: blur(20px);
  border: 1px solid var(--border-color);
  border-radius: 16px;
  padding: 24px;
  text-align: center;
}

.user-avatar {
  width: 80px;
  height: 80px;
  margin: 0 auto 16px;
  background: var(--primary-color);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  color: var(--text-color);
}

.user-name {
  color: white;
  font-size: 18px;
  font-weight: 600;
  margin-bottom: 8px;
}

.user-score {
  color: rgba(255, 255, 255, 0.6);
  font-size: 14px;
}

.info-block {
  background: rgba(20, 27, 45, 0.7);
  backdrop-filter: blur(20px);
  border: 1px solid rgba(255, 255, 255, 0.08);
  border-radius: 16px;
  padding: 20px;
}

.block-title {
  color: white;
  font-size: 16px;
  font-weight: 600;
  margin-bottom: 16px;
}

.info-list {
  list-style: none;
  padding: 0;
  margin: 0;
}

.info-list li {
  color: rgba(255, 255, 255, 0.6);
  font-size: 14px;
  padding: 8px 0;
}

.info-list li::before {
  content: '• ';
  color: #667eea;
  font-weight: bold;
  margin-right: 8px;
}

.stat-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 0;
  color: rgba(255, 255, 255, 0.6);
  font-size: 14px;
}

.stat-value {
  color: white;
  font-weight: 600;
}

.panel-btn {
  width: 100%;
  padding: 12px;
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 8px;
  background: rgba(255, 255, 255, 0.05);
  color: white;
  cursor: pointer;
  transition: all 0.3s;
  font-size: 14px;
}

.panel-btn.primary {
  background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
  border: none;
}

.panel-btn:hover {
  transform: translateY(-2px);
}

.is-loading {
  animation: rotating 2s linear infinite;
}

@keyframes rotating {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}
</style>
