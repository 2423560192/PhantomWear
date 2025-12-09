<!--
  作品详情页面
  作用：展示单个作品的详细信息
  功能：
  - 作品图片/视频展示
  - 作品基本信息（标题、描述、作者等）
  - 收藏/取消收藏
  - 分享功能
  - 作者其他作品推荐
-->
<template>
  <div v-loading="loading" class="work-detail-page">
    <div v-if="work" class="detail-container">
      <!-- 左侧：作品展示区 -->
      <div class="work-display">
        <div class="work-media-wrapper">
          <img 
            v-if="work.cover_url" 
            :src="work.cover_url" 
            :alt="work.title"
            class="work-media"
          />
          <!-- 视频播放控制（如果有视频） -->
          <div v-if="work.video_url" class="video-controls">
            <el-icon class="play-icon" @click="togglePlay">
              <VideoPlay />
            </el-icon>
          </div>
        </div>
      </div>

      <!-- 右侧：详情信息区 -->
      <div class="work-info-panel">
        <!-- 头部信息 -->
        <div class="info-header">
          <div class="header-top">
            <el-icon class="close-icon" @click="goBack">
              <Close />
            </el-icon>
            <div class="author-info">
              <div class="author-avatar">
                {{ work.author?.username?.slice(0, 1)?.toUpperCase() || 'U' }}
              </div>
              <div class="author-details">
                <div class="author-name">{{ work.author?.username || '未知用户' }}</div>
                <div class="post-date">{{ formatDate(work.created_at) }}</div>
              </div>
            </div>
            <div class="header-actions">
              <el-button 
                circle
                @click.stop="toggleFavorite"
                :class="['action-btn', 'favorite-btn', { 'is-favorited': work.is_favorited }]"
              >
                <el-icon>
                  <StarFilled v-if="work.is_favorited" />
                  <Star v-else />
                </el-icon>
              </el-button>
              <el-button 
                :type="work.is_liked ? 'danger' : 'default'"
                circle
                @click.stop="toggleLike"
                class="action-btn"
              >
                <el-icon>
                  <GoodsFilled v-if="work.is_liked" />
                  <Goods v-else />
                </el-icon>
              </el-button>
              <span class="like-count">{{ work.likes_count || 0 }}</span>
            </div>
          </div>
          
          <div class="content-badge">
            <span>|</span>
            <span>内容由AI生成</span>
          </div>
        </div>

        <!-- 作品标题和描述 -->
        <div class="work-content">
          <h1 class="work-title">{{ work.title }}</h1>
          <p class="work-description" v-if="work.description">
            {{ work.description }}
          </p>
        </div>

        <!-- 提示词信息 -->
        <div class="prompt-section" v-if="work.prompt || work.tags?.length">
          <div class="section-title">作品提示词</div>
          <div class="prompt-text" v-if="work.prompt">
            {{ work.prompt }}
          </div>
          <div class="work-tags" v-if="work.tags?.length">
            <el-tag 
              v-for="tag in work.tags" 
              :key="tag"
              class="tag-item"
              effect="dark"
            >
              {{ tag }}
            </el-tag>
          </div>
        </div>

        <!-- 作品参数 -->
        <div class="work-params" v-if="work.ai_type || work.category">
          <div class="param-item" v-if="work.ai_type">
            <span class="param-label">AI类型：</span>
            <el-tag size="small" type="info">{{ work.ai_type }}</el-tag>
          </div>
          <div class="param-item" v-if="work.category">
            <span class="param-label">分类：</span>
            <el-tag size="small" type="info">{{ work.category }}</el-tag>
          </div>
          <div class="param-item" v-if="work.duration">
            <span class="param-label">时长：</span>
            <el-tag size="small" type="info">{{ work.duration }}s</el-tag>
          </div>
          <div class="param-item" v-if="work.aspect_ratio">
            <span class="param-label">比例：</span>
            <el-tag size="small" type="info">{{ work.aspect_ratio }}</el-tag>
          </div>
        </div>

        <!-- 操作按钮 -->
        <div class="action-section">
          <el-button 
            type="primary" 
            size="large"
            class="make-similar-btn"
            @click="handleMakeSimilar"
          >
            <el-icon class="mr-1"><MagicStick /></el-icon>
            做同款
          </el-button>
          <el-button 
            type="success" 
            size="large"
            class="download-btn"
            @click="handlePurchaseOrDownload"
            :disabled="isDownloadButtonDisabled"
          >
            <el-icon class="mr-1"><Download /></el-icon>
            {{ work.can_download ? '下载作品' : work.price > 0 ? `购买 ${work.price} 积分` : '免费下载' }}
          </el-button>
        </div>

        <!-- 统计信息 -->
        <div class="stats-section">
          <div class="stat-item">
            <el-icon><View /></el-icon>
            <span>浏览 {{ work.view_count || 0 }}</span>
          </div>
          <div class="stat-item">
            <el-icon><GoodsFilled /></el-icon>
            <span>点赞 {{ work.likes_count || 0 }}</span>
          </div>
          <div class="stat-item">
            <el-icon><Star /></el-icon>
            <span>收藏 {{ work.favorites_count || 0 }}</span>
          </div>
          <div class="stat-item">
            <el-icon><ShoppingCart /></el-icon>
            <span>购买 {{ work.purchase_count || 0 }}</span>
          </div>
        </div>

        <!-- 下载提示 -->
        <div v-if="work.can_download && work.download_url" class="download-notice">
          <el-alert
            type="success"
            :closable="false"
            show-icon
          >
            <template #title>
              <span>下载链接已解锁</span>
            </template>
          </el-alert>
        </div>
      </div>
    </div>

    <el-empty v-else description="未找到作品" />
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { 
  Goods,
  GoodsFilled,
  Star, 
  StarFilled,
  Close, 
  VideoPlay, 
  MagicStick,
  Download,
  View,
  ShoppingCart
} from '@element-plus/icons-vue'
import dayjs from 'dayjs'
import api from '../../api'
import { useUserStore } from '../../stores/user'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()

const work = ref(null)
const loading = ref(false)
const isPlaying = ref(false)

// 计算按钮是否应该被禁用
const isDownloadButtonDisabled = computed(() => {
  if (!work.value) return false
  // 作者可以直接下载，不应该被禁用
  if (work.value.is_owner) return false
  // 其他情况都不禁用，让下载函数处理逻辑
  return false
})

const formatDate = value => {
  return value ? dayjs(value).format('YYYY-MM-DD') : '-'
}

const fetchWork = async () => {
  const id = route.params.id
  loading.value = true
  try {
    const res = await api.get(`/works/${id}/`)
    work.value = {
      ...res.data,
      tags: Array.isArray(res.data.tags) ? res.data.tags : (res.data.tags ? [res.data.tags] : []),
      current_user: userStore.user?.id,
      author_id: res.data.author?.id
    }
  } catch (error) {
    ElMessage.error('获取作品详情失败')
  } finally {
    loading.value = false
  }
}

const ensureLogin = async () => {
  if (userStore.isAuthenticated) return true
  try {
    await ElMessageBox.confirm('需要登录后才能操作，是否前往登录页？', '提示', {
      confirmButtonText: '前往登录',
      cancelButtonText: '取消',
      type: 'warning'
    })
    router.push('/login')
  } catch (e) {
    // 用户取消，无需处理
  }
  return false
}

const handlePurchaseOrDownload = async () => {
  if (!work.value) return
  
  // 如果是作者，直接允许下载
  if (work.value.is_owner) {
    downloadWork()
    return
  }
  
  if (!work.value.can_download) {
    const ok = await ensureLogin()
    if (!ok) return
    
    try {
      const res = await api.post('/transactions/purchase/', {
        work_id: work.value.id
      })
      ElMessage.success(res.data.message || '购买成功')
      await fetchWork()
      // 更新用户积分
      if (res.data?.data?.balance !== undefined && userStore.user) {
        userStore.user.count = res.data.data.balance
      }
    } catch (error) {
      let errorMessage = '购买失败，请稍后再试'
      
      if (error.response?.data) {
        const data = error.response.data
        // 处理不同的错误格式
        if (data.message) {
          errorMessage = data.message
        } else if (data.detail) {
          errorMessage = data.detail
        } else if (data.work_id) {
          // 处理字段验证错误
          errorMessage = Array.isArray(data.work_id) ? data.work_id[0] : data.work_id
        } else if (data.non_field_errors) {
          errorMessage = Array.isArray(data.non_field_errors) ? data.non_field_errors[0] : data.non_field_errors
        } else if (typeof data === 'string') {
          errorMessage = data
        }
      }
      
      ElMessage.error(errorMessage)
    }
  } else {
    downloadWork()
  }
}

const downloadWork = async () => {
  if (!work.value) return
  try {
    // 先获取下载token
    const res = await api.post(`/works/${work.value.id}/download/`)
    if (res.data?.success && res.data?.data?.download_url) {
      const downloadUrl = res.data.data.download_url
      
      // 使用 fetch 获取文件内容，确保直接下载而不是打开新标签页
      try {
        const fileResponse = await fetch(downloadUrl)
        if (!fileResponse.ok) {
          throw new Error('下载失败')
        }
        
        const blob = await fileResponse.blob()
        const url = window.URL.createObjectURL(blob)
        
        // 从 URL 或 Content-Disposition 头获取文件名
        let filename = work.value.title || '作品'
        const contentDisposition = fileResponse.headers.get('Content-Disposition')
        if (contentDisposition) {
          const filenameMatch = contentDisposition.match(/filename[^;=\n]*=((['"]).*?\2|[^;\n]*)/)
          if (filenameMatch && filenameMatch[1]) {
            filename = filenameMatch[1].replace(/['"]/g, '')
            // 处理 URL 编码的文件名
            try {
              filename = decodeURIComponent(filename)
            } catch (e) {
              // 如果解码失败，使用原始文件名
            }
          }
        } else {
          // 如果没有 Content-Disposition，尝试从 URL 获取扩展名
          const urlPath = new URL(downloadUrl).pathname
          const ext = urlPath.substring(urlPath.lastIndexOf('.'))
          if (ext && ext.length < 10) {
            filename += ext
          }
        }
        
        // 创建下载链接并触发下载
        const link = document.createElement('a')
        link.href = url
        link.download = filename
        link.style.display = 'none'
        document.body.appendChild(link)
        link.click()
        document.body.removeChild(link)
        
        // 释放 blob URL
        setTimeout(() => window.URL.revokeObjectURL(url), 100)
        
        ElMessage.success('下载成功')
      } catch (fetchError) {
        // 如果 fetch 失败（可能是跨域问题），回退到直接打开链接
        console.warn('使用 fetch 下载失败，回退到直接打开链接', fetchError)
        const link = document.createElement('a')
        link.href = downloadUrl
        link.target = '_blank'
        link.style.display = 'none'
        document.body.appendChild(link)
        link.click()
        document.body.removeChild(link)
        ElMessage.success('开始下载')
      }
    } else {
      ElMessage.error('获取下载链接失败')
    }
  } catch (error) {
    ElMessage.error(error?.response?.data?.message || '获取下载链接失败')
  }
}

const toggleLike = async () => {
  if (!(await ensureLogin())) return
  try {
    const action = work.value.is_liked ? 'unlike' : 'like'
    await api.post(`/works/${work.value.id}/like/`, { action })
    work.value.is_liked = !work.value.is_liked
    const delta = work.value.is_liked ? 1 : -1
    work.value.likes_count = Math.max(0, (work.value.likes_count || 0) + delta)
  } catch (error) {
    ElMessage.error('操作失败，请稍后再试')
  }
}

const toggleFavorite = async () => {
  if (!(await ensureLogin())) return
  try {
    const action = work.value.is_favorited ? 'unfavorite' : 'favorite'
    await api.post(`/works/${work.value.id}/favorite/`, { action })
    work.value.is_favorited = !work.value.is_favorited
    const delta = work.value.is_favorited ? 1 : -1
    work.value.favorites_count = Math.max(0, (work.value.favorites_count || 0) + delta)
    
    // 显示操作提示
    if (work.value.is_favorited) {
      ElMessage.success('已收藏')
    } else {
      ElMessage.info('已取消收藏')
    }
  } catch (error) {
    ElMessage.error('操作失败，请稍后再试')
  }
}

const togglePlay = () => {
  isPlaying.value = !isPlaying.value
  // 这里可以添加实际的视频播放逻辑
}

const handleMakeSimilar = () => {
  // 直接跳转到AI工具页面
  router.push('/ai')
}

const goBack = () => {
  if (route.query.from === 'mine') {
    router.push('/works?tab=mine')
  } else {
    router.push('/works')
  }
}

onMounted(() => {
  fetchWork()
})
</script>

<style scoped>
.work-detail-page {
  min-height: 100vh;
  background: #0a0a0a;
  padding: 0;
}

.detail-container {
  display: grid;
  grid-template-columns: 2fr 1fr;
  gap: 0;
  min-height: 100vh;
}

/* 左侧作品展示区 */
.work-display {
  background: #000;
  display: flex;
  align-items: center;
  justify-content: center;
  position: relative;
  overflow: hidden;
}

.work-media-wrapper {
  width: 100%;
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  position: relative;
}

.work-media {
  max-width: 100%;
  max-height: 100vh;
  object-fit: contain;
}

.video-controls {
  position: absolute;
  bottom: 2rem;
  left: 50%;
  transform: translateX(-50%);
  background: rgba(0, 0, 0, 0.6);
  backdrop-filter: blur(10px);
  border-radius: 50%;
  width: 60px;
  height: 60px;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: all 0.3s ease;
}

.video-controls:hover {
  background: rgba(0, 0, 0, 0.8);
  transform: translateX(-50%) scale(1.1);
}

.play-icon {
  font-size: 2rem;
  color: white;
}

/* 右侧信息面板 */
.work-info-panel {
  background: #1a1a1a;
  padding: 2rem;
  overflow-y: auto;
  max-height: 100vh;
}

.info-header {
  margin-bottom: 2rem;
}

.header-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 1rem;
}

.close-icon {
  font-size: 1.5rem;
  color: rgba(255, 255, 255, 0.6);
  cursor: pointer;
  transition: color 0.3s ease;
}

.close-icon:hover {
  color: rgba(255, 255, 255, 0.9);
}

.author-info {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  flex: 1;
  margin-left: 1rem;
}

.author-avatar {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  background: linear-gradient(135deg, #667eea, #764ba2);
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  font-weight: 600;
  font-size: 1.1rem;
}

.author-details {
  flex: 1;
}

.author-name {
  color: rgba(255, 255, 255, 0.9);
  font-weight: 600;
  font-size: 0.95rem;
}

.post-date {
  color: rgba(255, 255, 255, 0.5);
  font-size: 0.8rem;
  margin-top: 0.25rem;
}

.header-actions {
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

.action-btn {
  background: rgba(255, 255, 255, 0.1);
  border: 1px solid rgba(255, 255, 255, 0.2);
  color: rgba(255, 255, 255, 0.9);
  transition: all 0.3s ease;
}

.action-btn:hover {
  background: rgba(255, 255, 255, 0.2);
}

.favorite-btn {
  position: relative;
}

.favorite-btn.is-favorited {
  background: linear-gradient(135deg, #ffd700, #ffed4e);
  border-color: #ffd700;
  color: #ff6b00;
  box-shadow: 0 0 15px rgba(255, 215, 0, 0.5);
}

.favorite-btn.is-favorited:not(:hover) {
  animation: favoritePulse 0.5s ease;
}

.favorite-btn.is-favorited:hover {
  background: linear-gradient(135deg, #ffed4e, #ffd700);
  box-shadow: 0 0 20px rgba(255, 215, 0, 0.7);
  transform: scale(1.1);
}

.favorite-btn:not(.is-favorited) .el-icon {
  color: rgba(255, 255, 255, 0.9);
}

.favorite-btn.is-favorited .el-icon {
  color: #ff6b00;
  filter: drop-shadow(0 0 3px rgba(255, 107, 0, 0.8));
}

@keyframes favoritePulse {
  0% {
    transform: scale(1);
  }
  50% {
    transform: scale(1.2);
  }
  100% {
    transform: scale(1);
  }
}

.like-count {
  color: rgba(255, 255, 255, 0.7);
  font-size: 0.9rem;
  margin-left: 0.5rem;
}

.content-badge {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  color: rgba(255, 255, 255, 0.5);
  font-size: 0.85rem;
}

/* 作品内容 */
.work-content {
  margin-bottom: 2rem;
}

.work-title {
  color: rgba(255, 255, 255, 0.95);
  font-size: 1.5rem;
  font-weight: 700;
  margin: 0 0 1rem 0;
  line-height: 1.4;
}

.work-description {
  color: rgba(255, 255, 255, 0.7);
  font-size: 0.95rem;
  line-height: 1.6;
  margin: 0;
}

/* 提示词部分 */
.prompt-section {
  margin-bottom: 2rem;
  padding: 1.5rem;
  background: rgba(255, 255, 255, 0.05);
  border-radius: 12px;
  border: 1px solid rgba(255, 255, 255, 0.1);
}

.section-title {
  color: rgba(255, 255, 255, 0.9);
  font-size: 1rem;
  font-weight: 600;
  margin-bottom: 1rem;
}

.prompt-text {
  color: rgba(255, 255, 255, 0.8);
  font-size: 0.9rem;
  line-height: 1.6;
  margin-bottom: 1rem;
  padding: 1rem;
  background: rgba(0, 0, 0, 0.3);
  border-radius: 8px;
}

.work-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem;
}

.tag-item {
  background: rgba(102, 126, 234, 0.2);
  border: 1px solid rgba(102, 126, 234, 0.4);
  color: rgba(255, 255, 255, 0.9);
}

/* 作品参数 */
.work-params {
  display: flex;
  flex-wrap: wrap;
  gap: 1rem;
  margin-bottom: 2rem;
  padding: 1rem;
  background: rgba(255, 255, 255, 0.03);
  border-radius: 8px;
}

.param-item {
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

.param-label {
  color: rgba(255, 255, 255, 0.6);
  font-size: 0.85rem;
}

/* 操作按钮 */
.action-section {
  display: flex;
  flex-direction: column;
  gap: 1rem;
  margin-bottom: 2rem;
}

.make-similar-btn,
.download-btn {
  width: 100%;
  height: 48px;
  border-radius: 24px;
  font-weight: 600;
  font-size: 1rem;
  margin-left: 0 !important;
  margin-right: 0 !important;
}

.make-similar-btn {
  background: linear-gradient(135deg, #667eea, #764ba2);
  border: none;
}

.make-similar-btn:hover {
  background: linear-gradient(135deg, #764ba2, #667eea);
  transform: translateY(-2px);
  box-shadow: 0 8px 20px rgba(102, 126, 234, 0.4);
}

.download-btn {
  background: rgba(67, 194, 58, 0.2);
  border: 1px solid rgba(67, 194, 58, 0.5);
  color: rgba(255, 255, 255, 0.9);
}

.download-btn:hover:not(:disabled) {
  background: rgba(67, 194, 58, 0.3);
  border-color: rgba(67, 194, 58, 0.7);
}

.download-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

/* 统计信息 */
.stats-section {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 1rem;
  margin-bottom: 2rem;
}

.stat-item {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  padding: 0.75rem;
  background: rgba(255, 255, 255, 0.05);
  border-radius: 8px;
  color: rgba(255, 255, 255, 0.7);
  font-size: 0.85rem;
}

.stat-item .el-icon {
  font-size: 1.1rem;
}

/* 下载提示 */
.download-notice {
  margin-top: 1rem;
}

:deep(.download-notice .el-alert) {
  background: rgba(67, 194, 58, 0.1);
  border: 1px solid rgba(67, 194, 58, 0.3);
}

:deep(.download-notice .el-alert__title) {
  color: rgba(255, 255, 255, 0.9);
}

/* 响应式 */
@media (max-width: 1024px) {
  .detail-container {
    grid-template-columns: 1fr;
  }
  
  .work-display {
    min-height: 50vh;
  }
  
  .work-info-panel {
    max-height: none;
  }
}

@media (max-width: 768px) {
  .work-info-panel {
    padding: 1.5rem;
  }
  
  .work-title {
    font-size: 1.25rem;
  }
  
  .stats-section {
    grid-template-columns: 1fr;
  }
}
</style>
