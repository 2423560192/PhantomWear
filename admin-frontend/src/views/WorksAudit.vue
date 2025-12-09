<template>
  <div class="space-y-6">
    <div class="flex flex-col md:flex-row md:items-center md:justify-between gap-4">
      <div>
        <h1 class="text-2xl font-semibold text-gray-800 dark:text-gray-100">作品审核</h1>
        <p class="text-sm text-gray-500 dark:text-gray-400 mt-1">
          审核用户提交的作品，支持通过、驳回与屏蔽管理。
        </p>
      </div>
      <div class="flex items-center gap-3">
        <el-input
          v-model="filters.search"
          placeholder="搜索标题/描述/标签"
          clearable
          @clear="handleSearch"
          @keyup.enter="handleSearch"
          class="w-64"
        >
          <template #prefix>
            <el-icon><search /></el-icon>
          </template>
        </el-input>
        <el-input
          v-model="filters.author"
          placeholder="作者"
          clearable
          @clear="handleSearch"
          @keyup.enter="handleSearch"
          class="w-48"
        >
          <template #prefix>
            <el-icon><user /></el-icon>
          </template>
        </el-input>
        <el-button type="primary" @click="handleSearch">
          <el-icon class="mr-1"><refresh /></el-icon>
          查询
        </el-button>
      </div>
    </div>

    <el-card>
      <template #header>
        <div class="flex items-center justify-between">
          <el-tabs v-model="activeTab" @tab-change="handleTabChange">
            <el-tab-pane label="待审核" name="pending" />
            <el-tab-pane label="已通过" name="approved" />
            <el-tab-pane label="已拒绝" name="rejected" />
            <el-tab-pane label="已屏蔽" name="blocked" />
          </el-tabs>
          <el-button text @click="fetchWorks">
            <el-icon><refresh-right /></el-icon>
          </el-button>
        </div>
      </template>

      <el-table
        :data="works"
        v-loading="loading"
        size="large"
        border
        class="w-full"
      >
        <el-table-column type="index" width="60" label="#" />
        <el-table-column label="作品" min-width="220">
          <template #default="{ row }">
            <div class="flex items-center gap-3">
              <el-image
                v-if="row.cover_url"
                :src="row.cover_url"
                fit="cover"
                class="w-16 h-16 rounded-md object-cover border border-gray-200"
              >
                <template #error>
                  <div class="w-16 h-16 bg-gray-100 flex items-center justify-center text-gray-400 text-xs">
                    无封面
                  </div>
                </template>
              </el-image>
              <div>
                <div class="font-medium text-gray-800 dark:text-gray-100 line-clamp-1">
                  {{ row.title || '未命名作品' }}
                </div>
                <div class="text-xs text-gray-500 dark:text-gray-400 mt-1">
                  提交时间：{{ formatTime(row.created_at) }}
                </div>
                <div class="text-xs text-gray-500 dark:text-gray-400 mt-1">
                  分类：{{ row.category || '未分类' }} · AI类型：{{ row.ai_type || '未知' }}
                </div>
              </div>
            </div>
          </template>
        </el-table-column>

        <el-table-column label="作者" width="140">
          <template #default="{ row }">
            <div class="text-sm text-gray-700 dark:text-gray-200">
              {{ row.author?.username }}
            </div>
          </template>
        </el-table-column>

        <el-table-column label="价格/数据" width="160">
          <template #default="{ row }">
            <div class="text-sm text-gray-600 dark:text-gray-300">
              <div>价格：{{ row.price }} 积分</div>
              <div>点赞：{{ row.likes_count }} · 收藏：{{ row.favorites_count }}</div>
            </div>
          </template>
        </el-table-column>

        <el-table-column label="状态" width="160">
          <template #default="{ row }">
            <el-tag :type="statusMap[row.status]?.type || 'info'" size="small">
              {{ statusMap[row.status]?.label || row.status }}
            </el-tag>
            <div v-if="row.is_blocked" class="mt-2">
              <el-tag type="danger" size="small">已屏蔽</el-tag>
            </div>
          </template>
        </el-table-column>

        <el-table-column label="审核信息" min-width="200">
          <template #default="{ row }">
            <div class="text-xs text-gray-500 dark:text-gray-400 space-y-1">
              <div v-if="row.reviewed_at">审核时间：{{ formatTime(row.reviewed_at) }}</div>
              <div v-if="row.reviewer">审核人：{{ row.reviewer.username }}</div>
              <div v-if="row.review_comment">备注：{{ row.review_comment }}</div>
              <div v-if="row.reject_reason">拒绝理由：{{ row.reject_reason }}</div>
              <div v-if="row.block_reason">屏蔽原因：{{ row.block_reason }}</div>
            </div>
          </template>
        </el-table-column>

        <el-table-column label="操作" width="220" fixed="right">
          <template #default="{ row }">
            <div class="flex flex-wrap gap-2">
              <el-button
                v-if="activeTab === 'pending' || activeTab === 'rejected'"
                size="small"
                type="primary"
                @click="approveWork(row)"
              >
                通过
              </el-button>
              <el-button
                v-if="activeTab === 'pending'"
                size="small"
                type="danger"
                @click="rejectWork(row)"
              >
                驳回
              </el-button>
              <el-button
                v-if="activeTab === 'approved'"
                size="small"
                type="warning"
                @click="blockWork(row)"
              >
                屏蔽
              </el-button>
              <el-button
                v-if="activeTab === 'blocked'"
                size="small"
                type="success"
                @click="unblockWork(row)"
              >
                取消屏蔽
              </el-button>
              <el-button
                link
                type="primary"
                size="small"
                @click="openWorkDetail(row)"
              >
                查看前台
              </el-button>
            </div>
          </template>
        </el-table-column>
      </el-table>

      <div class="flex justify-end mt-6">
        <el-pagination
          background
          layout="prev, pager, next, sizes, total"
          :total="total"
          :current-page="page"
          :page-size="pageSize"
          :page-sizes="[10, 20, 50]"
          @current-change="handlePageChange"
          @size-change="handleSizeChange"
        />
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Search, User, Refresh, RefreshRight } from '@element-plus/icons-vue'
import api from '../api'

const router = useRouter()

const works = ref([])
const loading = ref(false)
const total = ref(0)
const page = ref(1)
const pageSize = ref(10)
const activeTab = ref('pending')

const filters = reactive({
  search: '',
  author: ''
})

const statusMap = {
  pending: { label: '待审核', type: 'warning' },
  approved: { label: '已通过', type: 'success' },
  rejected: { label: '已拒绝', type: 'danger' }
}

const buildQuery = () => {
  const params = {
    page: page.value,
    page_size: pageSize.value
  }

  if (filters.search) {
    params.search = filters.search
  }
  if (filters.author) {
    params.author = filters.author
  }

  switch (activeTab.value) {
    case 'pending':
      params.status = 'pending'
      params.blocked = 'false'
      break
    case 'approved':
      params.status = 'approved'
      params.blocked = 'false'
      break
    case 'rejected':
      params.status = 'rejected'
      params.blocked = 'false'
      break
    case 'blocked':
      params.blocked = 'true'
      break
    default:
      break
  }

  return params
}

const fetchWorks = async () => {
  loading.value = true
  try {
    const response = await api.get('/works/admin/works/', {
      params: buildQuery()
    })
    if (Array.isArray(response.data?.results)) {
      works.value = response.data.results
      total.value = response.data.count || 0
    } else if (Array.isArray(response.data)) {
      // 兼容未分页数据
      works.value = response.data
      total.value = response.data.length
    } else {
      works.value = []
      total.value = 0
    }
  } catch (error) {
    works.value = []
    total.value = 0
  } finally {
    loading.value = false
  }
}

const handleTabChange = () => {
  page.value = 1
  fetchWorks()
}

const handleSearch = () => {
  page.value = 1
  fetchWorks()
}

const handlePageChange = (newPage) => {
  page.value = newPage
  fetchWorks()
}

const handleSizeChange = (newSize) => {
  pageSize.value = newSize
  page.value = 1
  fetchWorks()
}

const refreshAfterAction = () => {
  fetchWorks()
}

const approveWork = async (work) => {
  try {
    const { value: comment } = await ElMessageBox.prompt(
      '请输入审核备注（可选）',
      '确认审核通过',
      {
        confirmButtonText: '通过',
        cancelButtonText: '取消',
        inputPlaceholder: '可填写审核备注，便于追踪记录',
        inputValue: work.review_comment || ''
      }
    )
    await api.post(`/works/admin/works/${work.id}/approve/`, {
      comment: comment || ''
    })
    ElMessage.success('审核通过')
    refreshAfterAction()
  } catch (error) {
    if (error === 'cancel' || error === 'close') return
    ElMessage.error(error?.response?.data?.message || '操作失败')
  }
}

const rejectWork = async (work) => {
  try {
    const { value: reason } = await ElMessageBox.prompt(
      '请输入驳回原因（必填）',
      '驳回作品',
      {
        confirmButtonText: '确认驳回',
        cancelButtonText: '取消',
        inputPlaceholder: '请填写具体原因，便于作者修改后再次提交',
        inputValidator: (value) => {
          if (!value || !value.trim()) {
            return '驳回原因不能为空'
          }
          if (value.trim().length > 255) {
            return '驳回原因不能超过255个字符'
          }
          return true
        }
      }
    )
    await api.post(`/works/admin/works/${work.id}/reject/`, {
      reason: reason.trim()
    })
    ElMessage.success('已驳回作品')
    refreshAfterAction()
  } catch (error) {
    if (error === 'cancel' || error === 'close') return
    ElMessage.error(error?.response?.data?.message || '操作失败')
  }
}

const blockWork = async (work) => {
  try {
    const { value: reason } = await ElMessageBox.prompt(
      '请输入屏蔽原因（必填）',
      '屏蔽作品',
      {
        confirmButtonText: '确认屏蔽',
        cancelButtonText: '取消',
        inputPlaceholder: '屏蔽原因将通知给作者，请填写完整说明',
        inputValidator: (value) => {
          if (!value || !value.trim()) {
            return '屏蔽原因不能为空'
          }
          if (value.trim().length > 255) {
            return '屏蔽原因不能超过255个字符'
          }
          return true
        }
      }
    )
    await api.post(`/works/admin/works/${work.id}/block/`, {
      action: 'block',
      reason: reason.trim()
    })
    ElMessage.success('作品已屏蔽')
    refreshAfterAction()
  } catch (error) {
    if (error === 'cancel' || error === 'close') return
    ElMessage.error(error?.response?.data?.message || '操作失败')
  }
}

const unblockWork = async (work) => {
  try {
    await ElMessageBox.confirm(
      '确认要取消屏蔽该作品吗？',
      '取消屏蔽',
      {
        confirmButtonText: '确认',
        cancelButtonText: '取消',
        type: 'info'
      }
    )
    await api.post(`/works/admin/works/${work.id}/block/`, {
      action: 'unblock'
    })
    ElMessage.success('已取消屏蔽')
    refreshAfterAction()
  } catch (error) {
    if (error === 'cancel' || error === 'close') return
    ElMessage.error(error?.response?.data?.message || '操作失败')
  }
}

const openWorkDetail = (work) => {
  // 在新窗口打开前台作品详情页
  const frontendUrl = import.meta.env.VITE_FRONTEND_URL || 'http://localhost:5173'
  window.open(`${frontendUrl}/works/${work.id}`, '_blank')
}

const formatTime = (value) => {
  if (!value) return '-'
  try {
    const date = new Date(value)
    return date.toLocaleString()
  } catch (error) {
    return value
  }
}

onMounted(() => {
  fetchWorks()
})
</script>

<style scoped>
.line-clamp-1 {
  display: -webkit-box;
  -webkit-line-clamp: 1;
  -webkit-box-orient: vertical;
  overflow: hidden;
}
</style>

