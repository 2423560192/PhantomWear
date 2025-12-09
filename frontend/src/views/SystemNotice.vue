<template>
  <div class="system-notice-page">
    <div class="page-header">
      <h1 class="page-title">系统通知</h1>
      <p class="page-subtitle">平台最新的系统维护、活动公告和功能更新说明</p>
    </div>

    <div class="content-card">
      <div class="notice-list" v-loading="loading">
        <div
          v-if="notices.length === 0 && !loading"
          class="empty-state"
        >
          <el-empty description="暂无系统通知" :image-size="100" />
        </div>

        <div
          v-for="item in notices"
          :key="item.id"
          class="notice-item"
        >
          <div class="notice-meta">
            <span
              class="notice-badge"
              :class="`notice-badge-${item.level}`"
            >
              {{ getLevelLabel(item.level) }}
            </span>
            <span v-if="item.is_pinned" class="notice-tag-top">置顶</span>
          </div>
          <h2 class="notice-title">
            {{ item.title }}
          </h2>
          <p class="notice-time">
            {{ formatTime(item.created_at) }}
          </p>
          <p class="notice-content">
            {{ item.content }}
          </p>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import api from '../api'
import dayjs from 'dayjs'
import { ElMessage } from 'element-plus'

const loading = ref(false)
const notices = ref([])

const getLevelLabel = (level) => {
  switch (level) {
    case 'warning':
      return '活动通知'
    case 'important':
      return '功能更新'
    default:
      return '系统通知'
  }
}

const formatTime = (value) => {
  if (!value) return ''
  return dayjs(value).format('MM/DD HH:mm')
}

const fetchNotices = async () => {
  loading.value = true
  try {
    const res = await api.get('/notifications/list/', { params: { limit: 50 } })
    const data = res.data?.data || res.data || []
    notices.value = Array.isArray(data) ? data : []
  } catch (error) {
    console.error('获取系统通知失败:', error)
    ElMessage.error('获取系统通知失败，请稍后重试')
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  fetchNotices()
})
</script>

<style scoped>
.system-notice-page {
  min-height: calc(100vh - 160px);
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.page-header {
  padding: 12px 8px 4px;
}

.page-title {
  font-size: 20px;
  font-weight: 600;
  color: #111827;
  margin: 0 0 4px;
}

.page-subtitle {
  font-size: 13px;
  color: #6b7280;
  margin: 0;
}

.content-card {
  flex: 1;
  border-radius: 18px;
  padding: 16px 18px;
  background: rgba(255, 255, 255, 0.8);
  box-shadow: 0 12px 40px rgba(148, 163, 184, 0.4);
  overflow: hidden;
}

.notice-list {
  max-height: calc(100vh - 220px);
  overflow-y: auto;
  padding-right: 4px;
}

.notice-item {
  position: relative;
  padding: 12px 14px;
  border-radius: 12px;
  background: linear-gradient(135deg, rgba(15, 23, 42, 0.02), rgba(148, 163, 184, 0.05));
  border: 1px solid rgba(148, 163, 184, 0.35);
  margin-bottom: 10px;
  transition: all 0.2s ease;
}

.notice-item:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 24px rgba(148, 163, 184, 0.5);
}

.notice-meta {
  display: flex;
  align-items: center;
  gap: 6px;
  margin-bottom: 4px;
}

.notice-badge {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  padding: 2px 8px;
  border-radius: 999px;
  font-size: 11px;
  font-weight: 500;
}

.notice-badge-info {
  background: rgba(59, 130, 246, 0.12);
  color: #1d4ed8;
}

.notice-badge-warning {
  background: rgba(234, 179, 8, 0.12);
  color: #a16207;
}

.notice-badge-important {
  background: rgba(239, 68, 68, 0.1);
  color: #b91c1c;
}

.notice-tag-top {
  font-size: 10px;
  padding: 2px 6px;
  border-radius: 999px;
  background: rgba(147, 51, 234, 0.15);
  color: #6d28d9;
}

.notice-title {
  font-size: 14px;
  font-weight: 600;
  color: #111827;
  margin: 2px 0 2px;
}

.notice-time {
  font-size: 11px;
  color: #9ca3af;
  margin: 0 0 4px;
}

.notice-content {
  font-size: 13px;
  color: #374151;
  margin: 0;
  line-height: 1.5;
}

.empty-state {
  padding: 40px 0;
}

@media (max-width: 768px) {
  .content-card {
    padding: 12px 12px;
  }
}
</style>


