<template>
  <div class="space-y-6">
    <div class="flex flex-col md:flex-row md:items-center md:justify-between gap-4">
      <div>
        <h1 class="text-2xl font-semibold text-gray-800 dark:text-gray-100">任务管理</h1>
        <p class="text-sm text-gray-500 dark:text-gray-400 mt-1">
          管理所有 AI 任务，支持查看、取消、删除任务。
        </p>
      </div>
      <div class="flex items-center gap-3">
        <el-input
          v-model="filters.search"
          placeholder="搜索任务ID/用户名"
          clearable
          @clear="handleSearch"
          @keyup.enter="handleSearch"
          class="w-64"
        >
          <template #prefix>
            <el-icon><Search /></el-icon>
          </template>
        </el-input>
        <el-select
          v-model="filters.task_type"
          placeholder="任务类型"
          clearable
          style="width: 160px"
          @change="handleSearch"
        >
          <el-option label="普通版AI提取" value="EXTRACT_BASIC" />
          <el-option label="进阶版AI提取" value="EXTRACT_PREMIUM" />
          <el-option label="增强版AI提取" value="EXTRACT_ENHANCED" />
          <el-option label="进阶版Pro AI提取" value="EXTRACT_ADVANCED" />
          <el-option label="多模态提取AI提取" value="EXTRACT_COMPREHENSIVE" />
          <el-option label="AI重绘" value="REPAINT" />
          <el-option label="AI接回位" value="SEAMLESS" />
          <el-option label="AI矢量化" value="VECTORIZE" />
        </el-select>
        <el-select
          v-model="filters.status"
          placeholder="任务状态"
          clearable
          style="width: 140px"
          @change="handleSearch"
        >
          <el-option label="排队中" value="queued" />
          <el-option label="等待处理" value="pending" />
          <el-option label="处理中" value="processing" />
          <el-option label="已完成" value="completed" />
          <el-option label="已失败" value="failed" />
          <el-option label="已取消" value="cancelled" />
        </el-select>
        <el-input
          v-model="filters.username"
          placeholder="用户名"
          clearable
          @clear="handleSearch"
          @keyup.enter="handleSearch"
          style="width: 140px"
        />
        <el-button type="primary" @click="handleSearch">
          <el-icon class="mr-1"><Refresh /></el-icon>
          查询
        </el-button>
      </div>
    </div>

    <el-card>
      <el-table
        :data="tasks"
        v-loading="loading"
        size="large"
        border
        class="w-full"
      >
        <el-table-column type="index" width="60" label="#" />
        
        <el-table-column label="任务ID" width="100">
          <template #default="{ row }">
            <span class="font-mono text-sm">{{ row.id }}</span>
          </template>
        </el-table-column>

        <el-table-column label="任务类型" width="140">
          <template #default="{ row }">
            <el-tag size="small">{{ row.task_type_display }}</el-tag>
          </template>
        </el-table-column>

        <el-table-column label="用户" width="120">
          <template #default="{ row }">
            <div>
              <div class="font-medium">{{ row.user.username }}</div>
              <div class="text-xs text-gray-500">ID: {{ row.user.id }}</div>
            </div>
          </template>
        </el-table-column>

        <el-table-column label="状态" width="120">
          <template #default="{ row }">
            <el-tag
              :type="getStatusType(row.status)"
              size="small"
            >
              {{ row.status_display }}
            </el-tag>
          </template>
        </el-table-column>

        <el-table-column label="积分消耗" width="100" align="center">
          <template #default="{ row }">
            <span class="font-semibold text-orange-600">{{ row.cost || 0 }}</span>
          </template>
        </el-table-column>

        <el-table-column label="时间信息" width="200">
          <template #default="{ row }">
            <div class="text-xs space-y-1">
              <div>创建: {{ formatTime(row.created_at) }}</div>
              <div v-if="row.started_at">开始: {{ formatTime(row.started_at) }}</div>
              <div v-if="row.completed_at">完成: {{ formatTime(row.completed_at) }}</div>
            </div>
          </template>
        </el-table-column>

        <el-table-column label="错误信息" min-width="200" v-if="showErrorColumn">
          <template #default="{ row }">
            <div v-if="row.error_message" class="text-xs text-red-600">
              {{ row.error_message }}
            </div>
            <span v-else class="text-gray-400">-</span>
          </template>
        </el-table-column>

        <el-table-column label="操作" width="200" fixed="right">
          <template #default="{ row }">
            <div class="flex items-center gap-2">
              <el-button
                v-if="canCancel(row.status)"
                type="warning"
                size="small"
                @click="handleCancel(row)"
                :loading="cancellingIds.has(row.id)"
              >
                取消
              </el-button>
              <el-button
                type="danger"
                size="small"
                @click="handleDelete(row)"
                :loading="deletingIds.has(row.id)"
              >
                删除
              </el-button>
              <el-button
                v-if="row.output_path"
                type="primary"
                size="small"
                link
                @click="handleViewOutput(row)"
              >
                查看结果
              </el-button>
            </div>
          </template>
        </el-table-column>
      </el-table>

      <div class="mt-4 flex items-center justify-between">
        <div class="text-sm text-gray-500">
          共 {{ total }} 条记录
        </div>
        <el-pagination
          v-model:current-page="currentPage"
          v-model:page-size="pageSize"
          :page-sizes="[10, 20, 50, 100]"
          :total="total"
          layout="total, sizes, prev, pager, next, jumper"
          @size-change="handlePageSizeChange"
          @current-change="handlePageChange"
        />
      </div>
    </el-card>

    <!-- 查看结果对话框 -->
    <el-dialog
      v-model="viewDialogVisible"
      title="任务结果"
      width="800px"
    >
      <div v-if="viewingTask" class="space-y-4">
        <div>
          <strong>任务ID:</strong> {{ viewingTask.id }}
        </div>
        <div>
          <strong>状态:</strong> {{ viewingTask.status_display }}
        </div>
        <div v-if="viewingTask.output_path">
          <strong>输出图片:</strong>
          <div class="mt-2">
            <img
              :src="viewingTask.output_path"
              alt="输出结果"
              class="max-w-full h-auto rounded"
            />
          </div>
        </div>
        <div v-if="viewingTask.error_message">
          <strong>错误信息:</strong>
          <div class="text-red-600 mt-1">{{ viewingTask.error_message }}</div>
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, computed } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Search, Refresh } from '@element-plus/icons-vue'
import api from '../api'

const loading = ref(false)
const tasks = ref([])
const total = ref(0)
const currentPage = ref(1)
const pageSize = ref(20)
const cancellingIds = ref(new Set())
const deletingIds = ref(new Set())
const viewDialogVisible = ref(false)
const viewingTask = ref(null)

const filters = reactive({
  search: '',
  task_type: '',
  status: '',
  username: ''
})

const showErrorColumn = computed(() => {
  return tasks.value.some(task => task.error_message)
})

const getStatusType = (status) => {
  const typeMap = {
    'queued': 'info',
    'pending': 'warning',
    'processing': 'primary',
    'completed': 'success',
    'failed': 'danger',
    'cancelled': 'info'
  }
  return typeMap[status] || 'info'
}

const canCancel = (status) => {
  return ['queued', 'pending', 'processing'].includes(status)
}

const formatTime = (timeStr) => {
  if (!timeStr) return '-'
  const date = new Date(timeStr)
  return date.toLocaleString('zh-CN')
}

const fetchTasks = async () => {
  loading.value = true
  try {
    const params = {
      page: currentPage.value,
      page_size: pageSize.value
    }
    if (filters.search) params.search = filters.search
    if (filters.task_type) params.task_type = filters.task_type
    if (filters.status) params.status = filters.status
    if (filters.username) params.username = filters.username

    const response = await api.get('/ai/admin/tasks/', { params })
    if (response.data.success) {
      tasks.value = response.data.data.tasks
      total.value = response.data.data.total
    } else {
      ElMessage.error(response.data.message || '获取任务列表失败')
    }
  } catch (error) {
    console.error('获取任务列表失败:', error)
    ElMessage.error('获取任务列表失败')
  } finally {
    loading.value = false
  }
}

const handleSearch = () => {
  currentPage.value = 1
  fetchTasks()
}

const handlePageChange = (page) => {
  currentPage.value = page
  fetchTasks()
}

const handlePageSizeChange = (size) => {
  pageSize.value = size
  currentPage.value = 1
  fetchTasks()
}

const handleCancel = async (task) => {
  try {
    await ElMessageBox.confirm(
      `确定要取消任务 ${task.id} 吗？`,
      '确认取消',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )

    cancellingIds.value.add(task.id)
    const response = await api.post(`/ai/tasks/${task.id}/cancel/`)
    
    if (response.data.success) {
      ElMessage.success('任务已取消')
      fetchTasks()
    } else {
      ElMessage.error(response.data.message || '取消任务失败')
    }
  } catch (error) {
    if (error !== 'cancel') {
      console.error('取消任务失败:', error)
      ElMessage.error(error.response?.data?.message || '取消任务失败')
    }
  } finally {
    cancellingIds.value.delete(task.id)
  }
}

const handleDelete = async (task) => {
  try {
    await ElMessageBox.confirm(
      `确定要删除任务 ${task.id} 吗？此操作不可恢复！`,
      '确认删除',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )

    deletingIds.value.add(task.id)
    const response = await api.delete(`/ai/tasks/${task.id}/delete/`)
    
    if (response.data.success) {
      ElMessage.success('任务已删除')
      fetchTasks()
    } else {
      ElMessage.error(response.data.message || '删除任务失败')
    }
  } catch (error) {
    if (error !== 'cancel') {
      console.error('删除任务失败:', error)
      ElMessage.error(error.response?.data?.message || '删除任务失败')
    }
  } finally {
    deletingIds.value.delete(task.id)
  }
}

const handleViewOutput = (task) => {
  viewingTask.value = task
  viewDialogVisible.value = true
}

onMounted(() => {
  fetchTasks()
})
</script>

<style scoped>
/* 样式可以根据需要添加 */
</style>

