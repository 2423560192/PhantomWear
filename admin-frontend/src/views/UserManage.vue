<template>
  <div class="space-y-6">
    <div class="flex flex-col md:flex-row md:items-center md:justify-between gap-4">
      <div>
        <h1 class="text-2xl font-semibold text-gray-800 dark:text-gray-100">用户管理</h1>
        <p class="text-sm text-gray-500 dark:text-gray-400 mt-1">
          管理平台用户，支持查看、编辑、设置管理员权限和调整积分。
        </p>
      </div>
      <div class="flex items-center gap-3">
        <el-input
          v-model="filters.search"
          placeholder="搜索用户名/手机号/邮箱"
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
          v-model="filters.is_active"
          placeholder="激活状态"
          clearable
          style="width: 120px"
          @change="handleSearch"
        >
          <el-option label="已激活" value="true" />
          <el-option label="未激活" value="false" />
        </el-select>
        <el-select
          v-model="filters.is_staff"
          placeholder="管理员"
          clearable
          style="width: 120px"
          @change="handleSearch"
        >
          <el-option label="是" value="true" />
          <el-option label="否" value="false" />
        </el-select>
        <el-button type="primary" @click="handleSearch">
          <el-icon class="mr-1"><refresh /></el-icon>
          查询
        </el-button>
      </div>
    </div>

    <el-card>
      <el-table
        :data="users"
        v-loading="loading"
        size="large"
        border
        class="w-full"
      >
        <el-table-column type="index" width="60" label="#" />
        
        <el-table-column label="用户信息" min-width="200">
          <template #default="{ row }">
            <div>
              <div class="font-medium text-gray-800 dark:text-gray-100">
                {{ row.username }}
              </div>
              <div class="text-xs text-gray-500 dark:text-gray-400 mt-1 space-y-0.5">
                <div v-if="row.phone">手机：{{ row.phone }}</div>
                <div v-if="row.email">邮箱：{{ row.email }}</div>
                <div>注册时间：{{ formatTime(row.created_at) }}</div>
              </div>
            </div>
          </template>
        </el-table-column>

        <el-table-column label="状态" width="120">
          <template #default="{ row }">
            <div class="space-y-1">
              <el-tag :type="row.is_active ? 'success' : 'danger'" size="small">
                {{ row.is_active ? '已激活' : '未激活' }}
              </el-tag>
              <div v-if="row.is_staff" class="mt-1">
                <el-tag type="warning" size="small">管理员</el-tag>
              </div>
              <div v-if="row.is_superuser" class="mt-1">
                <el-tag type="danger" size="small">超级管理员</el-tag>
              </div>
            </div>
          </template>
        </el-table-column>

        <el-table-column label="积分/作品" width="140">
          <template #default="{ row }">
            <div class="text-sm text-gray-600 dark:text-gray-300">
              <div>积分：<span class="font-semibold text-primary-600">{{ row.count || 0 }}</span></div>
              <div class="mt-1">作品：{{ row.works_count || 0 }}</div>
            </div>
          </template>
        </el-table-column>

        <el-table-column label="收益" width="120">
          <template #default="{ row }">
            <div class="text-sm text-gray-600 dark:text-gray-300">
              <span class="font-semibold text-green-600">{{ row.total_earnings || 0 }}</span> 积分
            </div>
          </template>
        </el-table-column>

        <el-table-column label="操作" width="280" fixed="right">
          <template #default="{ row }">
            <div class="flex flex-wrap gap-2">
              <el-button size="small" @click="viewUserDetail(row)">详情</el-button>
              <el-button size="small" type="primary" @click="editUser(row)">编辑</el-button>
              <el-button
                v-if="userStore.user?.is_superuser"
                size="small"
                :type="row.is_staff ? 'warning' : 'success'"
                @click="toggleStaff(row)"
              >
                {{ row.is_staff ? '取消管理员' : '设为管理员' }}
              </el-button>
              <el-button size="small" type="info" @click="adjustScore(row)">调整积分</el-button>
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

    <!-- 用户详情对话框 -->
    <el-dialog
      title="用户详情"
      v-model="detailDialogVisible"
      width="600px"
      destroy-on-close
    >
      <div v-if="currentUser" class="space-y-4">
        <el-descriptions :column="2" border>
          <el-descriptions-item label="用户名">{{ currentUser.username }}</el-descriptions-item>
          <el-descriptions-item label="手机号">{{ currentUser.phone || '-' }}</el-descriptions-item>
          <el-descriptions-item label="邮箱">{{ currentUser.email || '-' }}</el-descriptions-item>
          <el-descriptions-item label="注册时间">{{ formatTime(currentUser.created_at) }}</el-descriptions-item>
          <el-descriptions-item label="最后登录">{{ formatTime(currentUser.last_login) || '-' }}</el-descriptions-item>
          <el-descriptions-item label="状态">
            <el-tag :type="currentUser.is_active ? 'success' : 'danger'" size="small">
              {{ currentUser.is_active ? '已激活' : '未激活' }}
            </el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="管理员">
            <el-tag :type="currentUser.is_staff ? 'warning' : 'info'" size="small">
              {{ currentUser.is_staff ? '是' : '否' }}
            </el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="超级管理员">
            <el-tag :type="currentUser.is_superuser ? 'danger' : 'info'" size="small">
              {{ currentUser.is_superuser ? '是' : '否' }}
            </el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="当前积分">
            <span class="font-semibold text-primary-600">{{ currentUser.count || 0 }}</span>
          </el-descriptions-item>
          <el-descriptions-item label="作品数量">{{ currentUser.works_count || 0 }}</el-descriptions-item>
          <el-descriptions-item label="总收益">
            <span class="font-semibold text-green-600">{{ currentUser.total_earnings || 0 }}</span> 积分
          </el-descriptions-item>
        </el-descriptions>
      </div>
    </el-dialog>

    <!-- 编辑用户对话框 -->
    <el-dialog
      title="编辑用户"
      v-model="editDialogVisible"
      width="500px"
      destroy-on-close
    >
      <el-form
        ref="editFormRef"
        :model="editForm"
        :rules="editRules"
        label-width="100px"
      >
        <el-form-item label="激活状态" prop="is_active">
          <el-switch v-model="editForm.is_active" />
        </el-form-item>
        <el-form-item label="管理员" prop="is_staff" v-if="userStore.user?.is_superuser">
          <el-switch v-model="editForm.is_staff" />
        </el-form-item>
        <el-form-item label="超级管理员" prop="is_superuser" v-if="userStore.user?.is_superuser">
          <el-switch v-model="editForm.is_superuser" />
        </el-form-item>
        <el-form-item label="积分余额" prop="count">
          <el-input-number v-model="editForm.count" :min="0" style="width: 100%" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="editDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="editLoading" @click="submitEdit">保存</el-button>
      </template>
    </el-dialog>

    <!-- 调整积分对话框 -->
    <el-dialog
      title="调整积分"
      v-model="scoreDialogVisible"
      width="450px"
      destroy-on-close
    >
      <el-form
        ref="scoreFormRef"
        :model="scoreForm"
        :rules="scoreRules"
        label-width="100px"
      >
        <el-form-item label="当前积分">
          <span class="text-lg font-semibold text-primary-600">{{ currentUser?.count || 0 }}</span>
        </el-form-item>
        <el-form-item label="变动类型" prop="delta">
          <el-radio-group v-model="scoreForm.deltaType" @change="handleDeltaTypeChange">
            <el-radio label="add">增加</el-radio>
            <el-radio label="subtract">减少</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="变动数量" prop="delta">
          <el-input-number
            v-model="scoreForm.delta"
            :min="1"
            :max="scoreForm.deltaType === 'subtract' ? (currentUser?.count || 0) : 999999"
            style="width: 100%"
          />
        </el-form-item>
        <el-form-item label="调整后积分">
          <span class="text-lg font-semibold" :class="scoreForm.deltaType === 'add' ? 'text-green-600' : 'text-red-600'">
            {{ calculateAfterScore() }}
          </span>
        </el-form-item>
        <el-form-item label="调整原因" prop="reason">
          <el-input
            v-model="scoreForm.reason"
            type="textarea"
            :rows="3"
            placeholder="请输入调整原因（可选）"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="scoreDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="scoreLoading" @click="submitScoreAdjust">确认调整</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Search, Refresh } from '@element-plus/icons-vue'
import api from '../api'
import { useUserStore } from '../stores/user'

const userStore = useUserStore()

const users = ref([])
const loading = ref(false)
const total = ref(0)
const page = ref(1)
const pageSize = ref(10)

const filters = reactive({
  search: '',
  is_active: '',
  is_staff: ''
})

const detailDialogVisible = ref(false)
const currentUser = ref(null)

const editDialogVisible = ref(false)
const editLoading = ref(false)
const editFormRef = ref(null)
const editForm = reactive({
  id: null,
  is_active: true,
  is_staff: false,
  is_superuser: false,
  count: 0
})

const editRules = {
  count: [{ required: true, message: '请输入积分余额', trigger: 'blur' }]
}

const scoreDialogVisible = ref(false)
const scoreLoading = ref(false)
const scoreFormRef = ref(null)
const scoreForm = reactive({
  deltaType: 'add',
  delta: 1,
  reason: '管理员手动调整'
})

const scoreRules = {
  delta: [{ required: true, message: '请输入变动数量', trigger: 'blur' }]
}

const buildQuery = () => {
  const params = {
    page: page.value,
    page_size: pageSize.value
  }

  if (filters.search) {
    params.search = filters.search
  }
  if (filters.is_active !== '') {
    params.is_active = filters.is_active
  }
  if (filters.is_staff !== '') {
    params.is_staff = filters.is_staff
  }

  return params
}

const fetchUsers = async () => {
  loading.value = true
  try {
    const response = await api.get('/admin/users/', {
      params: buildQuery()
    })
    const data = response.data
    if (data.results) {
      users.value = data.results
      total.value = data.count || 0
    } else if (Array.isArray(data)) {
      users.value = data
      total.value = data.length
    } else {
      users.value = []
      total.value = 0
    }
  } catch (error) {
    ElMessage.error(error?.response?.data?.message || '获取用户列表失败')
    users.value = []
    total.value = 0
  } finally {
    loading.value = false
  }
}

const handleSearch = () => {
  page.value = 1
  fetchUsers()
}

const handlePageChange = (newPage) => {
  page.value = newPage
  fetchUsers()
}

const handleSizeChange = (newSize) => {
  pageSize.value = newSize
  page.value = 1
  fetchUsers()
}

const viewUserDetail = async (user) => {
  try {
    const response = await api.get(`/admin/users/${user.username}/`)
    currentUser.value = response.data
    detailDialogVisible.value = true
  } catch (error) {
    ElMessage.error(error?.response?.data?.message || '获取用户详情失败')
  }
}

const editUser = (user) => {
  editForm.id = user.id
  editForm.is_active = user.is_active
  editForm.is_staff = user.is_staff
  editForm.is_superuser = user.is_superuser || false
  editForm.count = user.count || 0
  currentUser.value = user
  editDialogVisible.value = true
}

const submitEdit = async () => {
  if (!editFormRef.value) return
  await editFormRef.value.validate(async (valid) => {
    if (!valid) return
    editLoading.value = true
    try {
      await api.patch(`/admin/users/${currentUser.value.username}/`, {
        is_active: editForm.is_active,
        is_staff: editForm.is_staff,
        is_superuser: editForm.is_superuser,
        count: editForm.count
      })
      ElMessage.success('更新成功')
      editDialogVisible.value = false
      fetchUsers()
    } catch (error) {
      ElMessage.error(error?.response?.data?.message || '更新失败')
    } finally {
      editLoading.value = false
    }
  })
}

const toggleStaff = async (user) => {
  try {
    const action = user.is_staff ? '取消管理员权限' : '设置为管理员'
    await ElMessageBox.confirm(
      `确认要${action}吗？`,
      '确认操作',
      {
        confirmButtonText: '确认',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    await api.post(`/admin/users/${user.username}/set_staff/`, {
      is_staff: !user.is_staff
    })
    ElMessage.success(`${action}成功`)
    fetchUsers()
  } catch (error) {
    if (error === 'cancel' || error === 'close') return
    ElMessage.error(error?.response?.data?.message || '操作失败')
  }
}

const adjustScore = (user) => {
  currentUser.value = user
  scoreForm.deltaType = 'add'
  scoreForm.delta = 1
  scoreForm.reason = '管理员手动调整'
  scoreDialogVisible.value = true
}

const handleDeltaTypeChange = () => {
  scoreForm.delta = 1
}

const calculateAfterScore = () => {
  if (!currentUser.value) return 0
  const current = currentUser.value.count || 0
  const delta = scoreForm.delta || 0
  if (scoreForm.deltaType === 'add') {
    return current + delta
  } else {
    return Math.max(0, current - delta)
  }
}

const submitScoreAdjust = async () => {
  if (!scoreFormRef.value) return
  await scoreFormRef.value.validate(async (valid) => {
    if (!valid) return
    scoreLoading.value = true
    try {
      const delta = scoreForm.deltaType === 'add' ? scoreForm.delta : -scoreForm.delta
      await api.post(`/admin/users/${currentUser.value.username}/adjust_score/`, {
        delta: delta,
        reason: scoreForm.reason || '管理员手动调整'
      })
      ElMessage.success('积分调整成功')
      scoreDialogVisible.value = false
      fetchUsers()
    } catch (error) {
      ElMessage.error(error?.response?.data?.message || '积分调整失败')
    } finally {
      scoreLoading.value = false
    }
  })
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

onMounted(() => {
  fetchUsers()
})
</script>

<style scoped>
</style>

