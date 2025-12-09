<!--
  子非鱼AI平台首页
  作用：平台主页，介绍AI图像处理功能和服务
  功能：
  - Hero区域展示
  - 功能介绍
  - 功能特性卡片
  - 使用流程说明
  - 快速入口按钮
-->
<template>
  <div class="homepage">
    <!-- Hero Section -->
    <section class="hero-section relative overflow-hidden py-16 md:py-24">
      <div class="container mx-auto px-4 relative z-10">
        <div class="flex flex-col md:flex-row items-center justify-between gap-12">
          <div class="w-full md:w-1/2 space-y-6 text-center md:text-left">
            <h1 class="text-4xl md:text-5xl font-bold leading-tight">
              <span class="block text-white drop-shadow-lg">子非鱼AI平台</span>
              <span class="block mt-2 text-white drop-shadow-lg">智能图像处理解决方案</span>
            </h1>
            <p class="text-lg md:text-xl text-slate-100 max-w-lg">
              专业的AI图像处理平台，提供印花提取、矢量化、重绘等多种功能，满足您的创意需求。
            </p>
            <div class="flex flex-wrap gap-4 justify-center md:justify-start">
              <el-button type="primary" size="large" class="pulse-on-hover" @click="$router.push('/ai/extract-pattern')">
                <span class="flex items-center gap-2">
                  <el-icon><MagicStick /></el-icon>
                  开始使用
                </span>
              </el-button>
              <el-button size="large" @click="$router.push('/works')">
                <span class="flex items-center gap-2">
                  <el-icon><Picture /></el-icon>
                  浏览作品
                </span>
              </el-button>
            </div>
          </div>
          <div class="w-full md:w-1/2 relative">
            <div class="relative z-10 transform transition-transform duration-700 hover:scale-105">
              <div class="absolute -bottom-4 -right-4 bg-gradient-to-r from-primary-500 to-indigo-500 rounded-lg p-4 text-white shadow-lg">
                <div class="text-sm font-medium">已服务客户</div>
                <div class="text-2xl font-bold">10,000+</div>
              </div>
            </div>
          </div>
        </div>
      </div>
      <!-- 背景装饰 -->
      <div class="absolute top-0 left-0 w-full h-full pointer-events-none opacity-20 dark:opacity-10">
        <div class="absolute top-10 left-10 w-64 h-64 bg-primary-500 rounded-full filter blur-3xl"></div>
        <div class="absolute bottom-10 right-10 w-64 h-64 bg-indigo-500 rounded-full filter blur-3xl"></div>
      </div>
    </section>

    

    <!-- AI功能展示 -->
    <section class="ai-features py-16">
      <div class="container mx-auto px-4">
        <div class="text-center mb-12">
          <h2 class="text-3xl font-bold mb-4 text-slate-800 dark:text-slate-200">我们的AI功能</h2>
          <p class="text-lg text-slate-600 dark:text-slate-400 max-w-2xl mx-auto">
            多种AI图像处理功能，满足您的不同需求，让创作更加高效
          </p>
        </div>
        
        <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8">
          <div 
            v-for="feature in aiFeatures" 
            :key="feature.name"
            :class="[
              'feature-card glass-card p-6 rounded-2xl group transition-all duration-300',
              feature.available ? 'cursor-pointer' : 'feature-card--disabled'
            ]"
            @click="handleFeatureClick(feature)"
          >
            <div class="feature-icon-wrapper mb-6">
              <div class="feature-icon-bg" :class="`bg-${feature.color}`"></div>
              <el-icon :size="32" class="feature-icon"><component :is="feature.icon" /></el-icon>
            </div>
            
            <h3 class="text-xl font-bold mb-3 text-slate-700 dark:text-slate-300 group-hover:text-indigo-600 dark:group-hover:text-indigo-400 transition-colors duration-300">{{ feature.title }}</h3>
            <p class="text-slate-600 dark:text-slate-400 mb-4">{{ feature.description }}</p>
            
            <div class="flex items-center justify-between mt-4">
              <el-tag :type="feature.tagType || undefined" effect="light" class="text-sm py-1 px-3">
                {{ feature.available ? `消耗: ${feature.cost}积分` : '功能开发中' }}
              </el-tag>
              <el-button 
                text 
                class="group-hover:translate-x-1 transition-transform duration-300"
                :disabled="!feature.available"
              >
                {{ feature.available ? '立即使用' : '敬请期待' }}
                <el-icon class="ml-1"><ArrowRight /></el-icon>
              </el-button>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- Banner 广告 -->
    <section v-if="banners.length" class="container mx-auto px-4 my-12">
      <el-carousel height="400px" indicator-position="outside" arrow="hover" class="rounded-2xl overflow-hidden shadow-xl">
        <el-carousel-item v-for="banner in banners" :key="banner.id" class="overflow-hidden">
          <div
            class="w-full h-full relative cursor-pointer group"
            @click="handleAdClick(banner)"
          >
            <img 
              :src="banner.image_url" 
              :alt="banner.title" 
              class="w-full h-full object-cover transition-transform duration-700 group-hover:scale-105"
              @error="handleImageError"
            />
            <div class="absolute inset-0 bg-gradient-to-t from-black/70 to-transparent flex flex-col justify-end p-8">
              <div class="text-white space-y-3 max-w-2xl">
                <h3 class="text-3xl font-bold">{{ banner.title }}</h3>
                <p class="text-lg text-gray-200">{{ banner.description }}</p>
                <el-button type="primary" size="large" class="mt-4">
                  了解详情
                  <el-icon class="ml-2"><ArrowRight /></el-icon>
                </el-button>
              </div>
            </div>
          </div>
        </el-carousel-item>
      </el-carousel>
    </section>

    <!-- 使用流程 -->
    <section class="workflow-section py-16">
      <div class="container mx-auto px-4 workflow-glass">
        <div class="text-center mb-12">
          <h2 class="text-3xl font-bold mb-4 text-slate-800 dark:text-slate-200">简单三步，开始AI创作</h2>
          <p class="text-lg text-slate-600 dark:text-slate-400 max-w-2xl mx-auto">
            快速上手，轻松创作，让AI为您的设计提供强大支持
          </p>
        </div>
        
        <div class="grid grid-cols-1 md:grid-cols-3 gap-8">
          <div class="workflow-step text-center">
            <div class="step-number">1</div>
            <h3 class="text-xl font-bold mt-6 mb-3 text-slate-700 dark:text-slate-300">上传图片</h3>
            <p class="text-slate-600 dark:text-slate-400">
              上传您需要处理的图片，支持JPG、PNG等常见格式
            </p>
          </div>
          
          <div class="workflow-step text-center">
            <div class="step-number">2</div>
            <h3 class="text-xl font-bold mt-6 mb-3 text-slate-700 dark:text-slate-300">选择AI功能</h3>
            <p class="text-slate-600 dark:text-slate-400">
              根据需求选择合适的AI处理功能，设置相关参数
            </p>
          </div>
          
          <div class="workflow-step text-center">
            <div class="step-number">3</div>
            <h3 class="text-xl font-bold mt-6 mb-3 text-slate-700 dark:text-slate-300">获取结果</h3>
            <p class="text-slate-600 dark:text-slate-400">
              系统快速处理并生成结果，可直接下载使用
            </p>
          </div>
        </div>
        
        <div class="text-center mt-12">
          <el-button type="primary" size="large" @click="$router.push('/register')">
            <span class="flex items-center gap-2">
              <el-icon><UserFilled /></el-icon>
              立即注册，开始使用
            </span>
          </el-button>
        </div>
      </div>
    </section>

    <!-- 推荐活动 -->
    <section v-if="sidebarAds.length" class="container mx-auto px-4 py-16 bg-gray-50 dark:bg-gray-900/30 rounded-3xl my-8">
      <div class="text-center mb-12">
        <h2 class="text-3xl font-bold mb-4 text-slate-800 dark:text-slate-200">推荐活动</h2>
        <p class="text-lg text-slate-600 dark:text-slate-400 max-w-2xl mx-auto">
          最新活动与优惠信息，助您创作更多精彩作品
        </p>
      </div>
      
      <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8">
        <div
          v-for="ad in sidebarAds"
          :key="ad.id"
          class="bg-white dark:bg-gray-800 rounded-2xl overflow-hidden shadow-lg hover:shadow-2xl transition-all duration-300 cursor-pointer hover:-translate-y-2"
          @click="handleAdClick(ad)"
        >
          <div class="relative overflow-hidden h-48">
            <img 
              :src="ad.image_url" 
              :alt="ad.title" 
              class="w-full h-full object-cover transition-transform duration-700 hover:scale-110"
              @error="handleImageError"
            />
            <div class="absolute top-4 right-4 bg-primary-500 text-white text-xs font-bold px-3 py-1 rounded-full">
              限时活动
            </div>
          </div>
          
          <div class="p-6">
            <h3 class="text-xl font-bold mb-2 line-clamp-1 text-slate-700 dark:text-slate-300">{{ ad.title }}</h3>
            <p class="text-slate-600 dark:text-slate-400 mb-4 line-clamp-2">{{ ad.description }}</p>
            
            <div class="flex items-center justify-between">
              <span class="text-sm text-slate-500 dark:text-slate-400">
                <el-icon><Calendar /></el-icon>
                {{ new Date().toLocaleDateString() }}
              </span>
              <el-button text type="primary" class="flex items-center">
                查看详情
                <el-icon class="ml-1"><ArrowRight /></el-icon>
              </el-button>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- 用户评价 -->
    <section class="testimonials py-16">
      <div class="container mx-auto px-4">
        <div class="text-center mb-12">
          <h2 class="text-3xl font-bold mb-4 text-slate-800 dark:text-slate-200">用户评价</h2>
          <p class="text-lg text-slate-600 dark:text-slate-400 max-w-2xl mx-auto">
            来自真实用户的使用体验和评价
          </p>
        </div>
        
        <el-carousel :interval="5000" type="card" height="300px">
          <el-carousel-item v-for="testimonial in testimonials" :key="testimonial.id">
            <div class="testimonial-card h-full flex flex-col justify-between p-8 glass-card">
              <div>
                <div class="flex items-center mb-4">
                  <div v-for="i in 5" :key="i" class="text-yellow-400 mr-1">
                    <el-icon><Star /></el-icon>
                  </div>
                </div>
                <p class="text-lg italic mb-6 text-slate-700 dark:text-slate-300">{{ testimonial.content }}</p>
              </div>
              <div class="flex items-center">
                <div class="w-12 h-12 rounded-full bg-gradient-to-br from-primary-500 to-indigo-500 flex items-center justify-center text-white font-bold text-xl mr-4">
                  {{ testimonial.name.charAt(0) }}
                </div>
                <div>
                  <h4 class="font-bold text-slate-700 dark:text-slate-300">{{ testimonial.name }}</h4>
                  <p class="text-sm text-slate-600 dark:text-slate-400">{{ testimonial.title }}</p>
                </div>
              </div>
            </div>
          </el-carousel-item>
        </el-carousel>
      </div>
    </section>

    <!-- 统计数据 -->
    <section class="stats-section py-16">
      <div class="container mx-auto px-4">
        <div class="grid grid-cols-2 md:grid-cols-4 gap-8 text-center">
          <div class="glass-card p-6 rounded-2xl">
            <div class="text-4xl font-bold gradient-text-primary mb-2">100万+</div>
            <div class="text-slate-600 dark:text-slate-400">处理图像</div>
          </div>
          <div class="glass-card p-6 rounded-2xl">
            <div class="text-4xl font-bold gradient-text-primary mb-2">50,000+</div>
            <div class="text-slate-600 dark:text-slate-400">注册用户</div>
          </div>
          <div class="glass-card p-6 rounded-2xl">
            <div class="text-4xl font-bold gradient-text-primary mb-2">99.9%</div>
            <div class="text-slate-600 dark:text-slate-400">服务可用性</div>
          </div>
          <div class="glass-card p-6 rounded-2xl">
            <div class="text-4xl font-bold gradient-text-primary mb-2">4.9/5</div>
            <div class="text-slate-600 dark:text-slate-400">用户评分</div>
          </div>
        </div>
      </div>
    </section>

    <!-- CTA区域 -->
    <section class="cta-section py-16 bg-gradient-to-r from-primary-500/20 to-indigo-500/20">
      <div class="container mx-auto px-4 text-center">
        <h2 class="text-3xl font-bold mb-6 text-slate-800 dark:text-slate-200">准备好开始您的AI创作之旅了吗？</h2>
        <p class="text-lg text-slate-600 dark:text-slate-400 max-w-2xl mx-auto mb-8">
          立即注册账号，获得免费积分，体验AI图像处理的强大功能
        </p>
        <div class="flex flex-wrap justify-center gap-4">
          <el-button type="primary" size="large" @click="$router.push('/register')">
            <span class="flex items-center gap-2">
              <el-icon><UserFilled /></el-icon>
              免费注册
            </span>
          </el-button>
          <el-button size="large" @click="$router.push('/ai/extract-basic')">
            <span class="flex items-center gap-2">
              <el-icon><MagicStick /></el-icon>
              了解更多
            </span>
          </el-button>
        </div>
      </div>
    </section>
  </div>
</template>

<script setup>
import { ref, onMounted, markRaw } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import {
  Picture,
  MagicStick,
  Connection,
  Brush,
  Files,
  VideoPlay,
  ArrowRight,
  Star,
  UserFilled,
  Calendar
} from '@element-plus/icons-vue'
import api from '../api'

const router = useRouter()
const banners = ref([])
const sidebarAds = ref([])

// AI功能列表
const aiFeatures = ref([
  {
    name: 'extract-basic',
    title: '普通版提取',
    description: '使用Sora进行基础图像提取，适合简单图案处理',
    icon: markRaw(Picture),
    color: 'blue-500',
    cost: 3,
    path: '/ai/extract-basic',
    tagType: undefined,
    available: true
  },
  {
    name: 'extract-premium',
    title: '进阶版提取',
    description: '使用Vision批量生成图像，支持多图对比选择',
    icon: markRaw(MagicStick),
    color: 'purple-500',
    cost: '3-10',
    path: '/ai/extract-premium',
    tagType: 'warning',
    available: true
  },
  {
    name: 'extract-enhanced',
    title: '增强版提取',
    description: '使用RunningHub高级提取，适合复杂图案处理',
    icon: markRaw(Connection),
    color: 'indigo-500',
    cost: 10,
    path: '/ai/extract-enhanced',
    tagType: 'info',
    available: true
  },
  {
    name: 'seamless',
    title: 'AI接回位',
    description: '四方连续图案处理，适合创建无缝拼接的图案',
    icon: markRaw(Brush),
    color: 'green-500',
    cost: 5,
    path: '/ai/seamless',
    tagType: 'success',
    available: true
  },
  {
    name: 'vectorize',
    title: 'AI矢量化',
    description: '将图片转换为矢量图，适合印花设计和大尺寸印制',
    icon: markRaw(Files),
    color: 'orange-500',
    cost: 15,
    path: '/ai/vectorize',
    tagType: 'warning',
    available: true
  },
  {
    name: 'repaint',
    title: 'AI重绘',
    description: '使用Ultra进行图像重绘和增强，提升图像质量',
    icon: markRaw(VideoPlay),
    color: 'red-500',
    cost: 20,
    path: '/ai/repaint',
    tagType: 'danger',
    available: true
  }
])

// 用户评价
const testimonials = ref([
  {
    id: 1,
    name: '张先生',
    title: '服装设计师',
    content: '子非鱼AI平台的印花提取功能非常强大，帮我节省了大量时间，提取效果比我之前用的工具好太多了！'
  },
  {
    id: 2,
    name: '李女士',
    title: '平面设计师',
    content: 'AI矢量化功能真的很赞，可以快速将我的手绘草图转换成矢量图，大大提高了工作效率。'
  },
  {
    id: 3,
    name: '王先生',
    title: '纺织品制造商',
    content: '四方连续功能解决了我们长期以来的痛点，现在制作无缝拼接的图案变得非常简单，强烈推荐！'
  }
])

// 跳转到功能页面
const handleFeatureClick = (feature) => {
  if (!feature?.available) {
    ElMessage.info('功能升级中，敬请期待')
    return
  }
  router.push(feature.path)
}

// 获取广告数据
const fetchAds = async () => {
  try {
    const [bannerRes, sidebarRes] = await Promise.all([
      api.get('/ads/list/', { params: { position: 'home_banner', limit: 5 } }),
      api.get('/ads/list/', { params: { position: 'home_sidebar', limit: 6 } })
    ])
    banners.value = Array.isArray(bannerRes.data) ? bannerRes.data : bannerRes.data?.results || []
    sidebarAds.value = Array.isArray(sidebarRes.data) ? sidebarRes.data : sidebarRes.data?.results || []
  } catch (error) {
    console.error('加载广告失败', error)
  }
}

// 处理图片加载错误
const handleImageError = (event) => {
  // 设置一个占位图或隐藏图片
  event.target.style.display = 'none'
  console.error('图片加载失败:', event.target.src)
}

// 处理广告点击
const handleAdClick = async (ad) => {
  try {
    const res = await api.get(`/ads/${ad.id}/click/`)
    const link = res.data?.data?.link_url || ad.link_url
    if (link) {
      window.open(link, '_blank')
    } else {
      ElMessage({
        message: '该广告未配置跳转链接',
        type: 'info',
        duration: 2000
      })
    }
  } catch (error) {
    ElMessage({
      message: '跳转失败，请稍后再试',
      type: 'error',
      duration: 2000
    })
  }
}

onMounted(() => {
  fetchAds()
})
</script>

<style scoped>
/* 功能卡片样式 */
.feature-icon-wrapper {
  position: relative;
  width: 64px;
  height: 64px;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-bottom: 1.5rem;
}

.feature-icon-bg {
  position: absolute;
  width: 100%;
  height: 100%;
  border-radius: 16px;
  opacity: 0.15;
  transform: rotate(-5deg) scale(0.9);
  transition: all 0.3s ease;
}

/* 悬停时图标背景动画 */
.feature-card:hover .feature-icon-bg {
  transform: rotate(0deg) scale(1);
  opacity: 0.25;
}

.feature-icon {
  position: relative;
  z-index: 1;
  color: var(--text-primary);
  transition: all 0.3s ease;
}

/* 悬停时图标放大 */
.feature-card:hover .feature-icon {
  transform: scale(1.1);
}

.feature-card--disabled {
  cursor: not-allowed;
  opacity: 0.7;
}

.feature-card--disabled .feature-icon-bg,
.feature-card--disabled .feature-icon {
  opacity: 0.4;
  transform: none;
}

/* 工作流程步骤 */
.workflow-step {
  position: relative;
  padding: 20px;
}

.step-number {
  width: 60px;
  height: 60px;
  background: var(--btn-primary-bg);
  color: white;
  border-radius: 50%;
  font-size: 24px;
  font-weight: bold;
  display: flex;
  align-items: center;
  justify-content: center;
  margin: 0 auto;
  position: relative;
  z-index: 1;
  box-shadow: 0 10px 20px rgba(0, 0, 0, 0.1);
}

.workflow-step:not(:last-child)::after {
  content: '';
  position: absolute;
  top: 30px;
  right: -30px;
  width: 60px;
  height: 2px;
  background: var(--border-color);
  display: none;
}

@media (min-width: 768px) {
  .workflow-step:not(:last-child)::after {
    display: block;
  }
}

/* 使用流程区域毛玻璃容器 */
.workflow-glass {
  border-radius: 24px;
  padding: 32px 28px;
  background: rgba(255, 255, 255, 0.78);
  backdrop-filter: blur(22px);
  -webkit-backdrop-filter: blur(22px);
  box-shadow: 0 18px 45px rgba(148, 163, 184, 0.55);
  border: 1px solid rgba(255, 255, 255, 0.8);
}

/* 玻璃卡片 - 移除悬停放大效果 */
.glass-card {
  background: var(--bg-card);
  backdrop-filter: blur(16px);
  -webkit-backdrop-filter: blur(16px);
  border: 1px solid var(--border-color);
  border-radius: 16px;
  box-shadow: 0 4px 24px var(--shadow-color);
  transition: all 0.3s ease;
}

/* 功能卡片悬停放大效果 */
.feature-card.glass-card:hover {
  transform: scale(1.05);
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.15);
}

/* 移除悬浮提升效果 */
/* .hover-lift {
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
}

.hover-lift:hover {
  transform: translateY(-5px);
  box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.1), 0 10px 10px -5px rgba(0, 0, 0, 0.04);
} */

/* 渐变文字 */
.gradient-text-primary {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

/* 橙色渐变文字 */
.gradient-text-orange {
  background: linear-gradient(135deg, #fb923c 0%, #f97316 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

/* 颜色类定义 */
.bg-blue-500 {
  background: #3b82f6;
}

.bg-purple-500 {
  background: #8b5cf6;
}

.bg-indigo-500 {
  background: #6366f1;
}

.bg-green-500 {
  background: #10b981;
}

.bg-orange-500 {
  background: #f59e0b;
}

.bg-red-500 {
  background: #ef4444;
}

.bg-primary-500 {
  background: #667eea;
}

/* 轮播样式 */
:deep(.el-carousel__item) {
  border-radius: 16px;
}

:deep(.el-carousel__mask) {
  border-radius: 16px;
}

/* Banner 轮播图样式 */
:deep(.el-carousel__indicators) {
  transform: translateY(1rem);
}

:deep(.el-carousel__indicator.is-active button) {
  background-color: var(--el-color-primary);
}

:deep(.el-carousel__button) {
  width: 10px;
  height: 10px;
  border-radius: 50%;
  background-color: rgba(255, 255, 255, 0.6);
}

/* 文本截断 */
.line-clamp-1 {
  display: -webkit-box;
  -webkit-line-clamp: 1;
  line-clamp: 1;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.line-clamp-2 {
  display: -webkit-box;
  -webkit-line-clamp: 2;
  line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

/* 响应式调整 */
@media (max-width: 768px) {
  .feature-icon-wrapper {
    width: 56px;
    height: 56px;
  }
  
  .step-number {
    width: 50px;
    height: 50px;
    font-size: 20px;
  }
}
</style>
