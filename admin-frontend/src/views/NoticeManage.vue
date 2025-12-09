<template>
  <div class="notice-manage-page">
    <div class="header-row">
      <div>
        <h2 class="title">系统通知管理</h2>
        <p class="subtitle">用于向用户发布系统维护、活动公告、功能更新等通知</p>
      </div>
      <el-button type="primary" @click="openCreateDialog">
        <el-icon class="mr-1"><Plus /></el-icon>
        新建通知
      </el-button>
    </div>

    <el-table
      :data="notices"
      border
      v-loading="loading"
      class="mt-4"
    >
      <el-table-column prop="id" label="ID" width="80" />
      <el-table-column prop="title" label="标题" min-width="220" />
      <el-table-column prop="level" label="级别" width="120">
        <template #default="{ row }">
          <el-tag :type="getLevelTagType(row.level)" size="small">
            {{ getLevelLabel(row.level) }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="is_pinned" label="置顶" width="90">
        <template #default="{ row }">
          <el-tag v-if="row.is_pinned" type="warning" size="small">置顶</el-tag>
          <span v-else>-</span>
        </template>
      </el-table-column>
      <el-table-column prop="is_active" label="状态" width="100">
        <template #default="{ row }">
          <el-tag :type="row.is_active ? 'success' : 'info'" size="small">
            {{ row.is_active ? '启用' : '停用' }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="created_at" label="创建时间" width="180">
        <template #default="{ row }">
          {{ formatTime(row.created_at) }}
        </template>
      </el-table-column>
      <el-table-column label="操作" width="200" fixed="right">
        <template #default="{ row }">
          <el-button text size="small" @click="editNotice(row)">编辑</el-button>
          <el-button text size="small" type="danger" @click="deleteNotice(row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog
      v-model="dialogVisible"
      :title="editingNotice ? '编辑通知' : '新建通知'"
      width="600px"
    >
      <el-form
        ref="formRef"
        :model="form"
        :rules="rules"
        label-width="80px"
      >
        <el-form-item label="标题" prop="title">
          <el-input v-model="form.title" placeholder="请输入通知标题" />
        </el-form-item>
        <el-form-item label="级别" prop="level">
          <el-select v-model="form.level" placeholder="请选择">
            <el-option label="普通" value="info" />
            <el-option label="活动通知" value="warning" />
            <el-option label="重要更新" value="important" />
          </el-select>
        </el-form-item>
        <el-form-item label="置顶">
          <el-switch v-model="form.is_pinned" />
        </el-form-item>
        <el-form-item label="启用">
          <el-switch v-model="form.is_active" />
        </el-form-item>
        <el-form-item label="内容" prop="content">
          <el-input
            v-model="form.content"
            type="textarea"
            :rows="6"
            placeholder="请输入通知内容"
          />
        </el-form-item>
      </el-form>

      <template #footer>
        <span class="dialog-footer">
          <el-button @click="dialogVisible = false">取消</el-button>
          <el-button type="primary" :loading="saving" @click="handleSave">
            保存
          </el-button>
        </span>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'
import api from '../api'
import dayjs from 'dayjs'

const loading = ref(false)
const saving = ref(false)
const notices = ref([])
const dialogVisible = ref(false)
const editingNotice = ref(null)
const formRef = ref(null)

const form = reactive({
  title: '',
  content: '',
  level: 'info',
  is_pinned: false,
  is_active: true
})

const rules = {
  title: [{ required: true, message: '请输入标题', trigger: 'blur' }],
  content: [{ required: true, message: '请输入内容', trigger: 'blur' }],
  level: [{ required: true, message: '请选择级别', trigger: 'change' }]
}

const getLevelLabel = (level) => {
  switch (level) {
    case 'warning':
      return '活动通知'
    case 'important':
      return '重要更新'
    default:
      return '普通'
  }
}

const getLevelTagType = (level) => {
  switch (level) {
    case 'warning':
      return 'warning'
    case 'important':
      return 'danger'
    default:
      return 'info'
  }
}

const formatTime = (value) => {
  if (!value) return ''
  return dayjs(value).format('YYYY-MM-DD HH:mm')
}

const fetchNotices = async () => {
  loading.value = true
  try {
    const res = await api.get('/notifications/admin/notices/')
    notices.value = res.data?.data || []
  } catch (error) {
    console.error('获取通知失败:', error)
    ElMessage.error('获取通知失败，请稍后重试')
  } finally {
    loading.value = false
  }
}

const resetForm = () => {
  form.title = ''
  form.content = ''
  form.level = 'info'
  form.is_pinned = false
  form.is_active = true
}

const openCreateDialog = () => {
  editingNotice.value = null
  resetForm()
  dialogVisible.value = true
}

const editNotice = (row) => {
  editingNotice.value = row
  form.title = row.title
  form.content = row.content
  form.level = row.level
  form.is_pinned = !!row.is_pinned
  form.is_active = !!row.is_active
  dialogVisible.value = true
}

const handleSave = () => {
  formRef.value.validate(async (valid) => {
    if (!valid) return
    saving.value = true
    try {
      if (editingNotice.value) {
        const res = await api.put(`/notifications/admin/notices/${editingNotice.value.id}/`, form)
        if (res.data?.success) {
          ElMessage.success('更新成功')
          dialogVisible.value = false
          fetchNotices()
        }
      } else {
        const res = await api.post('/notifications/admin/notices/', form)
        if (res.data?.success) {
          ElMessage.success('创建成功')
          dialogVisible.value = false
          fetchNotices()
        }
      }
    } catch (error) {
      console.error('保存失败:', error)
      ElMessage.error('保存失败，请稍后重试')
    } finally {
      saving.value = false
    }
  })
}

const deleteNotice = (row) => {
  ElMessageBox.confirm(`确定要删除通知「${row.title}」吗？`, '提示', {
    type: 'warning'
  }).then(async () => {
    try {
      const res = await api.delete(`/notifications/admin/notices/${row.id}/`)
      if (res.data?.success !== false) {
        ElMessage.success('删除成功')
        fetchNotices()
      }
    } catch (error) {
      console.error('删除失败:', error)
      ElMessage.error('删除失败，请稍后重试')
    }
  }).catch(() => {})
}

onMounted(() => {
  fetchNotices()
})
</script>

<style scoped>
.notice-manage-page {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.header-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.title {
  font-size: 20px;
  font-weight: 600;
  margin: 0 0 4px;
}

.subtitle {
  font-size: 13px;
  color: #6b7280;
  margin: 0;
}
</style>


