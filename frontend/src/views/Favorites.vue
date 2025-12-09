<!--
  我的收藏页面
  作用：管理用户收藏的作品
  功能：
  - 收藏作品列表展示
  - 取消收藏
  - 跳转到作品详情
  - 刷新收藏列表
-->
<template>
  <div class="favorites-container" v-loading="loading">
    <!-- 页面标题 -->
    <div class="page-header">
      <div class="header-content">
        <h1 class="page-title">
          <span class="title-icon">⭐</span>
          我的收藏
        </h1>
        <p class="page-subtitle">管理你收藏的作品，快速定位灵感与优质素材</p>
      </div>
      <el-button type="primary" @click="refreshFavorites" class="refresh-btn">
        <el-icon><Refresh /></el-icon>
        <span>刷新</span>
      </el-button>
    </div>

    <!-- 空状态 -->
    <el-empty v-if="favorites.length === 0 && !loading" description="还没有收藏任何作品～">
      <el-button type="primary" @click="$router.push('/works')">去逛逛作品广场</el-button>
    </el-empty>

    <!-- 收藏列表 -->
    <div v-else class="favorites-grid">
      <div
        v-for="item in favorites"
        :key="item.id"
        class="favorite-card"
      >
        <div class="card-image-wrapper" @click="goDetail(item.work.id)">
          <img
            :src="item.work.cover_url"
            :alt="item.work.title"
            class="card-image"
          />
          <div class="image-overlay">
            <div class="overlay-content">
              <h3 class="overlay-title">{{ item.work.title }}</h3>
              <div class="overlay-meta">
                <span class="meta-item">
                  <el-icon><Goods /></el-icon>
                  {{ item.work.likes_count || 0 }}
                </span>
                <span class="meta-item">
                  <el-icon><Star /></el-icon>
                  {{ item.work.favorites_count || 0 }}
                </span>
              </div>
            </div>
          </div>
          <div class="price-badge" :class="{ free: item.work.price === 0 }">
            {{ formatPrice(item.work.price) }}
          </div>
        </div>
        
        <div class="card-content">
          <div class="content-header">
            <h3 class="card-title" :title="item.work.title">{{ item.work.title }}</h3>
            <div v-if="item.work.is_blocked" class="blocked-tag">
              <el-tag size="small" type="danger" effect="plain">已屏蔽</el-tag>
            </div>
          </div>
          
          <div class="content-info">
            <div class="info-row">
              <span class="info-label">作者：</span>
              <span class="info-value">{{ item.work.author || '未知' }}</span>
            </div>
            <div class="info-row">
              <span class="info-label">分类：</span>
              <span class="info-value">{{ item.work.category || '未分类' }}</span>
            </div>
            <div class="info-row">
              <span class="info-label">收藏时间：</span>
              <span class="info-value">{{ formatDate(item.favorited_at) }}</span>
            </div>
          </div>
          
          <div class="card-actions">
            <el-button type="primary" size="small" @click="goDetail(item.work.id)">
              <el-icon><View /></el-icon>
              <span>查看详情</span>
            </el-button>
            <el-popconfirm
              title="确认取消收藏该作品吗？"
              confirm-button-text="确认"
              cancel-button-text="取消"
              @confirm="removeFavorite(item.work.id)"
            >
              <template #reference>
                <el-button size="small" type="warning" plain>
                  <el-icon><StarFilled /></el-icon>
                  <span>取消收藏</span>
                </el-button>
              </template>
            </el-popconfirm>
          </div>
        </div>
      </div>
    </div>

    <!-- 分页 -->
    <div v-if="total > pageSize" class="pagination-wrapper">
      <el-pagination
        background
        layout="prev, pager, next, total"
        :current-page="page"
        :page-size="pageSize"
        :total="total"
        @current-change="handlePageChange"
      />
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import dayjs from 'dayjs'
import { ElMessage } from 'element-plus'
import { Refresh, Goods, Star, StarFilled, View } from '@element-plus/icons-vue'
import api from '../api'

const favorites = ref([])
const loading = ref(false)
const page = ref(1)
const pageSize = ref(12)
const total = ref(0)

const formatPrice = price => {
  if (!price) return '免费'
  return `${price} 积分`
}

const formatDate = value => {
  if (!value) return '-'
  return dayjs(value).format('YYYY-MM-DD HH:mm')
}

const fetchFavorites = async () => {
  loading.value = true
  try {
    const res = await api.get('/works/favorites/', {
      params: {
        page: page.value,
        page_size: pageSize.value
      }
    })
    const data = res.data
    if (data.results) {
      favorites.value = data.results
      total.value = data.count || 0
    } else if (Array.isArray(data)) {
      favorites.value = data
      total.value = data.length
    } else {
      favorites.value = []
      total.value = 0
    }
  } catch (error) {
    ElMessage.error('获取收藏列表失败')
  } finally {
    loading.value = false
  }
}

const refreshFavorites = () => {
  fetchFavorites()
}

const handlePageChange = newPage => {
  page.value = newPage
  fetchFavorites()
}

const goDetail = id => {
  window.open(`/works/${id}`, '_blank')
}

const removeFavorite = async workId => {
  try {
    await api.post(`/works/${workId}/favorite/`, { action: 'unfavorite' })
    ElMessage.success('已取消收藏')
    fetchFavorites()
  } catch (error) {
    ElMessage.error(error?.response?.data?.message || '操作失败')
  }
}

onMounted(() => {
  fetchFavorites()
})
</script>

<style scoped>
.favorites-container {
  min-height: 100vh;
  background: transparent;
  padding: 1rem 1.5rem;
}

/* 页面标题 */
.page-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 2rem;
  padding: 1.5rem 0;
}

.header-content {
  flex: 1;
}

.page-title {
  font-size: 1.75rem;
  font-weight: 700;
  margin-bottom: 0.5rem;
  display: flex;
  align-items: center;
  gap: 0.75rem;
  color: var(--text-primary, #333);
  text-shadow: 0 2px 10px rgba(255, 255, 255, 0.3);
}

.title-icon {
  font-size: 2rem;
  animation: float 3s ease-in-out infinite;
}

@keyframes float {
  0%, 100% { transform: translateY(0px); }
  50% { transform: translateY(-10px); }
}

.page-subtitle {
  font-size: 0.9rem;
  opacity: 0.8;
  font-weight: 300;
  color: var(--text-secondary, #666);
}

.refresh-btn {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  padding: 0.6rem 1.25rem;
  border-radius: 8px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border: none;
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.3);
  transition: all 0.3s ease;
}

.refresh-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 6px 16px rgba(102, 126, 234, 0.4);
}

/* 收藏网格 */
.favorites-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 1.5rem;
  padding: 0.5rem 0;
}

/* 收藏卡片 */
.favorite-card {
  background: rgba(255, 255, 255, 0.9);
  backdrop-filter: blur(10px);
  border-radius: 16px;
  overflow: hidden;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
  border: 1px solid rgba(255, 255, 255, 0.2);
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  display: flex;
  flex-direction: column;
}

.favorite-card:hover {
  transform: translateY(-8px);
  box-shadow: 0 12px 40px rgba(0, 0, 0, 0.15);
}

/* 图片区域 */
.card-image-wrapper {
  position: relative;
  width: 100%;
  height: 200px;
  overflow: hidden;
  background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
  cursor: pointer;
}

.card-image {
  width: 100%;
  height: 100%;
  object-fit: cover;
  transition: transform 0.5s ease;
}

.favorite-card:hover .card-image {
  transform: scale(1.1);
}

.image-overlay {
  position: absolute;
  bottom: 0;
  left: 0;
  right: 0;
  background: linear-gradient(to top, rgba(0, 0, 0, 0.85), transparent);
  padding: 1.25rem;
  opacity: 0;
  transition: opacity 0.3s ease;
}

.favorite-card:hover .image-overlay {
  opacity: 1;
}

.overlay-content {
  color: white;
}

.overlay-title {
  margin: 0 0 0.75rem 0;
  font-size: 1.1rem;
  font-weight: 600;
  line-height: 1.4;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.overlay-meta {
  display: flex;
  align-items: center;
  gap: 1rem;
  font-size: 0.85rem;
  opacity: 0.9;
}

.meta-item {
  display: flex;
  align-items: center;
  gap: 0.35rem;
}

.price-badge {
  position: absolute;
  top: 1rem;
  right: 1rem;
  background: rgba(102, 126, 234, 0.95);
  color: white;
  padding: 0.4rem 0.8rem;
  border-radius: 20px;
  font-size: 0.75rem;
  font-weight: 600;
  backdrop-filter: blur(10px);
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.2);
}

.price-badge.free {
  background: rgba(67, 194, 58, 0.95);
}

/* 卡片内容 */
.card-content {
  padding: 1.25rem;
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.content-header {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 0.5rem;
}

.card-title {
  font-size: 1rem;
  font-weight: 600;
  color: #1a1a1a;
  margin: 0;
  flex: 1;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
  line-height: 1.4;
}

.blocked-tag {
  flex-shrink: 0;
}

.content-info {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
  font-size: 0.85rem;
}

.info-row {
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

.info-label {
  color: #666;
  font-weight: 500;
  flex-shrink: 0;
}

.info-value {
  color: #333;
  flex: 1;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.card-actions {
  display: flex;
  gap: 0.75rem;
  margin-top: auto;
  padding-top: 0.75rem;
  border-top: 1px solid rgba(0, 0, 0, 0.05);
}

.card-actions .el-button {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 0.5rem;
  padding: 0.6rem 1rem;
  border-radius: 8px;
  font-weight: 500;
  transition: all 0.3s ease;
}

.card-actions .el-button--primary {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border: none;
  box-shadow: 0 2px 8px rgba(102, 126, 234, 0.3);
}

.card-actions .el-button--primary:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.4);
}

.card-actions .el-button--warning {
  border-color: #f59e0b;
  color: #f59e0b;
}

.card-actions .el-button--warning:hover {
  background: rgba(245, 158, 11, 0.1);
  border-color: #f59e0b;
}

/* 分页 */
.pagination-wrapper {
  display: flex;
  justify-content: center;
  padding: 2rem 0;
  margin-top: 2rem;
}

:deep(.el-pagination) {
  --el-pagination-bg-color: rgba(255, 255, 255, 0.9);
  --el-pagination-text-color: #333;
  --el-pagination-border-radius: 8px;
}

:deep(.el-pagination .btn-prev),
:deep(.el-pagination .btn-next),
:deep(.el-pagination .number) {
  background: rgba(255, 255, 255, 0.9);
  border: 1px solid rgba(0, 0, 0, 0.1);
  transition: all 0.3s ease;
}

:deep(.el-pagination .btn-prev:hover),
:deep(.el-pagination .btn-next:hover),
:deep(.el-pagination .number:hover) {
  background: rgba(102, 126, 234, 0.1);
  border-color: rgba(102, 126, 234, 0.3);
  color: #667eea;
}

:deep(.el-pagination .number.is-active) {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-color: #667eea;
  color: white;
}

/* 空状态 */
:deep(.el-empty) {
  padding: 4rem 2rem;
}

:deep(.el-empty__description) {
  color: rgba(0, 0, 0, 0.5);
}

/* 响应式设计 */
@media (max-width: 1024px) {
  .favorites-grid {
    grid-template-columns: repeat(auto-fill, minmax(240px, 1fr));
    gap: 1.25rem;
  }
}

@media (max-width: 768px) {
  .favorites-container {
    padding: 1rem;
  }
  
  .page-header {
    flex-direction: column;
    align-items: flex-start;
    gap: 1rem;
  }
  
  .refresh-btn {
    width: 100%;
    justify-content: center;
  }
  
  .favorites-grid {
    grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
    gap: 1rem;
  }
  
  .card-image-wrapper {
    height: 180px;
  }
  
  .page-title {
    font-size: 1.5rem;
  }
}

@media (max-width: 480px) {
  .favorites-grid {
    grid-template-columns: 1fr;
  }
  
  .card-actions {
    flex-direction: column;
  }
  
  .card-actions .el-button {
    width: 100%;
  }
}
</style>

