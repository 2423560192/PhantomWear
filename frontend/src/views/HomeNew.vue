<!--
  星空风格首页
  作用：展示平台首页，使用星空背景动画效果
  功能：
  - 星空背景动画
  - 顶部导航菜单
  - Hero区域展示
  - 功能特性介绍
  - 用户登录/注册入口
-->
<template>
  <div class="min-h-screen relative">
    <!-- 星空背景效果 -->
    <div class="stars" ref="starsContainer"></div>
    <div class="glow-orb glow-orb-1"></div>
    <div class="glow-orb glow-orb-2"></div>

    <!-- 顶部导航栏 -->
    <header class="glass-effect border-b border-white/10 relative z-10">
      <div class="max-w-7xl mx-auto px-6 py-4">
        <div class="flex items-center justify-between">
          <!-- Logo -->
          <div class="flex items-center space-x-3">
            <div class="w-10 h-10 rounded-full bg-gradient-to-br from-blue-500 to-purple-600 flex items-center justify-center">
              <span class="text-white font-bold text-lg">神</span>
            </div>
            <h1 class="text-2xl font-bold text-white">神机AI</h1>
          </div>

          <!-- 导航菜单 -->
          <nav class="hidden md:flex items-center space-x-2">
            <button class="px-6 py-2 rounded-lg text-white/80 hover:text-white hover:bg-white/10 transition-all">
              方案制作
            </button>
            <button class="px-6 py-2 rounded-lg text-white/80 hover:text-white hover:bg-white/10 transition-all">
              神经搜索
            </button>
            <button class="px-6 py-2 rounded-lg text-white/80 hover:text-white hover:bg-white/10 transition-all">
              神机统治
            </button>
            <button class="px-6 py-2 rounded-lg text-white/80 hover:text-white hover:bg-white/10 transition-all">
              编辑管理
            </button>
            <button class="px-6 py-2 rounded-lg text-white/80 hover:text-white hover:bg-white/10 transition-all">
              以图搜图
            </button>
          </nav>

          <!-- 右侧按钮 -->
          <div class="flex items-center space-x-3">
            <button class="px-4 py-2 rounded-lg bg-white/10 text-white/80 hover:bg-white/20 transition-all flex items-center space-x-2">
              <el-icon><House /></el-icon>
              <span>社区</span>
            </button>
            <button class="px-4 py-2 rounded-lg bg-white/10 text-white/80 hover:bg-white/20 transition-all flex items-center space-x-2">
              <el-icon><User /></el-icon>
              <span v-if="userStore.isAuthenticated">{{ userStore.user?.username }}</span>
              <span v-else>登录</span>
            </button>
            <button class="gradient-btn-orange px-6 py-2 rounded-lg font-medium">
              充力卡
            </button>
          </div>
        </div>
      </div>
    </header>

    <!-- 主内容区 -->
    <div class="flex max-w-7xl mx-auto px-6 py-6 gap-6 relative z-10">
      <!-- 左侧功能菜单 -->
      <aside class="w-24 flex-shrink-0">
        <div class="glass-card p-3 space-y-3">
          <button
            v-for="feature in features"
            :key="feature.name"
            :class="['sidebar-btn w-full', { 'active': activeFeature === feature.name }]"
            @click="selectFeature(feature)"
          >
            {{ feature.title }}
          </button>
        </div>
      </aside>

      <!-- 中间工作区 -->
      <main class="flex-1">
        <div class="glass-card p-6 min-h-[600px]">
          <!-- 标签页 -->
          <div class="flex items-center space-x-4 mb-6 border-b border-white/10 pb-4">
            <button
              v-for="tab in tabs"
              :key="tab.id"
              :class="['px-4 py-2 rounded-lg transition-all', 
                activeTab === tab.id 
                  ? 'bg-blue-500/20 text-blue-400 border border-blue-500/30' 
                  : 'text-white/60 hover:text-white/80'
              ]"
              @click="activeTab = tab.id"
            >
              {{ tab.name }}
            </button>
          </div>

          <!-- 提示文本 -->
          <div v-if="activeTab === 'extract'" class="mb-6">
            <p class="text-white/60 text-sm">
              印花文件不能小于1M，不能超过20M，最高分辨率7000 x 7000 px，仅支持JPG和PNG格式，不支持CMYK模式
            </p>
          </div>

          <!-- 上传区域 -->
          <div class="upload-area mb-6" @click="triggerUpload">
            <input
              ref="fileInput"
              type="file"
              class="hidden"
              accept="image/*"
              @change="handleFileChange"
            />
            <div class="flex flex-col items-center justify-center space-y-4">
              <el-icon :size="64" class="text-white/40">
                <Upload />
              </el-icon>
              <div class="text-center">
                <p class="text-white/80 text-lg mb-2">单击上传或拖拽图片到此处</p>
                <p class="text-white/40 text-sm">
                  支持JPG、PNG格式，最大20MB
                </p>
              </div>
            </div>
          </div>

          <!-- 预览区域 -->
          <div v-if="uploadedImage" class="glass-card p-4 mb-6">
            <div class="flex items-center justify-between mb-3">
              <span class="text-white/80">输入图像</span>
              <button @click="clearImage" class="text-red-400 hover:text-red-300 text-sm">
                清除
              </button>
            </div>
            <img :src="uploadedImage" alt="上传的图片" class="w-full h-auto rounded-lg" />
          </div>

          <!-- 结果展示区 -->
          <div v-if="!uploadedImage && !processing" class="flex flex-col items-center justify-center py-20">
            <el-icon :size="80" class="text-white/20 mb-4">
              <Picture />
            </el-icon>
            <p class="text-white/40 text-lg">单击上传，预览或拖拽1个AI提取的图片</p>
            <p class="text-white/30 text-sm mt-2">
              支持JPG、PNG、JPEG、WEBP、BMP、TIFF、ICO、HDR、EXR、HEIC、HEIF格式的图片
            </p>
          </div>

          <!-- 处理中 -->
          <div v-if="processing" class="flex flex-col items-center justify-center py-20">
            <el-icon :size="60" class="text-blue-400 mb-4 animate-spin">
              <Loading />
            </el-icon>
            <p class="text-white/80 text-lg">正在处理中...</p>
            <p class="text-white/40 text-sm mt-2">{{ processingMessage }}</p>
          </div>
        </div>

        <!-- 底部操作栏 -->
        <div class="glass-card p-4 mt-4 flex items-center justify-between">
          <div class="flex items-center space-x-4">
            <button class="text-white/60 hover:text-white/80 transition-all text-sm">
              图库
            </button>
            <span class="text-white/40">|</span>
            <button class="text-white/60 hover:text-white/80 transition-all text-sm">
              模型
            </button>
            <span class="text-white/40">|</span>
            <button class="text-white/60 hover:text-white/80 transition-all text-sm">
              预设
            </button>
          </div>

          <div class="flex items-center space-x-3">
            <button class="px-6 py-2 rounded-lg bg-white/10 text-white/80 hover:bg-white/20 transition-all">
              重置
            </button>
            <button
              class="gradient-btn px-8 py-2 rounded-lg font-medium flex items-center space-x-2"
              @click="processImage"
              :disabled="!uploadedImage || processing"
            >
              <el-icon><MagicStick /></el-icon>
              <span>一键生成</span>
            </button>
          </div>
        </div>
      </main>

      <!-- 右侧信息面板 -->
      <aside class="w-80 flex-shrink-0">
        <div class="glass-card p-6 space-y-6">
          <!-- 用户信息 -->
          <div class="text-center pb-6 border-b border-white/10">
            <div class="w-16 h-16 rounded-full bg-gradient-to-br from-blue-500 to-purple-600 mx-auto mb-3 flex items-center justify-center">
              <el-icon :size="32" class="text-white">
                <User />
              </el-icon>
            </div>
            <h3 class="text-white font-medium mb-1">
              {{ userStore.user?.username || '游客' }}
            </h3>
            <p class="text-white/60 text-sm">
              积分: {{ userStore.user?.count || 0 }}
            </p>
          </div>

          <!-- 功能说明 -->
          <div>
            <h4 class="text-white font-medium mb-3">功能说明</h4>
            <div class="space-y-2 text-sm text-white/60">
              <p>• 支持多种图片格式</p>
              <p>• AI智能识别和提取</p>
              <p>• 高质量输出结果</p>
              <p>• 快速处理速度</p>
            </div>
          </div>

          <!-- 使用统计 -->
          <div>
            <h4 class="text-white font-medium mb-3">使用统计</h4>
            <div class="space-y-3">
              <div class="flex items-center justify-between">
                <span class="text-white/60 text-sm">今日使用</span>
                <span class="text-white font-medium">0 次</span>
              </div>
              <div class="flex items-center justify-between">
                <span class="text-white/60 text-sm">总计使用</span>
                <span class="text-white font-medium">0 次</span>
              </div>
            </div>
          </div>

          <!-- 快捷操作 -->
          <div class="pt-4 border-t border-white/10">
            <button class="w-full gradient-btn-orange py-3 rounded-lg font-medium mb-3" @click="$router.push('/scores')">
              充值积分
            </button>
            <button class="w-full px-4 py-3 rounded-lg bg-white/10 text-white/80 hover:bg-white/20 transition-all" @click="$router.push('/scores')">
              查看历史记录
            </button>
          </div>
        </div>
      </aside>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { useUserStore } from '../stores/user'
import {
  House,
  User,
  Upload,
  Picture,
  MagicStick,
  Loading
} from '@element-plus/icons-vue'

const router = useRouter()
const userStore = useUserStore()

const starsContainer = ref(null)
const fileInput = ref(null)
const uploadedImage = ref(null)
const processing = ref(false)
const processingMessage = ref('')
const activeFeature = ref('extract')
const activeTab = ref('extract')

const features = ref([
  { name: 'extract', title: '印花提取', path: '/ai/extract-basic' },
  { name: 'purify', title: '台清提纯', path: '/ai/extract-enhanced' },
  { name: 'draw', title: 'AI绘画', path: '/ai/repaint' },
  { name: 'seamless', title: '无缝重构', path: '/ai/seamless' },
  { name: 'vector', title: '矢量重构', path: '/ai/vectorize' },
  { name: 'repair', title: '生态修复', path: '/ai/extract-banana' },
  { name: 'expand', title: '水中扩展', path: '/ai/extract-banana' },
  { name: 'mine', title: '图案矿库', path: '/works' },
  { name: 'style', title: '风格转换', path: '/ai/repaint' }
])

const tabs = ref([
  { id: 'extract', name: '极速版' },
  { id: 'standard', name: '标准版' },
  { id: 'enhanced', name: '增强版' }
])

// 创建星空效果
const createStars = () => {
  if (!starsContainer.value) return
  
  const count = 100
  for (let i = 0; i < count; i++) {
    const star = document.createElement('div')
    star.className = 'star'
    star.style.left = `${Math.random() * 100}%`
    star.style.top = `${Math.random() * 100}%`
    star.style.animationDelay = `${Math.random() * 3}s`
    star.style.opacity = Math.random() * 0.5 + 0.3
    starsContainer.value.appendChild(star)
  }
}

const selectFeature = (feature) => {
  activeFeature.value = feature.name
  // 可以在这里切换不同的功能
}

const triggerUpload = () => {
  fileInput.value?.click()
}

const handleFileChange = (event) => {
  const file = event.target.files[0]
  if (!file) return

  // 验证文件大小
  if (file.size > 20 * 1024 * 1024) {
    ElMessage.error('文件大小不能超过20MB')
    return
  }

  // 验证文件类型
  if (!file.type.startsWith('image/')) {
    ElMessage.error('请上传图片文件')
    return
  }

  // 读取文件并预览
  const reader = new FileReader()
  reader.onload = (e) => {
    uploadedImage.value = e.target.result
  }
  reader.readAsDataURL(file)
}

const clearImage = () => {
  uploadedImage.value = null
  if (fileInput.value) {
    fileInput.value.value = ''
  }
}

const processImage = async () => {
  if (!uploadedImage.value) {
    ElMessage.warning('请先上传图片')
    return
  }

  if (!userStore.isAuthenticated) {
    ElMessage.warning('请先登录')
    router.push('/login')
    return
  }

  processing.value = true
  processingMessage.value = '正在上传图片...'

  try {
    // 这里调用实际的API
    // 根据activeFeature和activeTab选择不同的处理方式
    await new Promise(resolve => setTimeout(resolve, 2000))
    
    ElMessage.success('处理完成')
  } catch (error) {
    ElMessage.error('处理失败: ' + error.message)
  } finally {
    processing.value = false
    processingMessage.value = ''
  }
}

onMounted(() => {
  createStars()
})
</script>

<style scoped>
/* 组件特定样式 */
.animate-spin {
  animation: spin 1s linear infinite;
}

@keyframes spin {
  from {
    transform: rotate(0deg);
  }
  to {
    transform: rotate(360deg);
  }
}
</style>
