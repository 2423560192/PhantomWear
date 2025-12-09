<template>
  <div class="space-y-6">
    <div class="flex flex-col md:flex-row md:items-center md:justify-between gap-4">
      <div>
        <div class="flex items-center gap-2 text-gray-900 dark:text-white mb-1">
          <el-icon class="text-blue-500 text-xl">
            <Promotion />
          </el-icon>
          <h1 class="text-2xl font-semibold">广告管理</h1>
        </div>
        <p class="text-sm text-gray-500 dark:text-gray-400">
          配置首页与作品页的广告展示，支持排序与定时上线。
        </p>
      </div>
      <div class="flex items-center gap-3">
        <el-select
          v-model="filters.position"
          placeholder="投放位置"
          clearable
          style="width: 160px"
          @change="handleFilterChange"
        >
          <el-option
            v-for="item in positionOptions"
            :key="item.value"
            :value="item.value"
            :label="item.label"
          />
        </el-select>
        <el-select
          v-model="filters.status"
          placeholder="状态"
          clearable
          style="width: 140px"
          @change="handleFilterChange"
        >
          <el-option
            v-for="item in statusOptions"
            :key="item.value"
            :value="item.value"
            :label="item.label"
          />
        </el-select>
        <el-button type="primary" @click="openCreateDialog">
          <el-icon class="mr-1"><Plus /></el-icon>
          新建广告
        </el-button>
      </div>
    </div>

    <el-card>
      <el-table
        v-loading="loading"
        :data="ads"
        border
        size="large"
      >
        <el-table-column type="index" width="60" label="#" />
        <el-table-column label="广告" min-width="220">
          <template #default="{ row }">
            <div class="flex items-center gap-3">
              <el-image
                :src="row.image_url"
                class="w-16 h-16 rounded object-cover border"
              >
                <template #error>
                  <div class="w-16 h-16 bg-gray-100 flex items-center justify-center text-xs text-gray-400">
                    无图片
                  </div>
                </template>
              </el-image>
              <div>
                <div class="font-medium text-gray-800 dark:text-gray-200">
                  {{ row.title }}
                </div>
                <div class="text-xs text-gray-500 dark:text-gray-400 line-clamp-1 max-w-[240px]">
                  {{ row.link_url || '未设置跳转链接' }}
                </div>
              </div>
            </div>
          </template>
        </el-table-column>
        <el-table-column label="位置" width="140">
          <template #default="{ row }">
            {{ positionLabel(row.position) }}
          </template>
        </el-table-column>
        <el-table-column label="状态" width="120">
          <template #default="{ row }">
            <el-tag
              :type="statusTagType(row.status, row.is_active)"
              size="small"
            >
              {{ statusLabel(row.status, row.is_active) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="priority" label="优先级" width="100" />
        <el-table-column label="曝光/点击" width="140">
          <template #default="{ row }">
            <div class="text-sm text-gray-600 dark:text-gray-300">
              {{ row.impressions }} / {{ row.clicks }}
            </div>
          </template>
        </el-table-column>
        <el-table-column label="投放时间" min-width="200">
          <template #default="{ row }">
            <div class="text-xs text-gray-500 dark:text-gray-400 space-y-1">
              <div>开始：{{ formatDate(row.start_time) || '不限' }}</div>
              <div>结束：{{ formatDate(row.end_time) || '不限' }}</div>
            </div>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="200" fixed="right">
          <template #default="{ row }">
            <div class="flex flex-wrap gap-2">
              <el-button size="small" @click="openEditDialog(row)">编辑</el-button>
              <el-button size="small" type="danger" @click="removeAd(row.id)">删除</el-button>
            </div>
          </template>
        </el-table-column>
      </el-table>

      <div class="flex justify-end mt-6">
        <el-pagination
          background
          layout="prev, pager, next, total"
          :current-page="page"
          :page-size="pageSize"
          :total="total"
          @current-change="handlePageChange"
        />
      </div>
    </el-card>

    <el-dialog
      :title="dialogTitle"
      v-model="dialogVisible"
      width="520px"
      destroy-on-close
    >
      <el-form
        ref="formRef"
        :model="form"
        :rules="rules"
        label-width="96px"
        label-position="top"
      >
        <el-form-item label="标题" prop="title">
          <el-input v-model="form.title" placeholder="请输入广告标题" />
        </el-form-item>
        <el-form-item label="描述">
          <el-input v-model="form.description" placeholder="用于内部备注，可选填" />
        </el-form-item>
        <el-form-item label="广告图片" prop="image_url">
          <div class="space-y-3">
            <el-upload
              :action="uploadUrl"
              :headers="uploadHeaders"
              :on-success="handleUploadSuccess"
              :on-error="handleUploadError"
              :before-upload="beforeUpload"
              :show-file-list="false"
              accept="image/*"
              name="image"
              class="w-full"
            >
              <el-button type="primary" :loading="uploading">
                <el-icon class="mr-1"><Upload /></el-icon>
                上传图片
              </el-button>
              <template #tip>
                <div class="el-upload__tip text-xs text-gray-500 mt-2">
                  支持 JPG、PNG、GIF、WEBP 格式，最大 10MB
                </div>
              </template>
            </el-upload>
            <div v-if="form.image_url" class="mt-3">
              <el-image
                :src="form.image_url"
                class="w-full max-w-md rounded border"
                fit="contain"
                :preview-src-list="[form.image_url]"
              >
                <template #error>
                  <div class="w-full h-32 bg-gray-100 flex items-center justify-center text-sm text-gray-400">
                    图片加载失败
                  </div>
                </template>
              </el-image>
              <div class="mt-2 flex items-center gap-2">
                <el-input v-model="form.image_url" placeholder="图片URL" readonly class="flex-1" />
                <el-button size="small" @click="form.image_url = ''">清除</el-button>
              </div>
            </div>
          </div>
        </el-form-item>
        <el-form-item label="跳转链接">
          <el-input v-model="form.link_url" placeholder="可选，点击后跳转的地址" />
        </el-form-item>
        <el-row :gutter="16">
          <el-col :span="12">
            <el-form-item label="投放位置" prop="position">
              <el-select v-model="form.position" placeholder="选择位置">
                <el-option
                  v-for="item in positionOptions"
                  :key="item.value"
                  :label="item.label"
                  :value="item.value"
                />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="状态" prop="status">
              <el-select v-model="form.status" placeholder="选择状态">
                <el-option
                  v-for="item in statusOptions"
                  :key="item.value"
                  :label="item.label"
                  :value="item.value"
                />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="16">
          <el-col :span="12">
            <el-form-item label="开始时间">
              <el-date-picker
                v-model="form.start_time"
                type="datetime"
                placeholder="不限开始时间"
                value-format="YYYY-MM-DDTHH:mm:ss"
                clearable
              />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="结束时间">
              <el-date-picker
                v-model="form.end_time"
                type="datetime"
                placeholder="不限结束时间"
                value-format="YYYY-MM-DDTHH:mm:ss"
                clearable
              />
            </el-form-item>
          </el-col>
        </el-row>
        <el-form-item label="优先级">
          <el-input-number v-model="form.priority" :min="-100" :max="100" />
        </el-form-item>
      </el-form>

      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitLoading" @click="submitForm">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, computed } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus, Upload, Promotion } from '@element-plus/icons-vue'
import dayjs from 'dayjs'
import api from '../api'
import { useUserStore } from '../stores/user'

const loading = ref(false)
const ads = ref([])
const page = ref(1)
const pageSize = ref(10)
const total = ref(0)
const dialogVisible = ref(false)
const submitLoading = ref(false)
const dialogTitle = ref('新建广告')
const formRef = ref(null)
const uploading = ref(false)
const userStore = useUserStore()

const uploadUrl = computed(() => {
  // 使用相对路径，Element Plus upload会自动使用当前域名
  return '/api/admin/upload-image/'
})

const uploadHeaders = computed(() => {
  const token = userStore.token || localStorage.getItem('token')
  return {
    'Authorization': token ? `Bearer ${token}` : ''
  }
})

const filters = reactive({
  position: '',
  status: ''
})

const form = reactive({
  id: null,
  title: '',
  description: '',
  image_url: '',
  link_url: '',
  position: 'home_banner',
  status: 'draft',
  priority: 0,
  start_time: '',
  end_time: ''
})

const positionOptions = [
  { value: 'home_banner', label: '首页横幅' },
  { value: 'home_sidebar', label: '首页侧边' },
  { value: 'works_sidebar', label: '作品页侧边' }
]

const statusOptions = [
  { value: 'draft', label: '草稿' },
  { value: 'active', label: '上线' },
  { value: 'paused', label: '暂停' }
]

const rules = {
  title: [{ required: true, message: '请输入标题', trigger: 'blur' }],
  image_url: [{ required: true, message: '请输入图片地址', trigger: 'blur' }],
  position: [{ required: true, message: '请选择位置', trigger: 'change' }],
  status: [{ required: true, message: '请选择状态', trigger: 'change' }]
}

const formatDate = (value) => {
  if (!value) return ''
  return dayjs(value).format('YYYY-MM-DD HH:mm')
}

const statusLabel = (status, isActive) => {
  const map = {
    draft: '草稿',
    active: isActive ? '上线中' : '已过期',
    paused: '暂停'
  }
  return map[status] || status
}

const statusTagType = (status, isActive) => {
  if (status === 'active' && isActive) return 'success'
  if (status === 'paused') return 'warning'
  if (status === 'active' && !isActive) return 'info'
  return 'info'
}

const positionLabel = (value) => {
  const item = positionOptions.find((opt) => opt.value === value)
  return item ? item.label : value
}

const fetchAds = async () => {
  loading.value = true
  try {
    const res = await api.get('/ads/admin/', {
      params: {
        page: page.value,
        position: filters.position || undefined,
        status: filters.status || undefined
      }
    })
    const data = res.data
    if (data.results) {
      ads.value = data.results
      total.value = data.count || 0
    } else if (Array.isArray(data)) {
      ads.value = data
      total.value = data.length
    } else {
      ads.value = []
      total.value = 0
    }
  } catch (error) {
    ElMessage.error(error?.response?.data?.message || '获取广告列表失败')
  } finally {
    loading.value = false
  }
}

const handlePageChange = (newPage) => {
  page.value = newPage
  fetchAds()
}

const handleFilterChange = () => {
  page.value = 1
  fetchAds()
}

const resetForm = () => {
  form.id = null
  form.title = ''
  form.description = ''
  form.image_url = ''
  form.link_url = ''
  form.position = 'home_banner'
  form.status = 'draft'
  form.priority = 0
  form.start_time = ''
  form.end_time = ''
}

const openCreateDialog = () => {
  dialogTitle.value = '新建广告'
  resetForm()
  dialogVisible.value = true
}

const openEditDialog = (row) => {
  dialogTitle.value = '编辑广告'
  form.id = row.id
  form.title = row.title
  form.description = row.description || ''
  form.image_url = row.image_url
  form.link_url = row.link_url || ''
  form.position = row.position
  form.status = row.status
  form.priority = row.priority || 0
  form.start_time = row.start_time ? dayjs(row.start_time).format('YYYY-MM-DDTHH:mm:ss') : ''
  form.end_time = row.end_time ? dayjs(row.end_time).format('YYYY-MM-DDTHH:mm:ss') : ''
  dialogVisible.value = true
}

const submitForm = () => {
  if (!formRef.value) return
  formRef.value.validate(async (valid) => {
    if (!valid) return
    submitLoading.value = true
    try {
      const payload = {
        title: form.title,
        description: form.description,
        image_url: form.image_url,
        link_url: form.link_url,
        position: form.position,
        status: form.status,
        priority: form.priority,
        start_time: form.start_time || null,
        end_time: form.end_time || null
      }
      if (form.id) {
        await api.put(`/ads/admin/${form.id}/`, payload)
        ElMessage.success('广告更新成功')
      } else {
        await api.post('/ads/admin/', payload)
        ElMessage.success('广告创建成功')
      }
      dialogVisible.value = false
      fetchAds()
    } catch (error) {
      ElMessage.error(error?.response?.data?.message || '保存失败')
    } finally {
      submitLoading.value = false
    }
  })
}

const removeAd = async (id) => {
  try {
    await ElMessageBox.confirm('确认删除该广告吗？删除后不可恢复。', '删除确认', {
      confirmButtonText: '删除',
      cancelButtonText: '取消',
      type: 'warning'
    })
    await api.delete(`/ads/admin/${id}/`)
    ElMessage.success('删除成功')
    fetchAds()
  } catch (error) {
    if (error === 'cancel' || error === 'close') return
    ElMessage.error(error?.response?.data?.message || '删除失败')
  }
}

const beforeUpload = (file) => {
  const isImage = file.type.startsWith('image/')
  const isLt10M = file.size / 1024 / 1024 < 10

  if (!isImage) {
    ElMessage.error('只能上传图片文件!')
    return false
  }
  if (!isLt10M) {
    ElMessage.error('图片大小不能超过 10MB!')
    return false
  }
  uploading.value = true
  return true
}

const handleUploadSuccess = (response) => {
  uploading.value = false
  if (response.success && response.data?.url) {
    form.image_url = response.data.url
    ElMessage.success('图片上传成功')
  } else {
    ElMessage.error(response.message || '上传失败')
  }
}

const handleUploadError = (error) => {
  uploading.value = false
  ElMessage.error('图片上传失败，请重试')
  console.error('Upload error:', error)
}

onMounted(() => {
  fetchAds()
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

