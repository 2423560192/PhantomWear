<template>
  <div class="space-y-6">
    <div class="flex flex-col md:flex-row md:items-center md:justify-between gap-4">
      <div>
        <h1 class="text-2xl font-semibold text-gray-800 dark:text-gray-100">积分管理</h1>
        <p class="text-sm text-gray-500 dark:text-gray-400 mt-1">
          查看积分审计记录，管理充值套餐。
        </p>
      </div>
      <div class="flex items-center gap-3" v-if="activeTab === 'audits'">
        <el-input
          v-model="filters.username"
          placeholder="搜索用户名"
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
          v-model="filters.feature"
          placeholder="功能类型"
          clearable
          style="width: 180px"
          @change="handleSearch"
        >
          <el-option
            v-for="item in featureOptions"
            :key="item.value"
            :label="item.label"
            :value="item.value"
          />
        </el-select>
        <el-button type="primary" @click="handleSearch">
          <el-icon class="mr-1"><refresh /></el-icon>
          查询
        </el-button>
        <el-button @click="handleExport">导出</el-button>
      </div>
      <div class="flex items-center gap-3" v-if="activeTab === 'packages'">
        <el-button type="primary" @click="openCreateDialog">
          <el-icon class="mr-1"><Plus /></el-icon>
          新建套餐
        </el-button>
      </div>
    </div>

    <el-tabs v-model="activeTab" @tab-change="handleTabChange">
      <el-tab-pane label="积分审计" name="audits">
        <el-card>
      <el-table
        :data="audits"
        v-loading="loading"
        size="large"
        border
        class="w-full"
      >
        <el-table-column type="index" width="60" label="#" />
        
        <el-table-column label="用户" width="140">
          <template #default="{ row }">
            <div class="font-medium text-gray-800 dark:text-gray-100">
              {{ row.username }}
            </div>
          </template>
        </el-table-column>

        <el-table-column label="功能类型" width="160">
          <template #default="{ row }">
            <el-tag :type="getFeatureTagType(row.feature)" size="small">
              {{ getFeatureLabel(row.feature) }}
            </el-tag>
          </template>
        </el-table-column>

        <el-table-column label="积分变动" width="180">
          <template #default="{ row }">
            <div class="flex items-center gap-2">
              <span class="text-sm text-gray-600 dark:text-gray-400">
                {{ row.before_score || 0 }}
              </span>
              <el-icon :class="row.delta >= 0 ? 'text-green-600' : 'text-red-600'">
                <arrow-right v-if="row.delta >= 0" />
                <arrow-left v-else />
              </el-icon>
              <span
                class="font-semibold"
                :class="row.delta >= 0 ? 'text-green-600' : 'text-red-600'"
              >
                {{ row.delta >= 0 ? '+' : '' }}{{ row.delta }}
              </span>
              <el-icon class="text-gray-400">
                <arrow-right />
              </el-icon>
              <span class="text-sm font-semibold text-primary-600">
                {{ row.after_score || 0 }}
              </span>
            </div>
          </template>
        </el-table-column>

        <el-table-column label="变动时间" width="180">
          <template #default="{ row }">
            <div class="text-sm text-gray-600 dark:text-gray-300">
              {{ formatTime(row.created_at) }}
            </div>
          </template>
        </el-table-column>

        <el-table-column label="备注信息" min-width="200">
          <template #default="{ row }">
            <div class="text-sm text-gray-600 dark:text-gray-300">
              <div v-if="row.extra">
                <div v-if="row.extra.reason">原因：{{ row.extra.reason }}</div>
                <div v-if="row.extra.admin" class="mt-1 text-xs text-gray-500">
                  操作人：{{ row.extra.admin }}
                </div>
                <div v-if="row.extra.work_id" class="mt-1 text-xs text-gray-500">
                  作品ID：{{ row.extra.work_id }}
                </div>
              </div>
              <div v-else class="text-gray-400">-</div>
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
          :page-sizes="[20, 50, 100]"
          @current-change="handlePageChange"
          @size-change="handleSizeChange"
        />
      </div>
        </el-card>

        <!-- 统计卡片 -->
        <div class="grid grid-cols-1 md:grid-cols-4 gap-4 mt-6">
          <el-card>
            <div class="text-sm text-gray-500 dark:text-gray-400">总记录数</div>
            <div class="text-2xl font-semibold text-gray-800 dark:text-gray-100 mt-2">
              {{ total }}
            </div>
          </el-card>
          <el-card>
            <div class="text-sm text-gray-500 dark:text-gray-400">今日变动</div>
            <div class="text-2xl font-semibold text-primary-600 mt-2">
              {{ todayCount }}
            </div>
          </el-card>
          <el-card>
            <div class="text-sm text-gray-500 dark:text-gray-400">今日增加</div>
            <div class="text-2xl font-semibold text-green-600 mt-2">
              +{{ todayAdd }}
            </div>
          </el-card>
          <el-card>
            <div class="text-sm text-gray-500 dark:text-gray-400">今日减少</div>
            <div class="text-2xl font-semibold text-red-600 mt-2">
              {{ todaySubtract }}
            </div>
          </el-card>
        </div>
      </el-tab-pane>

      <el-tab-pane label="套餐管理" name="packages">
        <el-card>
          <el-table
            :data="packages"
            v-loading="packagesLoading"
            size="large"
            border
            class="w-full"
          >
            <el-table-column type="index" width="60" label="#" />
            
            <el-table-column label="套餐ID" width="120">
              <template #default="{ row }">
                <div class="font-medium text-gray-800 dark:text-gray-100">
                  {{ row.package_id }}
                </div>
              </template>
            </el-table-column>

            <el-table-column label="套餐名称" min-width="150">
              <template #default="{ row }">
                <div class="font-medium text-gray-800 dark:text-gray-100">
                  {{ row.name }}
                </div>
                <div v-if="row.description" class="text-xs text-gray-500 dark:text-gray-400 mt-1">
                  {{ row.description }}
                </div>
              </template>
            </el-table-column>

            <el-table-column label="价格" width="120">
              <template #default="{ row }">
                <div class="font-semibold text-primary-600">
                  ¥{{ row.price }}
                </div>
              </template>
            </el-table-column>

            <el-table-column label="积分" width="120">
              <template #default="{ row }">
                <div class="font-semibold text-green-600">
                  {{ row.score }}
                </div>
              </template>
            </el-table-column>

            <el-table-column label="状态" width="100">
              <template #default="{ row }">
                <el-tag :type="row.is_active ? 'success' : 'info'" size="small">
                  {{ row.is_active ? '启用' : '禁用' }}
                </el-tag>
              </template>
            </el-table-column>

            <el-table-column label="排序" width="80">
              <template #default="{ row }">
                {{ row.sort_order }}
              </template>
            </el-table-column>

            <el-table-column label="操作" width="180" fixed="right">
              <template #default="{ row }">
                <el-button
                  type="primary"
                  link
                  size="small"
                  @click="openEditDialog(row)"
                >
                  编辑
                </el-button>
                <el-button
                  type="danger"
                  link
                  size="small"
                  @click="handleDelete(row)"
                >
                  删除
                </el-button>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-tab-pane>
    </el-tabs>

    <!-- 套餐编辑对话框 -->
    <el-dialog
      v-model="dialogVisible"
      :title="dialogTitle"
      width="600px"
      @close="resetDialog"
    >
      <el-form
        ref="formRef"
        :model="formData"
        :rules="formRules"
        label-width="100px"
      >
        <el-form-item label="套餐ID" prop="package_id">
          <el-input
            v-model="formData.package_id"
            placeholder="如：p1, p2"
            :disabled="isEdit"
          />
        </el-form-item>
        <el-form-item label="套餐名称" prop="name">
          <el-input v-model="formData.name" placeholder="如：基础套餐" />
        </el-form-item>
        <el-form-item label="价格" prop="price">
          <el-input-number
            v-model="formData.price"
            :min="0.01"
            :precision="2"
            :step="1"
            style="width: 100%"
          />
        </el-form-item>
        <el-form-item label="积分数量" prop="score">
          <el-input-number
            v-model="formData.score"
            :min="1"
            :step="1"
            style="width: 100%"
          />
        </el-form-item>
        <el-form-item label="排序" prop="sort_order">
          <el-input-number
            v-model="formData.sort_order"
            :min="0"
            :step="1"
            style="width: 100%"
          />
          <div class="text-xs text-gray-500 mt-1">数字越小越靠前</div>
        </el-form-item>
        <el-form-item label="描述" prop="description">
          <el-input
            v-model="formData.description"
            type="textarea"
            :rows="3"
            placeholder="套餐描述信息（可选）"
          />
        </el-form-item>
        <el-form-item label="状态" prop="is_active">
          <el-switch v-model="formData.is_active" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSubmit" :loading="submitting">
          确定
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Search, Refresh, ArrowRight, ArrowLeft, Plus } from '@element-plus/icons-vue'
import dayjs from 'dayjs'
import api from '../api'

const activeTab = ref('audits')
const audits = ref([])
const loading = ref(false)
const total = ref(0)
const page = ref(1)
const pageSize = ref(50)

// 套餐管理
const packages = ref([])
const packagesLoading = ref(false)
const dialogVisible = ref(false)
const isEdit = ref(false)
const submitting = ref(false)
const formRef = ref(null)
const formData = reactive({
  package_id: '',
  name: '',
  price: 0,
  score: 0,
  sort_order: 0,
  description: '',
  is_active: true
})

const formRules = {
  package_id: [{ required: true, message: '请输入套餐ID', trigger: 'blur' }],
  name: [{ required: true, message: '请输入套餐名称', trigger: 'blur' }],
  price: [{ required: true, message: '请输入价格', trigger: 'blur' }],
  score: [{ required: true, message: '请输入积分数量', trigger: 'blur' }]
}

const dialogTitle = computed(() => {
  return isEdit.value ? '编辑套餐' : '新建套餐'
})

const filters = reactive({
  username: '',
  feature: ''
})

const featureOptions = [
  { value: 'REGISTER', label: '注册奖励' },
  { value: 'DAILY_LOGIN', label: '每日登录' },
  { value: 'UPLOAD_WORK', label: '上传作品' },
  { value: 'WORK_APPROVED', label: '作品审核通过' },
  { value: 'WORK_PURCHASED', label: '作品被购买' },
  { value: 'PURCHASE_WORK', label: '购买作品' },
  { value: 'MANUAL_ADD', label: '管理员手动调整' },
  { value: 'REFUND', label: '退款' },
  { value: 'OTHER', label: '其他' }
]

const buildQuery = () => {
  const params = {
    limit: pageSize.value * page.value // 简单分页，后端限制数量
  }

  if (filters.username) {
    params.username = filters.username
  }
  if (filters.feature) {
    params.feature = filters.feature
  }

  return params
}

const fetchAudits = async () => {
  loading.value = true
  try {
    const response = await api.get('/admin/score-audits/', {
      params: buildQuery()
    })
    const data = response.data?.data || []
    
    // 客户端分页
    const start = (page.value - 1) * pageSize.value
    const end = start + pageSize.value
    audits.value = data.slice(start, end)
    total.value = data.length
  } catch (error) {
    ElMessage.error(error?.response?.data?.message || '获取积分审计记录失败')
    audits.value = []
    total.value = 0
  } finally {
    loading.value = false
  }
}

const handleSearch = () => {
  page.value = 1
  fetchAudits()
}

const handlePageChange = (newPage) => {
  page.value = newPage
  fetchAudits()
}

const handleSizeChange = (newSize) => {
  pageSize.value = newSize
  page.value = 1
  fetchAudits()
}

const handleExport = () => {
  ElMessage.info('导出功能开发中...')
}

const getFeatureLabel = (feature) => {
  const item = featureOptions.find(opt => opt.value === feature)
  return item ? item.label : feature
}

const getFeatureTagType = (feature) => {
  const typeMap = {
    'REGISTER': 'success',
    'DAILY_LOGIN': 'info',
    'UPLOAD_WORK': 'primary',
    'WORK_APPROVED': 'success',
    'WORK_PURCHASED': 'success',
    'PURCHASE_WORK': 'warning',
    'MANUAL_ADD': 'danger',
    'REFUND': 'info',
    'OTHER': ''
  }
  return typeMap[feature] || ''
}

const todayCount = computed(() => {
  const today = dayjs().format('YYYY-MM-DD')
  return audits.value.filter(audit => {
    return dayjs(audit.created_at).format('YYYY-MM-DD') === today
  }).length
})

const todayAdd = computed(() => {
  const today = dayjs().format('YYYY-MM-DD')
  return audits.value
    .filter(audit => {
      return dayjs(audit.created_at).format('YYYY-MM-DD') === today && audit.delta > 0
    })
    .reduce((sum, audit) => sum + audit.delta, 0)
})

const todaySubtract = computed(() => {
  const today = dayjs().format('YYYY-MM-DD')
  return audits.value
    .filter(audit => {
      return dayjs(audit.created_at).format('YYYY-MM-DD') === today && audit.delta < 0
    })
    .reduce((sum, audit) => sum + Math.abs(audit.delta), 0)
})

const formatTime = (value) => {
  if (!value) return '-'
  try {
    return dayjs(value).format('YYYY-MM-DD HH:mm:ss')
  } catch (error) {
    return value
  }
}

const handleTabChange = (tab) => {
  if (tab === 'packages') {
    fetchPackages()
  }
}

const fetchPackages = async () => {
  packagesLoading.value = true
  try {
    const response = await api.get('/admin/packages/')
    packages.value = response.data?.results || response.data || []
  } catch (error) {
    ElMessage.error(error?.response?.data?.message || '获取套餐列表失败')
    packages.value = []
  } finally {
    packagesLoading.value = false
  }
}

const openCreateDialog = () => {
  isEdit.value = false
  resetDialog()
  dialogVisible.value = true
}

const openEditDialog = (row) => {
  isEdit.value = true
  formData.package_id = row.package_id
  formData.name = row.name
  formData.price = parseFloat(row.price)
  formData.score = row.score
  formData.sort_order = row.sort_order
  formData.description = row.description || ''
  formData.is_active = row.is_active
  dialogVisible.value = true
}

const resetDialog = () => {
  formData.package_id = ''
  formData.name = ''
  formData.price = 0
  formData.score = 0
  formData.sort_order = 0
  formData.description = ''
  formData.is_active = true
  formRef.value?.clearValidate()
}

const handleSubmit = async () => {
  if (!formRef.value) return
  
  await formRef.value.validate(async (valid) => {
    if (!valid) return
    
    submitting.value = true
    try {
      if (isEdit.value) {
        await api.put(`/admin/packages/${formData.package_id}/`, formData)
        ElMessage.success('套餐更新成功')
      } else {
        await api.post('/admin/packages/', formData)
        ElMessage.success('套餐创建成功')
      }
      dialogVisible.value = false
      fetchPackages()
    } catch (error) {
      ElMessage.error(error?.response?.data?.message || '操作失败')
    } finally {
      submitting.value = false
    }
  })
}

const handleDelete = async (row) => {
  try {
    await ElMessageBox.confirm(
      `确定要删除套餐 "${row.name}" 吗？`,
      '确认删除',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    
    await api.delete(`/admin/packages/${row.package_id}/`)
    ElMessage.success('删除成功')
    fetchPackages()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error(error?.response?.data?.message || '删除失败')
    }
  }
}

onMounted(() => {
  fetchAudits()
})
</script>

<style scoped>
</style>

