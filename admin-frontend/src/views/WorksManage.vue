<template>
  <div class="space-y-6">
    <div class="flex flex-col md:flex-row md:items-center md:justify-between gap-4">
      <div>
        <h1 class="text-2xl font-semibold text-gray-800 dark:text-gray-100">作品管理</h1>
        <p class="text-sm text-gray-500 dark:text-gray-400 mt-1">
          管理平台所有作品，支持审核、屏蔽、设置精选等操作。
        </p>
      </div>
      <div class="flex items-center gap-3">
        <el-input
          v-model="filters.search"
          placeholder="搜索标题/描述/作者"
          clearable
          @clear="handleSearch"
          @keyup.enter="handleSearch"
          class="w-64"
        >
          <template #prefix>
            <el-icon><search /></el-icon>
          </template>
        </el-input>
        <el-select
          v-model="filters.status"
          placeholder="审核状态"
          clearable
          style="width: 140px"
          @change="handleSearch"
        >
          <el-option label="待审核" value="pending" />
          <el-option label="已通过" value="approved" />
          <el-option label="已拒绝" value="rejected" />
        </el-select>
        <el-select
          v-model="filters.is_blocked"
          placeholder="屏蔽状态"
          clearable
          style="width: 120px"
          @change="handleSearch"
        >
          <el-option label="已屏蔽" value="true" />
          <el-option label="未屏蔽" value="false" />
        </el-select>
        <el-select
          v-model="filters.is_featured"
          placeholder="精选状态"
          clearable
          style="width: 120px"
          @change="handleSearch"
        >
          <el-option label="精选" value="true" />
          <el-option label="非精选" value="false" />
        </el-select>
        <el-button type="primary" @click="handleSearch">
          <el-icon class="mr-1"><refresh /></el-icon>
          查询
        </el-button>
      </div>
    </div>

    <el-card>
      <template #header>
        <div class="flex items-center justify-between">
          <span class="text-base font-medium">作品列表</span>
          <div class="flex items-center gap-2">
            <div v-if="selectedWorks.length > 0" class="text-sm text-gray-600 mr-2">
              已选择 {{ selectedWorks.length }} 项
            </div>
            <el-button
              v-if="selectedWorks.length > 0"
              type="danger"
              size="small"
              @click="handleBatchDelete"
            >
              批量删除
            </el-button>
            <el-dropdown v-if="selectedWorks.length > 0" @command="handleBatchCommand">
              <el-button type="primary" size="small">
                批量操作<el-icon class="ml-1"><arrow-down /></el-icon>
              </el-button>
              <template #dropdown>
                <el-dropdown-menu>
                  <el-dropdown-item command="approve">批量审核通过</el-dropdown-item>
                  <el-dropdown-item command="reject">批量审核拒绝</el-dropdown-item>
                  <el-dropdown-item command="block">批量屏蔽</el-dropdown-item>
                  <el-dropdown-item command="unblock">批量取消屏蔽</el-dropdown-item>
                  <el-dropdown-item command="set_featured">批量设置精选</el-dropdown-item>
                  <el-dropdown-item command="unset_featured">批量取消精选</el-dropdown-item>
                </el-dropdown-menu>
              </template>
            </el-dropdown>
            <el-button text @click="fetchWorks">
              <el-icon><refresh-right /></el-icon>
            </el-button>
          </div>
        </div>
      </template>

      <el-table
        :data="works"
        v-loading="loading"
        size="large"
        border
        class="w-full"
        @selection-change="handleSelectionChange"
      >
        <el-table-column type="selection" width="55" />
        <el-table-column type="index" width="60" label="#" />
        
        <el-table-column label="作品" min-width="250">
          <template #default="{ row }">
            <div class="flex items-center gap-3">
              <el-image
                v-if="row.cover_url"
                :src="row.cover_url"
                fit="cover"
                class="w-20 h-20 rounded-md object-cover border border-gray-200"
              >
                <template #error>
                  <div class="w-20 h-20 bg-gray-100 flex items-center justify-center text-gray-400 text-xs">
                    无封面
                  </div>
                </template>
              </el-image>
              <div class="flex-1">
                <div class="font-medium text-gray-800 dark:text-gray-100 line-clamp-1">
                  {{ row.title || '未命名作品' }}
                </div>
                <div class="text-xs text-gray-500 dark:text-gray-400 mt-1 line-clamp-2">
                  {{ row.description || '无描述' }}
                </div>
                <div class="text-xs text-gray-500 dark:text-gray-400 mt-1">
                  {{ formatTime(row.created_at) }}
                </div>
              </div>
            </div>
          </template>
        </el-table-column>

        <el-table-column label="作者" width="120">
          <template #default="{ row }">
            <div class="text-sm text-gray-700 dark:text-gray-200">
              {{ row.user?.username || '-' }}
            </div>
          </template>
        </el-table-column>

        <el-table-column label="价格/数据" width="140">
          <template #default="{ row }">
            <div class="text-sm text-gray-600 dark:text-gray-300">
              <div>价格：<span class="font-semibold">{{ row.price }}</span> 积分</div>
              <div class="mt-1">点赞：{{ row.likes_count || 0 }} · 收藏：{{ row.favorites_count || 0 }}</div>
              <div class="mt-1">购买：{{ row.purchases_count || 0 }}</div>
            </div>
          </template>
        </el-table-column>

        <el-table-column label="状态" width="160">
          <template #default="{ row }">
            <div class="space-y-1">
              <el-tag :type="statusMap[row.status]?.type || 'info'" size="small">
                {{ statusMap[row.status]?.label || row.status }}
              </el-tag>
              <div v-if="row.is_blocked" class="mt-1">
                <el-tag type="danger" size="small">已屏蔽</el-tag>
              </div>
              <div v-if="row.is_featured" class="mt-1">
                <el-tag type="warning" size="small">精选</el-tag>
              </div>
            </div>
          </template>
        </el-table-column>

        <el-table-column label="操作" width="280" fixed="right">
          <template #default="{ row }">
            <div class="flex flex-wrap gap-2">
              <el-button
                v-if="row.status === 'pending'"
                size="small"
                type="primary"
                @click="approveWork(row)"
              >
                通过
              </el-button>
              <el-button
                v-if="row.status === 'pending'"
                size="small"
                type="danger"
                @click="rejectWork(row)"
              >
                驳回
              </el-button>
              <el-button
                v-if="!row.is_blocked"
                size="small"
                type="warning"
                @click="blockWork(row)"
              >
                屏蔽
              </el-button>
              <el-button
                v-if="row.is_blocked"
                size="small"
                type="success"
                @click="unblockWork(row)"
              >
                取消屏蔽
              </el-button>
              <el-button
                :type="row.is_featured ? 'warning' : 'info'"
                size="small"
                @click="toggleFeatured(row)"
              >
                {{ row.is_featured ? '取消精选' : '设为精选' }}
              </el-button>
              <el-button
                link
                type="primary"
                size="small"
                @click="viewWorkDetail(row)"
              >
                详情
              </el-button>
              <el-button
                link
                type="danger"
                size="small"
                @click="deleteWork(row)"
              >
                删除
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

    <!-- 作品详情对话框 -->
    <el-dialog
      title="作品详情"
      v-model="detailDialogVisible"
      width="800px"
      destroy-on-close
    >
      <div v-if="currentWork" class="space-y-4">
        <el-descriptions :column="2" border>
          <el-descriptions-item label="作品ID">{{ currentWork.id }}</el-descriptions-item>
          <el-descriptions-item label="标题">{{ currentWork.title }}</el-descriptions-item>
          <el-descriptions-item label="作者">{{ currentWork.user?.username }}</el-descriptions-item>
          <el-descriptions-item label="价格">{{ currentWork.price }} 积分</el-descriptions-item>
          <el-descriptions-item label="审核状态">
            <el-tag :type="statusMap[currentWork.status]?.type || 'info'" size="small">
              {{ statusMap[currentWork.status]?.label || currentWork.status }}
            </el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="是否屏蔽">
            <el-tag :type="currentWork.is_blocked ? 'danger' : 'success'" size="small">
              {{ currentWork.is_blocked ? '已屏蔽' : '未屏蔽' }}
            </el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="是否精选">
            <el-tag :type="currentWork.is_featured ? 'warning' : 'info'" size="small">
              {{ currentWork.is_featured ? '是' : '否' }}
            </el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="创建时间">{{ formatTime(currentWork.created_at) }}</el-descriptions-item>
          <el-descriptions-item label="点赞数">{{ currentWork.likes_count || 0 }}</el-descriptions-item>
          <el-descriptions-item label="收藏数">{{ currentWork.favorites_count || 0 }}</el-descriptions-item>
          <el-descriptions-item label="购买数">{{ currentWork.purchases_count || 0 }}</el-descriptions-item>
          <el-descriptions-item label="描述" :span="2">
            <div class="text-sm text-gray-600">{{ currentWork.description || '-' }}</div>
          </el-descriptions-item>
          <el-descriptions-item label="封面图" :span="2">
            <el-image
              v-if="currentWork.cover_url"
              :src="currentWork.cover_url"
              style="max-width: 300px; max-height: 200px"
              fit="contain"
            />
            <span v-else class="text-gray-400">无封面</span>
          </el-descriptions-item>
        </el-descriptions>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Search, Refresh, RefreshRight, ArrowDown } from '@element-plus/icons-vue'
import api from '../api'

const works = ref([])
const loading = ref(false)
const total = ref(0)
const page = ref(1)
const pageSize = ref(10)

const filters = reactive({
  search: '',
  status: '',
  is_blocked: '',
  is_featured: ''
})

const statusMap = {
  pending: { label: '待审核', type: 'warning' },
  approved: { label: '已通过', type: 'success' },
  rejected: { label: '已拒绝', type: 'danger' }
}

const detailDialogVisible = ref(false)
const currentWork = ref(null)
const selectedWorks = ref([])

const buildQuery = () => {
  const params = {
    page: page.value,
    page_size: pageSize.value
  }

  if (filters.search) {
    params.search = filters.search
  }
  if (filters.status) {
    params.status = filters.status
  }
  if (filters.is_blocked !== '') {
    params.is_blocked = filters.is_blocked
  }
  if (filters.is_featured !== '') {
    params.is_featured = filters.is_featured
  }

  return params
}

const fetchWorks = async () => {
  loading.value = true
  try {
    const response = await api.get('/works/admin/works/', {
      params: buildQuery()
    })
    const data = response.data
    if (data.results) {
      works.value = data.results
      total.value = data.count || 0
    } else if (Array.isArray(data)) {
      works.value = data
      total.value = data.length
    } else {
      works.value = []
      total.value = 0
    }
  } catch (error) {
    ElMessage.error(error?.response?.data?.message || '获取作品列表失败')
    works.value = []
    total.value = 0
  } finally {
    loading.value = false
  }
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
        inputPlaceholder: '可填写审核备注',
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
        inputPlaceholder: '请填写具体原因',
        inputValidator: (value) => {
          if (!value || !value.trim()) {
            return '驳回原因不能为空'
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
        inputPlaceholder: '屏蔽原因将通知给作者',
        inputValidator: (value) => {
          if (!value || !value.trim()) {
            return '屏蔽原因不能为空'
          }
          return true
        }
      }
    )
    await api.post(`/works/admin/works/${work.id}/block/`, {
      is_blocked: true,
      block_reason: reason.trim()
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
      is_blocked: false
    })
    ElMessage.success('已取消屏蔽')
    refreshAfterAction()
  } catch (error) {
    if (error === 'cancel' || error === 'close') return
    ElMessage.error(error?.response?.data?.message || '操作失败')
  }
}

const toggleFeatured = async (work) => {
  try {
    const action = work.is_featured ? '取消精选' : '设为精选'
    await ElMessageBox.confirm(
      `确认要${action}该作品吗？`,
      '确认操作',
      {
        confirmButtonText: '确认',
        cancelButtonText: '取消',
        type: 'info'
      }
    )
    await api.post(`/works/admin/works/${work.id}/set_featured/`, {
      is_featured: !work.is_featured
    })
    ElMessage.success(`${action}成功`)
    refreshAfterAction()
  } catch (error) {
    if (error === 'cancel' || error === 'close') return
    ElMessage.error(error?.response?.data?.message || '操作失败')
  }
}

const viewWorkDetail = async (work) => {
  try {
    const response = await api.get(`/works/admin/works/${work.id}/`)
    currentWork.value = response.data
    detailDialogVisible.value = true
  } catch (error) {
    ElMessage.error(error?.response?.data?.message || '获取作品详情失败')
  }
}

const formatTime = (value) => {
  if (!value) return '-'
  try {
    const date = new Date(value)
    return date.toLocaleString('zh-CN')
  } catch (error) {
    return value
  }
}

const handleSelectionChange = (selection) => {
  selectedWorks.value = selection
}

const deleteWork = async (work) => {
  try {
    await ElMessageBox.confirm(
      `确认要删除作品"${work.title || '未命名作品'}"吗？此操作不可恢复！`,
      '确认删除',
      {
        confirmButtonText: '确认删除',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    await api.delete(`/works/admin/works/${work.id}/delete/`)
    ElMessage.success('作品已删除')
    refreshAfterAction()
  } catch (error) {
    if (error === 'cancel' || error === 'close') return
    ElMessage.error(error?.response?.data?.message || '删除失败')
  }
}

const handleBatchDelete = async () => {
  if (selectedWorks.value.length === 0) {
    ElMessage.warning('请先选择要删除的作品')
    return
  }
  
  try {
    await ElMessageBox.confirm(
      `确认要删除选中的 ${selectedWorks.value.length} 个作品吗？此操作不可恢复！`,
      '确认批量删除',
      {
        confirmButtonText: '确认删除',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    await handleBatchOperation('delete')
  } catch (error) {
    if (error === 'cancel' || error === 'close') return
  }
}

const handleBatchCommand = async (command) => {
  if (selectedWorks.value.length === 0) {
    ElMessage.warning('请先选择要操作的作品')
    return
  }
  
  let needReason = false
  let needConfirm = true
  let confirmMessage = ''
  let action = command
  
  switch (command) {
    case 'approve':
      confirmMessage = `确认要批量审核通过选中的 ${selectedWorks.value.length} 个作品吗？`
      break
    case 'reject':
      needReason = true
      confirmMessage = `确认要批量审核拒绝选中的 ${selectedWorks.value.length} 个作品吗？`
      break
    case 'block':
      needReason = true
      confirmMessage = `确认要批量屏蔽选中的 ${selectedWorks.value.length} 个作品吗？`
      break
    case 'unblock':
      confirmMessage = `确认要批量取消屏蔽选中的 ${selectedWorks.value.length} 个作品吗？`
      break
    case 'set_featured':
      confirmMessage = `确认要批量设置精选选中的 ${selectedWorks.value.length} 个作品吗？`
      break
    case 'unset_featured':
      confirmMessage = `确认要批量取消精选选中的 ${selectedWorks.value.length} 个作品吗？`
      break
  }
  
  try {
    if (needConfirm) {
      await ElMessageBox.confirm(confirmMessage, '确认操作', {
        confirmButtonText: '确认',
        cancelButtonText: '取消',
        type: 'info'
      })
    }
    
    let reason = ''
    let comment = ''
    
    if (needReason) {
      const { value: inputReason } = await ElMessageBox.prompt(
        command === 'reject' ? '请输入驳回原因（必填）' : '请输入屏蔽原因（必填）',
        '请输入原因',
        {
          confirmButtonText: '确认',
          cancelButtonText: '取消',
          inputPlaceholder: '请填写具体原因',
          inputValidator: (value) => {
            if (!value || !value.trim()) {
              return '原因不能为空'
            }
            return true
          }
        }
      )
      reason = inputReason.trim()
      
      if (command === 'approve') {
        const { value: inputComment } = await ElMessageBox.prompt(
          '请输入审核备注（可选）',
          '审核备注',
          {
            confirmButtonText: '确认',
            cancelButtonText: '跳过',
            inputPlaceholder: '可填写审核备注',
            inputValue: ''
          }
        ).catch(() => ({ value: '' }))
        comment = inputComment || ''
      }
    } else if (command === 'approve') {
      const { value: inputComment } = await ElMessageBox.prompt(
        '请输入审核备注（可选）',
        '审核备注',
        {
          confirmButtonText: '确认',
          cancelButtonText: '跳过',
          inputPlaceholder: '可填写审核备注',
          inputValue: ''
        }
      ).catch(() => ({ value: '' }))
      comment = inputComment || ''
    }
    
    await handleBatchOperation(action, reason, comment)
  } catch (error) {
    if (error === 'cancel' || error === 'close') return
    ElMessage.error(error?.response?.data?.message || '操作失败')
  }
}

const handleBatchOperation = async (action, reason = '', comment = '') => {
  if (selectedWorks.value.length === 0) {
    ElMessage.warning('请先选择要操作的作品')
    return
  }
  
  const workIds = selectedWorks.value.map(work => work.id)
  
  try {
    const response = await api.post('/works/admin/works/batch/', {
      work_ids: workIds,
      action: action,
      reason: reason,
      comment: comment
    })
    
    const data = response.data
    if (data.success) {
      ElMessage.success(data.message || '批量操作完成')
      selectedWorks.value = []
      refreshAfterAction()
    } else {
      ElMessage.error(data.message || '批量操作失败')
    }
  } catch (error) {
    ElMessage.error(error?.response?.data?.message || '批量操作失败')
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

.line-clamp-2 {
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}
</style>

