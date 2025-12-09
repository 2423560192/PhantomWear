<!--
  现代风格首页
  作用：展示平台首页，使用现代风格设计
  功能：
  - 顶部导航菜单
  - Hero区域展示
  - 功能特性介绍
  - 用户登录/注册入口
-->
<template>
  <div class="modern-layout">
    <!-- 顶部导航 -->
    <el-header class="top-header">
      <div class="header-content">
        <div class="logo-section">
          <el-icon :size="28" color="#667eea"><MagicStick /></el-icon>
          <span class="logo-text">神机AI</span>
        </div>
        
        <el-menu mode="horizontal" :ellipsis="false" class="nav-menu">
          <el-menu-item index="1">方案制作</el-menu-item>
          <el-menu-item index="2">神经搜索</el-menu-item>
          <el-menu-item index="3">神机统治</el-menu-item>
          <el-menu-item index="4">编辑管理</el-menu-item>
          <el-menu-item index="5">以图搜图</el-menu-item>
        </el-menu>

        <div class="header-actions">
          <el-button icon="House" circle />
          <el-dropdown v-if="userStore.isAuthenticated">
            <el-button icon="User" circle />
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item>{{ userStore.user?.username }}</el-dropdown-item>
                <el-dropdown-item>积分: {{ userStore.user?.count }}</el-dropdown-item>
                <el-dropdown-item divided @click="userStore.logout">退出</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
          <el-button v-else @click="$router.push('/login')" icon="User" circle />
          <el-button type="danger" round @click="$router.push('/scores')">充值</el-button>
        </div>
      </div>
    </el-header>

    <!-- 主内容区 -->
    <el-container class="main-container">
      <!-- 左侧功能菜单 -->
      <el-aside width="200px" class="sidebar">
        <el-menu :default-active="activeMenu" @select="handleMenuSelect">
          <el-menu-item index="extract">
            <el-icon><Picture /></el-icon>
            <span>印花提取</span>
          </el-menu-item>
          <el-menu-item index="purify">
            <el-icon><MagicStick /></el-icon>
            <span>台清提纯</span>
          </el-menu-item>
          <el-menu-item index="draw">
            <el-icon><Brush /></el-icon>
            <span>AI绘画</span>
          </el-menu-item>
          <el-menu-item index="seamless">
            <el-icon><Grid /></el-icon>
            <span>无缝重构</span>
          </el-menu-item>
          <el-menu-item index="vector">
            <el-icon><Document /></el-icon>
            <span>矢量重构</span>
          </el-menu-item>
          <el-menu-item index="repair">
            <el-icon><Tools /></el-icon>
            <span>生态修复</span>
          </el-menu-item>
        </el-menu>
      </el-aside>

      <!-- 中间工作区 -->
      <el-main class="work-area">
        <el-card class="work-card">
          <!-- 标签页 -->
          <el-tabs v-model="activeTab">
            <el-tab-pane label="极速版" name="fast" />
            <el-tab-pane label="标准版" name="standard" />
            <el-tab-pane label="增强版" name="enhanced" />
          </el-tabs>

          <!-- 提示信息 -->
          <el-alert
            title="印花文件不能小于1M，不能超过20M，最高分辨率7000 x 7000 px，仅支持JPG和PNG格式"
            type="info"
            :closable="false"
            show-icon
            class="mb-4"
          />

          <!-- 上传区域 -->
          <el-upload
            v-if="!previewImage"
            drag
            :auto-upload="false"
            :show-file-list="false"
            :on-change="handleFileChange"
            accept="image/*"
            class="upload-area"
          >
            <el-icon class="upload-icon"><Upload /></el-icon>
            <div class="upload-text">
              <p>单击上传或拖拽图片到此处</p>
              <p class="upload-hint">支持JPG、PNG格式，最大20MB</p>
            </div>
          </el-upload>

          <!-- 预览区域 -->
          <div v-else class="preview-area">
            <div class="preview-header">
              <span>输入图像</span>
              <el-button type="danger" text @click="clearImage">清除</el-button>
            </div>
            <el-image :src="previewImage" fit="contain" class="preview-image" />
          </div>

          <!-- 结果展示 -->
          <div v-if="resultImage" class="result-area">
            <div class="result-header">
              <span>处理结果</span>
              <el-button type="primary" @click="downloadResult">下载</el-button>
            </div>
            <el-image :src="resultImage" fit="contain" class="result-image" />
          </div>

          <!-- 处理中 -->
          <div v-if="processing" class="processing-area">
            <el-icon class="is-loading" :size="50"><Loading /></el-icon>
            <p>{{ processingMessage }}</p>
          </div>

          <!-- 底部操作 -->
          <div class="action-bar">
            <div class="action-left">
              <el-button text>图库</el-button>
              <el-divider direction="vertical" />
              <el-button text>模型</el-button>
              <el-divider direction="vertical" />
              <el-button text>预设</el-button>
            </div>
            <div class="action-right">
              <el-button @click="resetAll">重置</el-button>
              <el-button
                type="primary"
                :loading="processing"
                :disabled="!previewImage"
                @click="processImage"
              >
                <el-icon><MagicStick /></el-icon>
                一键生成
              </el-button>
            </div>
          </div>
        </el-card>
      </el-main>

      <!-- 右侧信息面板 -->
      <el-aside width="280px" class="info-panel">
        <el-card class="user-card">
          <div class="user-info">
            <el-avatar :size="60" :icon="User" />
            <h3>{{ userStore.user?.username || '游客' }}</h3>
            <p>积分: {{ userStore.user?.count || 0 }}</p>
          </div>
        </el-card>

        <el-card class="info-card">
          <template #header>
            <span>功能说明</span>
          </template>
          <ul class="info-list">
            <li>支持多种图片格式</li>
            <li>AI智能识别和提取</li>
            <li>高质量输出结果</li>
            <li>快速处理速度</li>
          </ul>
        </el-card>

        <el-card class="stats-card">
          <template #header>
            <span>使用统计</span>
          </template>
          <div class="stats-item">
            <span>今日使用</span>
            <el-tag>0 次</el-tag>
          </div>
          <div class="stats-item">
            <span>总计使用</span>
            <el-tag type="success">0 次</el-tag>
          </div>
        </el-card>

        <el-button type="danger" size="large" class="w-full mb-2" @click="$router.push('/scores')">
          充值积分
        </el-button>
        <el-button size="large" class="w-full" @click="$router.push('/scores')">
          查看历史
        </el-button>
      </el-aside>
    </el-container>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { useUserStore } from '../stores/user'
import {
  MagicStick, Picture, Brush, Grid, Document, Tools,
  Upload, Loading, User, House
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
const currentFile = ref(null)

const handleMenuSelect = (index) => {
  activeMenu.value = index
}

const handleFileChange = (file) => {
  const rawFile = file.raw
  if (!rawFile) return

  if (rawFile.size > 20 * 1024 * 1024) {
    ElMessage.error('文件大小不能超过20MB')
    return
  }

  currentFile.value = rawFile
  const reader = new FileReader()
  reader.onload = (e) => {
    previewImage.value = e.target.result
  }
  reader.readAsDataURL(rawFile)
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
    formData.append('prompt', '')

    let endpoint = '/ai/extract-basic/'
    if (activeTab.value === 'standard') {
      endpoint = '/ai/extract-enhanced/'
    } else if (activeTab.value === 'enhanced') {
      endpoint = '/ai/extract-enhanced/'
    }

    const response = await api.post(endpoint, formData, {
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
    processingMessage.value = ''
  }
}

const downloadResult = () => {
  if (resultImage.value) {
    window.open(resultImage.value, '_blank')
  }
}
</script>

<style scoped>
.modern-layout {
  min-height: 100vh;
  background: #f5f7fa;
}

.top-header {
  background: white;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
  padding: 0;
}

.header-content {
  max-width: 1400px;
  margin: 0 auto;
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 20px;
}

.logo-section {
  display: flex;
  align-items: center;
  gap: 12px;
}

.logo-text {
  font-size: 20px;
  font-weight: 600;
  color: #303133;
}

.nav-menu {
  flex: 1;
  margin: 0 40px;
  border: none;
}

.header-actions {
  display: flex;
  align-items: center;
  gap: 12px;
}

.main-container {
  max-width: 1400px;
  margin: 20px auto;
  gap: 20px;
}

.sidebar {
  background: white;
  border-radius: 8px;
  overflow: hidden;
}

.work-area {
  padding: 0;
}

.work-card {
  height: 100%;
}

.upload-area {
  margin: 20px 0;
}

.upload-icon {
  font-size: 60px;
  color: #909399;
  margin-bottom: 16px;
}

.upload-text p {
  margin: 8px 0;
  color: #606266;
}

.upload-hint {
  font-size: 12px;
  color: #909399;
}

.preview-area,
.result-area {
  margin: 20px 0;
}

.preview-header,
.result-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
  font-weight: 500;
}

.preview-image,
.result-image {
  width: 100%;
  max-height: 400px;
  border-radius: 8px;
}

.processing-area {
  text-align: center;
  padding: 60px 0;
  color: #909399;
}

.action-bar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-top: 20px;
  padding-top: 20px;
  border-top: 1px solid #ebeef5;
}

.action-left,
.action-right {
  display: flex;
  align-items: center;
  gap: 8px;
}

.info-panel {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.user-card {
  text-align: center;
}

.user-info h3 {
  margin: 12px 0 4px;
  font-size: 18px;
}

.user-info p {
  color: #909399;
  font-size: 14px;
}

.info-list {
  list-style: none;
  padding: 0;
  margin: 0;
}

.info-list li {
  padding: 8px 0;
  color: #606266;
  font-size: 14px;
}

.info-list li::before {
  content: '• ';
  color: #409eff;
  font-weight: bold;
  margin-right: 8px;
}

.stats-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 0;
}

.w-full {
  width: 100%;
}

.mb-2 {
  margin-bottom: 8px;
}

.mb-4 {
  margin-bottom: 16px;
}
</style>
