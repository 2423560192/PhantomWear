<template>
  <div class="space-y-6">
    <!-- 页面标题 -->
    <div class="flex flex-col md:flex-row md:items-center md:justify-between gap-4">
      <div>
        <div class="flex items-center gap-2 text-gray-900 dark:text-white mb-1">
          <el-icon class="text-blue-500 text-xl">
            <EditPen />
          </el-icon>
          <h1 class="text-2xl font-semibold">提示词模板管理</h1>
        </div>
        <p class="text-sm text-gray-500 dark:text-gray-400">
          管理AI功能的提示词模板，支持创建、编辑、删除和设置默认模板
        </p>
      </div>
      <div class="flex items-center gap-3">
        <el-select
          v-model="filters.template_type"
          placeholder="模板类型"
          clearable
          style="width: 180px"
          @change="handleFilterChange"
        >
          <el-option
            v-for="item in templateTypeOptions"
            :key="item.value"
            :value="item.value"
            :label="item.label"
          />
        </el-select>
        <el-select
          v-model="filters.is_active"
          placeholder="状态"
          clearable
          style="width: 120px"
          @change="handleFilterChange"
        >
          <el-option label="启用" :value="true" />
          <el-option label="禁用" :value="false" />
        </el-select>
        <el-button type="primary" @click="openCreateDialog">
          <el-icon class="mr-1"><Plus /></el-icon>
          新建模板
        </el-button>
      </div>
    </div>

    <!-- 统计卡片 -->
    <div class="grid grid-cols-1 md:grid-cols-3 lg:grid-cols-4 gap-4">
      <el-card class="cursor-pointer hover:shadow-lg transition-shadow" @click="handleTypeFilter('')">
        <div class="text-sm text-gray-600 dark:text-gray-400 mb-1">模板总数</div>
        <div class="text-2xl font-bold text-gray-800 dark:text-gray-100">{{ stats.total }}</div>
      </el-card>
      <el-card 
        class="cursor-pointer hover:shadow-lg transition-shadow" 
        @click="handleTypeFilter('extract_basic')"
        :class="{ 'ring-2 ring-blue-500': filters.template_type === 'extract_basic' }"
      >
        <div class="text-sm text-gray-600 dark:text-gray-400 mb-1">普通版提取</div>
        <div class="text-2xl font-bold text-blue-500">{{ stats.extract_basic }}</div>
      </el-card>
      <el-card 
        class="cursor-pointer hover:shadow-lg transition-shadow" 
        @click="handleTypeFilter('extract_premium')"
        :class="{ 'ring-2 ring-green-500': filters.template_type === 'extract_premium' }"
      >
        <div class="text-sm text-gray-600 dark:text-gray-400 mb-1">进阶版提取</div>
        <div class="text-2xl font-bold text-green-500">{{ stats.extract_premium }}</div>
      </el-card>
      <el-card 
        class="cursor-pointer hover:shadow-lg transition-shadow" 
        @click="handleTypeFilter('extract_enhanced')"
        :class="{ 'ring-2 ring-purple-500': filters.template_type === 'extract_enhanced' }"
      >
        <div class="text-sm text-gray-600 dark:text-gray-400 mb-1">增强版提取</div>
        <div class="text-2xl font-bold text-purple-500">{{ stats.extract_enhanced }}</div>
      </el-card>
      <el-card 
        class="cursor-pointer hover:shadow-lg transition-shadow" 
        @click="handleTypeFilter('extract_advanced')"
        :class="{ 'ring-2 ring-orange-500': filters.template_type === 'extract_advanced' }"
      >
        <div class="text-sm text-gray-600 dark:text-gray-400 mb-1">进阶版Pro提取</div>
        <div class="text-2xl font-bold text-orange-500">{{ stats.extract_advanced }}</div>
      </el-card>
      <el-card 
        class="cursor-pointer hover:shadow-lg transition-shadow" 
        @click="handleTypeFilter('extract_comprehensive')"
        :class="{ 'ring-2 ring-cyan-500': filters.template_type === 'extract_comprehensive' }"
      >
        <div class="text-sm text-gray-600 dark:text-gray-400 mb-1">多模态提取</div>
        <div class="text-2xl font-bold text-cyan-500">{{ stats.extract_comprehensive }}</div>
      </el-card>
      <el-card 
        class="cursor-pointer hover:shadow-lg transition-shadow" 
        @click="handleTypeFilter('seamless')"
        :class="{ 'ring-2 ring-pink-500': filters.template_type === 'seamless' }"
      >
        <div class="text-sm text-gray-600 dark:text-gray-400 mb-1">接回位</div>
        <div class="text-2xl font-bold text-pink-500">{{ stats.seamless }}</div>
      </el-card>
      <el-card>
        <div class="text-sm text-gray-600 dark:text-gray-400 mb-1">启用模板</div>
        <div class="text-2xl font-bold text-green-500">{{ stats.active }}</div>
      </el-card>
      <el-card>
        <div class="text-sm text-gray-600 dark:text-gray-400 mb-1">默认模板</div>
        <div class="text-2xl font-bold text-yellow-500">{{ stats.default }}</div>
      </el-card>
    </div>

    <!-- 模板列表 -->
    <el-card>
      <el-table
        v-loading="loading"
        :data="templates"
        border
        size="large"
        stripe
      >
        <el-table-column type="index" width="60" label="#" />
        <el-table-column prop="name" label="模板名称" min-width="200" />
        <el-table-column label="模板类型" width="150">
          <template #default="{ row }">
            <el-tag>{{ templateTypeLabel(row.template_type) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="prompt" label="提示词内容" min-width="300" show-overflow-tooltip>
          <template #default="{ row }">
            <div class="line-clamp-2 text-sm">
              {{ row.prompt }}
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="description" label="描述" min-width="150" show-overflow-tooltip />
        <el-table-column label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="row.is_active ? 'success' : 'danger'" size="small">
              {{ row.is_active ? '启用' : '禁用' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="默认" width="80">
          <template #default="{ row }">
            <el-tag v-if="row.is_default" type="warning" size="small">默认</el-tag>
            <span v-else class="text-gray-400">-</span>
          </template>
        </el-table-column>
        <el-table-column label="前端可见" width="100">
          <template #default="{ row }">
            <el-tag :type="row.is_visible_to_frontend ? 'success' : 'info'" size="small">
              {{ row.is_visible_to_frontend ? '可见' : '隐藏' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="order" label="排序" width="80" />
        <el-table-column label="创建时间" width="180">
          <template #default="{ row }">
            {{ formatDate(row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="200" fixed="right">
          <template #default="{ row }">
            <el-button
              size="small"
              type="primary"
              text
              @click="openEditDialog(row)"
            >
              编辑
            </el-button>
            <el-button
              size="small"
              type="warning"
              text
              @click="toggleActive(row)"
              :disabled="row.is_default"
            >
              {{ row.is_active ? '禁用' : '启用' }}
            </el-button>
            <el-button
              size="small"
              type="danger"
              text
              @click="handleDelete(row)"
              :disabled="row.is_default"
            >
              删除
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <!-- 空状态 -->
      <el-empty
        v-if="!loading && templates.length === 0"
        description="暂无模板数据"
      />
    </el-card>

    <!-- 创建/编辑对话框 -->
    <el-dialog
      v-model="dialogVisible"
      :title="dialogTitle"
      width="800px"
      :close-on-click-modal="false"
    >
      <el-form
        ref="formRef"
        :model="form"
        :rules="rules"
        label-width="120px"
      >
        <el-form-item label="模板名称" prop="name">
          <el-input
            v-model="form.name"
            placeholder="请输入模板名称"
            maxlength="100"
            show-word-limit
          />
        </el-form-item>
        <el-form-item label="模板类型" prop="template_type">
          <el-select
            v-model="form.template_type"
            placeholder="请选择模板类型"
            style="width: 100%"
            :disabled="!!form.id"
          >
            <el-option
              v-for="item in templateTypeOptions"
              :key="item.value"
              :value="item.value"
              :label="item.label"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="提示词内容" prop="prompt">
          <el-input
            v-model="form.prompt"
            type="textarea"
            :rows="8"
            placeholder="请输入提示词内容"
            maxlength="5000"
            show-word-limit
          />
        </el-form-item>
        <el-form-item label="描述" prop="description">
          <el-input
            v-model="form.description"
            placeholder="请输入模板描述（可选）"
            maxlength="255"
            show-word-limit
          />
        </el-form-item>
        <el-form-item label="排序" prop="order">
          <el-input-number
            v-model="form.order"
            :min="0"
            :max="9999"
            placeholder="数字越小越靠前"
            style="width: 100%"
          />
        </el-form-item>
        <el-form-item label="设置">
          <el-checkbox v-model="form.is_default">设为默认模板</el-checkbox>
          <el-checkbox v-model="form.is_active" style="margin-left: 20px">启用</el-checkbox>
          <el-checkbox v-model="form.is_visible_to_frontend" style="margin-left: 20px">前端可见</el-checkbox>
          <el-alert
            v-if="!form.is_visible_to_frontend"
            type="info"
            :closable="false"
            style="margin-top: 8px"
          >
            <template #title>
              <span class="text-xs">提示：设为"前端不可见"时，模板将不会在前端模板选择列表中显示（用于通用提示词等隐藏模板）</span>
            </template>
          </el-alert>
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
import { EditPen, Plus } from '@element-plus/icons-vue'
import api from '../api'
import dayjs from 'dayjs'

// 数据
const loading = ref(false)
const submitting = ref(false)
const templates = ref([])
const dialogVisible = ref(false)
const formRef = ref(null)
const stats = reactive({
  total: 0,
  extract_basic: 0,
  extract_premium: 0,
  extract_enhanced: 0,
  extract_advanced: 0,
  extract_comprehensive: 0,
  seamless: 0,
  active: 0,
  default: 0
})

// 过滤器
const filters = reactive({
  template_type: '',
  is_active: null
})

// 表单数据
const form = reactive({
  id: null,
  name: '',
  template_type: '',
  prompt: '',
  description: '',
  is_default: false,
  is_active: true,
  is_visible_to_frontend: true,
  order: 0
})

// 模板类型选项
const templateTypeOptions = [
  { label: '普通版提取', value: 'extract_basic' },
  { label: '进阶版提取', value: 'extract_premium' },
  { label: '增强版提取', value: 'extract_enhanced' },
  { label: '进阶版Pro提取', value: 'extract_advanced' },
  { label: '多模态提取', value: 'extract_comprehensive' },
  { label: '接回位', value: 'seamless' }
]

// 表单验证规则
const rules = {
  name: [
    { required: true, message: '请输入模板名称', trigger: 'blur' },
    { max: 100, message: '模板名称不能超过100个字符', trigger: 'blur' }
  ],
  template_type: [
    { required: true, message: '请选择模板类型', trigger: 'change' }
  ],
  prompt: [
    { required: true, message: '请输入提示词内容', trigger: 'blur' },
    { max: 5000, message: '提示词内容不能超过5000个字符', trigger: 'blur' }
  ],
  description: [
    { max: 255, message: '描述不能超过255个字符', trigger: 'blur' }
  ]
}

// 计算属性
const dialogTitle = computed(() => {
  return form.id ? '编辑模板' : '新建模板'
})

// 方法
const templateTypeLabel = (type) => {
  const option = templateTypeOptions.find(opt => opt.value === type)
  return option ? option.label : type
}

const formatDate = (date) => {
  if (!date) return '-'
  return dayjs(date).format('YYYY-MM-DD HH:mm:ss')
}

// 获取模板列表
const fetchTemplates = async () => {
  loading.value = true
  try {
    const params = {}
    if (filters.template_type) {
      params.template_type = filters.template_type
    }
    if (filters.is_active !== null) {
      params.is_active = filters.is_active
    }

    const response = await api.get('/ai/admin/prompt-templates/', { params })
    if (response.data.success) {
      templates.value = response.data.data
    } else {
      ElMessage.error(response.data.message || '获取模板列表失败')
    }
  } catch (error) {
    console.error('获取模板列表失败:', error)
    ElMessage.error('获取模板列表失败')
  } finally {
    loading.value = false
  }
}

// 从所有模板更新统计（不受过滤影响）
const fetchAllTemplatesForStats = async () => {
  try {
    const response = await api.get('/ai/admin/prompt-templates/')
    if (response.data.success) {
      const allTemplates = response.data.data
      stats.total = allTemplates.length
      stats.extract_basic = allTemplates.filter(t => t.template_type === 'extract_basic').length
      stats.extract_premium = allTemplates.filter(t => t.template_type === 'extract_premium').length
      stats.extract_enhanced = allTemplates.filter(t => t.template_type === 'extract_enhanced').length
      stats.extract_advanced = allTemplates.filter(t => t.template_type === 'extract_advanced').length
      stats.extract_comprehensive = allTemplates.filter(t => t.template_type === 'extract_comprehensive').length
      stats.seamless = allTemplates.filter(t => t.template_type === 'seamless').length
      stats.active = allTemplates.filter(t => t.is_active).length
      stats.default = allTemplates.filter(t => t.is_default).length
    }
  } catch (error) {
    console.error('获取统计信息失败:', error)
  }
}

// 点击统计卡片过滤
const handleTypeFilter = (type) => {
  filters.template_type = type === filters.template_type ? '' : type
  handleFilterChange()
}

// 过滤变化
const handleFilterChange = () => {
  fetchTemplates()
}

// 打开创建对话框
const openCreateDialog = () => {
  resetForm()
  dialogVisible.value = true
}

// 打开编辑对话框
const openEditDialog = (row) => {
  Object.assign(form, {
    id: row.id,
    name: row.name,
    template_type: row.template_type,
    prompt: row.prompt,
    description: row.description || '',
    is_default: row.is_default,
    is_active: row.is_active,
    is_visible_to_frontend: row.is_visible_to_frontend !== undefined ? row.is_visible_to_frontend : true,
    order: row.order
  })
  dialogVisible.value = true
}

// 重置表单
const resetForm = () => {
  Object.assign(form, {
    id: null,
    name: '',
    template_type: '',
    prompt: '',
    description: '',
    is_default: false,
    is_active: true,
    is_visible_to_frontend: true,
    order: 0
  })
  formRef.value?.clearValidate()
}

// 提交表单
const handleSubmit = async () => {
  if (!formRef.value) return

  await formRef.value.validate(async (valid) => {
    if (!valid) return

    submitting.value = true
    try {
      const data = {
        name: form.name,
        template_type: form.template_type,
        prompt: form.prompt,
        description: form.description,
        is_default: form.is_default,
        is_active: form.is_active,
        is_visible_to_frontend: form.is_visible_to_frontend,
        order: form.order
      }

      let response
      if (form.id) {
        // 更新
        response = await api.put(`/ai/admin/prompt-templates/${form.id}/`, data)
      } else {
        // 创建
        response = await api.post('/ai/admin/prompt-templates/', data)
      }

      if (response.data.success) {
        ElMessage.success(form.id ? '更新成功' : '创建成功')
        dialogVisible.value = false
        fetchAllTemplatesForStats()
        fetchTemplates()
      } else {
        ElMessage.error(response.data.message || '操作失败')
      }
    } catch (error) {
      console.error('提交失败:', error)
      const errorMessage = error.response?.data?.message || error.response?.data?.errors || '操作失败'
      ElMessage.error(errorMessage)
    } finally {
      submitting.value = false
    }
  })
}

// 切换启用状态
const toggleActive = async (row) => {
  try {
    const response = await api.patch(`/ai/admin/prompt-templates/${row.id}/`, {
      is_active: !row.is_active
    })
    if (response.data.success) {
      ElMessage.success(row.is_active ? '已禁用' : '已启用')
      fetchAllTemplatesForStats()
      fetchTemplates()
    } else {
      ElMessage.error(response.data.message || '操作失败')
    }
  } catch (error) {
    console.error('操作失败:', error)
    ElMessage.error('操作失败')
  }
}

// 删除模板
const handleDelete = async (row) => {
  if (row.is_default) {
    ElMessage.warning('默认模板不能删除，请先设置其他模板为默认')
    return
  }

  try {
    await ElMessageBox.confirm(
      `确定要删除模板"${row.name}"吗？此操作不可恢复。`,
      '确认删除',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )

    const response = await api.delete(`/ai/admin/prompt-templates/${row.id}/`)
    if (response.status === 204 || response.data?.success) {
      ElMessage.success('删除成功')
      fetchAllTemplatesForStats()
      fetchTemplates()
    } else {
      ElMessage.error(response.data?.message || '删除失败')
    }
  } catch (error) {
    if (error !== 'cancel') {
      console.error('删除失败:', error)
      ElMessage.error('删除失败')
    }
  }
}

// 初始化
onMounted(() => {
  fetchAllTemplatesForStats()
  fetchTemplates()
})
</script>

<style scoped>
.line-clamp-2 {
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}
</style>

