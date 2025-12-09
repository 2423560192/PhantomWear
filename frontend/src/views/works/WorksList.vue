<!--
  作品广场页面
  作用：展示所有作品列表，支持搜索和筛选
  功能：
  - 作品列表展示（网格布局）
  - 作品搜索
  - 分类筛选
  - 排序功能
  - 分页加载
  - 跳转到作品详情
-->
<template>
  <div class="works-gallery" v-loading="loading">
    <!-- 顶部导航栏 -->
    <div class="gallery-header">
      <div class="header-tabs">
        <div 
          v-for="tab in tabs" 
          :key="tab.key"
          class="tab-item"
          :class="{ active: activeTab === tab.key }"
          @click="switchTab(tab.key)"
        >
          {{ tab.label }}
        </div>
      </div>
      
      <div class="header-actions">
        <div class="header-search">
          <el-input
            v-model="filters.search"
            placeholder="搜索作品..."
            clearable
            @keyup.enter="handleSearch"
            class="search-input"
          >
            <template #prefix>
              <el-icon><Search /></el-icon>
            </template>
          </el-input>
        </div>
        <el-button 
          v-if="isAuthenticated && activeTab !== 'mine'"
          type="primary" 
          @click="showUploadDialog = true"
          class="upload-btn"
        >
          <el-icon><Plus /></el-icon>
          上传作品
        </el-button>
      </div>
    </div>

    <!-- 广告横幅（如果有，且不在"我的作品"页面） -->
    <div v-if="bannerAds.length && activeTab !== 'mine'" class="banner-ads">
      <div 
        v-for="ad in bannerAds" 
        :key="ad.id"
        class="banner-ad-item"
        @click="handleAdClick(ad)"
      >
        <img :src="ad.image_url" :alt="ad.title" />
        <div class="banner-ad-overlay">
          <h3>{{ ad.title }}</h3>
          <p>{{ ad.description }}</p>
        </div>
      </div>
    </div>

    <!-- 作品瀑布流 -->
    <div v-if="works.length > 0" class="works-masonry" ref="masonryRef">
      <div
        v-for="item in works"
        :key="item.id"
        class="work-item"
        :class="getItemSizeClass(item)"
        @click="goDetail(item.id)"
      >
        <div class="work-image-wrapper">
          <img 
            :src="item.cover_url" 
            :alt="item.title"
            class="work-image"
            @load="onImageLoad"
          />
          <div class="work-overlay">
            <div class="work-info">
              <h3 class="work-title">{{ item.title }}</h3>
              <div class="work-meta">
                <span class="work-author">
                  <el-icon><User /></el-icon>
                  {{ item.author.username }}
                </span>
                <span class="work-stats">
                  <el-icon><Goods /></el-icon>
                  {{ item.likes_count || 0 }}
                </span>
              </div>
            </div>
            <div class="work-price-badge" v-if="item.price > 0">
              {{ item.price }} 积分
            </div>
            <div class="work-price-badge free" v-else>
              免费
            </div>
          </div>
        </div>
      </div>
    </div>

    <el-empty v-else description="暂无作品，稍后再来看看~" />

    <!-- 加载更多 -->
    <div v-if="hasMore && !loading" class="load-more">
      <el-button @click="loadMore" :loading="loadingMore">
        加载更多
      </el-button>
    </div>

    <!-- 上传作品对话框 -->
    <el-dialog
      v-model="showUploadDialog"
      title="上传作品"
      width="600px"
      :close-on-click-modal="false"
    >
      <el-form
        ref="uploadFormRef"
        :model="uploadForm"
        :rules="uploadRules"
        label-width="80px"
      >
        <el-form-item label="作品图片" prop="image">
          <el-upload
            class="image-uploader"
            :auto-upload="false"
            :show-file-list="false"
            :on-change="handleImageChange"
            accept="image/*"
            drag
          >
            <img v-if="uploadForm.imagePreview" :src="uploadForm.imagePreview" class="uploaded-image" />
            <el-icon v-else class="uploader-icon"><Plus /></el-icon>
            <div v-if="!uploadForm.imagePreview" class="uploader-text">
              <p>点击或拖拽图片到此处上传</p>
              <p class="uploader-hint">支持 JPG、PNG、GIF、WEBP，最大 10MB</p>
            </div>
          </el-upload>
        </el-form-item>
        
        <el-form-item label="作品标题" prop="title">
          <el-input
            v-model="uploadForm.title"
            placeholder="请输入作品标题"
            maxlength="120"
            show-word-limit
          />
        </el-form-item>
        
        <el-form-item label="作品描述" prop="description">
          <el-input
            v-model="uploadForm.description"
            type="textarea"
            :rows="4"
            placeholder="请输入作品描述（可选）"
            maxlength="500"
            show-word-limit
          />
        </el-form-item>
        
        <el-form-item label="作品分类" prop="category">
          <el-input
            v-model="uploadForm.category"
            placeholder="请输入作品分类（可选）"
            maxlength="50"
          />
        </el-form-item>
        
        <el-form-item label="标签" prop="tags">
          <el-input
            v-model="uploadForm.tagsInput"
            placeholder="请输入标签，多个标签用逗号分隔（可选）"
            @blur="handleTagsBlur"
          />
        </el-form-item>
        
        <el-form-item label="价格" prop="price">
          <el-input-number
            v-model="uploadForm.price"
            :min="0"
            :max="10000"
            :precision="0"
            placeholder="0表示免费"
          />
          <span style="margin-left: 10px; color: #909399;">积分（0表示免费）</span>
        </el-form-item>
      </el-form>
      
      <template #footer>
        <el-button @click="showUploadDialog = false">取消</el-button>
        <el-button type="primary" @click="handleUpload" :loading="uploading">
          上传
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { reactive, ref, onMounted, watch, computed } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Search, Goods, User, Plus } from '@element-plus/icons-vue'
import api from '../../api'
import { useUserStore } from '../../stores/user'

const router = useRouter()
const route = useRoute()
const userStore = useUserStore()
const works = ref([])
const loading = ref(false)
const loadingMore = ref(false)
const bannerAds = ref([])
const masonryRef = ref(null)
const showUploadDialog = ref(false)
const uploading = ref(false)
const uploadFormRef = ref(null)

const isAuthenticated = computed(() => userStore.isAuthenticated)

const uploadForm = reactive({
  image: null,
  imagePreview: '',
  title: '',
  description: '',
  category: '',
  tagsInput: '',
  tags: [],
  price: 0
})

const uploadRules = {
  image: [
    { required: true, message: '请上传作品图片', trigger: 'change' }
  ],
  title: [
    { required: true, message: '请输入作品标题', trigger: 'blur' },
    { min: 1, max: 120, message: '标题长度在 1 到 120 个字符', trigger: 'blur' }
  ],
  price: [
    { type: 'number', min: 0, max: 10000, message: '价格需在 0-10000 积分之间', trigger: 'blur' }
  ]
}

const activeTab = ref('discover')

const tabs = computed(() => {
  const baseTabs = [
    { key: 'discover', label: '发现', ordering: '-created_at' },
    { key: 'featured', label: '精选', ordering: '-likes_count' },
    { key: 'latest', label: '最新', ordering: '-created_at' },
    { key: 'popular', label: '热门', ordering: '-favorites_count' }
  ]
  
  // 如果已登录，添加"我的作品"标签
  if (isAuthenticated.value) {
    baseTabs.push({ key: 'mine', label: '我的', ordering: '-created_at' })
  }
  
  return baseTabs
})

const filters = reactive({
  search: '',
  ordering: '-created_at'
})

const pagination = reactive({
  page: 1,
  pageSize: 20,
  total: 0
})

const hasMore = computed(() => {
  return pagination.page * pagination.pageSize < pagination.total
})

// 根据索引决定卡片大小，创建瀑布流效果
const getItemSizeClass = (item) => {
  const index = works.value.indexOf(item)
  // 每5个作品为一组，循环不同的尺寸
  const pattern = index % 5
  if (pattern === 0 || pattern === 3) return 'work-large'
  if (pattern === 1 || pattern === 4) return 'work-medium'
  return 'work-small'
}

const switchTab = (key) => {
  activeTab.value = key
  const tab = tabs.value.find(t => t.key === key)
  if (tab) {
    filters.ordering = tab.ordering
    
    // 如果是"我的作品"，更新路由参数
    if (key === 'mine') {
      router.push({ query: { ...route.query, tab: 'mine' } })
    } else {
      // 其他标签页，移除 tab 参数
      const newQuery = { ...route.query }
      delete newQuery.tab
      router.push({ query: newQuery })
    }
    
    pagination.page = 1
    fetchWorks()
  }
}

const fetchWorks = async (isLoadMore = false) => {
  if (isLoadMore) {
    loadingMore.value = true
  } else {
    loading.value = true
  }
  
  try {
    const endpoint = activeTab.value === 'mine' ? '/works/mine/' : '/works/'
    const params = {
      page: pagination.page,
      page_size: pagination.pageSize
    }
    
    if (filters.search) {
      params.search = filters.search
    }
    
    if (filters.ordering) {
      params.ordering = filters.ordering
    }
    
    // 如果是精选标签，添加featured筛选
    if (activeTab.value === 'featured') {
      params.featured = true
    }
    
    const res = await api.get(endpoint, { params })
    const data = res.data
    
    if (data.results) {
      if (isLoadMore) {
        works.value = [...works.value, ...data.results]
      } else {
        works.value = data.results
      }
      pagination.total = data.count
    } else {
      if (isLoadMore) {
        works.value = [...works.value, ...data]
      } else {
        works.value = data
      }
      pagination.total = data.length
    }
  } catch (error) {
    ElMessage.error('获取作品列表失败')
  } finally {
    loading.value = false
    loadingMore.value = false
  }
}

const fetchAds = async () => {
  try {
    const res = await api.get('/ads/list/', {
      params: {
        position: 'works_banner',
        limit: 2
      }
    })
    bannerAds.value = Array.isArray(res.data) ? res.data : res.data?.results || []
  } catch (error) {
    bannerAds.value = []
  }
}

const handleAdClick = async (ad) => {
  try {
    const res = await api.get(`/ads/${ad.id}/click/`)
    const link = res.data?.data?.link_url || ad.link_url
    if (link) {
      window.open(link, '_blank')
    } else {
      ElMessage.info('该广告未配置跳转链接')
    }
  } catch (error) {
    ElMessage.error('跳转失败，请稍后再试')
  }
}

const handleSearch = () => {
  pagination.page = 1
  fetchWorks()
}

const loadMore = () => {
  pagination.page += 1
  fetchWorks(true)
}

const goDetail = (id) => {
  if (activeTab.value === 'mine') {
    router.push({ path: `/works/${id}`, query: { from: 'mine' } })
  } else {
    router.push(`/works/${id}`)
  }
}

const onImageLoad = () => {
  // 图片加载完成后的处理，可以用于优化布局
}

const handleImageChange = (file) => {
  const isImage = file.raw.type.startsWith('image/')
  const isLt10M = file.raw.size / 1024 / 1024 < 10

  if (!isImage) {
    ElMessage.error('只能上传图片文件!')
    return
  }
  if (!isLt10M) {
    ElMessage.error('图片大小不能超过 10MB!')
    return
  }

  uploadForm.image = file.raw
  // 创建预览
  const reader = new FileReader()
  reader.onload = (e) => {
    uploadForm.imagePreview = e.target.result
  }
  reader.readAsDataURL(file.raw)
}

const handleTagsBlur = () => {
  if (uploadForm.tagsInput) {
    uploadForm.tags = uploadForm.tagsInput.split(',').map(tag => tag.trim()).filter(tag => tag)
  } else {
    uploadForm.tags = []
  }
}

const handleUpload = async () => {
  if (!uploadFormRef.value) return
  
  try {
    await uploadFormRef.value.validate()
    
    if (!uploadForm.image) {
      ElMessage.error('请上传作品图片')
      return
    }
    
    uploading.value = true
    
    // 先上传图片
    const formData = new FormData()
    formData.append('image', uploadForm.image)
    
    const uploadRes = await api.post('/works/upload-image/', formData, {
      headers: {
        'Content-Type': 'multipart/form-data'
      }
    })
    
    if (!uploadRes.data.success) {
      ElMessage.error(uploadRes.data.message || '图片上传失败')
      uploading.value = false
      return
    }
    
    const imageUrl = uploadRes.data.data.url
    
    // 创建作品
    const workData = {
      title: uploadForm.title,
      description: uploadForm.description || '',
      cover_url: imageUrl,
      file_url: imageUrl,
      category: uploadForm.category || '',
      tags: uploadForm.tags,
      price: uploadForm.price || 0,
      visibility: 'public'
    }
    
    const createRes = await api.post('/works/', workData)
    
    ElMessage.success('作品上传成功，等待审核')
    
    // 重置表单
    uploadForm.image = null
    uploadForm.imagePreview = ''
    uploadForm.title = ''
    uploadForm.description = ''
    uploadForm.category = ''
    uploadForm.tagsInput = ''
    uploadForm.tags = []
    uploadForm.price = 0
    showUploadDialog.value = false
    
    // 刷新作品列表
    pagination.page = 1
    fetchWorks()
  } catch (error) {
    console.error('Upload error:', error)
    ElMessage.error(error.response?.data?.message || error.message || '上传失败，请稍后再试')
  } finally {
    uploading.value = false
  }
}

onMounted(() => {
  // 根据路由参数初始化标签
  if (route.query.tab === 'mine' && isAuthenticated.value) {
    activeTab.value = 'mine'
  } else if (route.query.tab && tabs.value.find(t => t.key === route.query.tab)) {
    // 如果是其他有效的标签页
    activeTab.value = route.query.tab
    const tab = tabs.value.find(t => t.key === route.query.tab)
    if (tab) {
      filters.ordering = tab.ordering
    }
  }
  fetchWorks()
  fetchAds()
})

// 监听路由参数变化
watch(
  () => route.query.tab,
  (newTab) => {
    if (newTab === 'mine') {
      activeTab.value = 'mine'
    } else if (!tabs.value.find(t => t.key === activeTab.value)) {
      // 如果当前标签不在可用标签中（比如退出登录后），切换回默认标签
      activeTab.value = 'discover'
    }
    pagination.page = 1
    fetchWorks()
  }
)

// 监听登录状态变化，更新标签列表
watch(
  () => isAuthenticated.value,
  () => {
    // 如果退出登录且当前在"我的作品"页面，切换回"发现"页面
    if (!isAuthenticated.value && activeTab.value === 'mine') {
      activeTab.value = 'discover'
      const newQuery = { ...route.query }
      delete newQuery.tab
      router.push({ query: newQuery })
      pagination.page = 1
      fetchWorks()
    }
  }
)
</script>

<style scoped>
.works-gallery {
  min-height: 100vh;
  background: #0a0a0a;
  padding: 0;
}

/* 顶部导航栏 */
.gallery-header {
  position: sticky;
  top: 0;
  z-index: 100;
  background: rgba(10, 10, 10, 0.95);
  backdrop-filter: blur(20px);
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
  padding: 1rem 2rem;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 2rem;
}

.header-tabs {
  display: flex;
  gap: 0.5rem;
  flex: 1;
}

.tab-item {
  padding: 0.75rem 1.5rem;
  color: rgba(255, 255, 255, 0.6);
  cursor: pointer;
  border-radius: 8px;
  transition: all 0.3s ease;
  font-size: 0.95rem;
  font-weight: 500;
  position: relative;
}

.tab-item:hover {
  color: rgba(255, 255, 255, 0.9);
  background: rgba(255, 255, 255, 0.05);
}

.tab-item.active {
  color: #fff;
  background: rgba(102, 126, 234, 0.2);
}

.tab-item.active::after {
  content: '';
  position: absolute;
  bottom: 0;
  left: 50%;
  transform: translateX(-50%);
  width: 60%;
  height: 2px;
  background: linear-gradient(90deg, #667eea, #764ba2);
  border-radius: 2px;
}

.header-actions {
  display: flex;
  align-items: center;
  gap: 1rem;
  flex-shrink: 0;
}

.header-search {
  flex-shrink: 0;
}

.upload-btn {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border: none;
  color: white;
  padding: 0.75rem 1.5rem;
  border-radius: 24px;
  font-weight: 500;
  transition: all 0.3s ease;
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

.upload-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 20px rgba(102, 126, 234, 0.4);
}

.search-input {
  width: 300px;
}

:deep(.search-input .el-input__wrapper) {
  background: rgba(255, 255, 255, 0.1);
  border: 1px solid rgba(255, 255, 255, 0.2);
  border-radius: 24px;
  padding: 0.5rem 1rem;
}

:deep(.search-input .el-input__wrapper:hover) {
  border-color: rgba(255, 255, 255, 0.3);
}

:deep(.search-input .el-input__inner) {
  color: rgba(255, 255, 255, 0.9);
}

:deep(.search-input .el-input__inner::placeholder) {
  color: rgba(255, 255, 255, 0.4);
}

/* 广告横幅 */
.banner-ads {
  padding: 1.5rem 2rem;
  display: flex;
  gap: 1.5rem;
  overflow-x: auto;
}

.banner-ad-item {
  position: relative;
  min-width: 400px;
  height: 200px;
  border-radius: 16px;
  overflow: hidden;
  cursor: pointer;
  transition: transform 0.3s ease;
  background: rgba(255, 255, 255, 0.1);
  backdrop-filter: blur(20px);
  -webkit-backdrop-filter: blur(20px);
  border: 1px solid rgba(255, 255, 255, 0.3);
  box-shadow: 
    0 8px 32px rgba(0, 0, 0, 0.3),
    inset 0 1px 0 rgba(255, 255, 255, 0.2);
}

.banner-ad-item:hover {
  transform: scale(1.02);
  background: rgba(255, 255, 255, 0.15);
  backdrop-filter: blur(25px);
  -webkit-backdrop-filter: blur(25px);
  border-color: rgba(255, 255, 255, 0.4);
  box-shadow: 
    0 12px 40px rgba(0, 0, 0, 0.4),
    inset 0 1px 0 rgba(255, 255, 255, 0.3);
}

.banner-ad-item img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.banner-ad-overlay {
  position: absolute;
  bottom: 0;
  left: 0;
  right: 0;
  background: linear-gradient(to top, rgba(0, 0, 0, 0.7), rgba(0, 0, 0, 0.3), transparent);
  backdrop-filter: blur(25px);
  -webkit-backdrop-filter: blur(25px);
  padding: 1.5rem;
  color: white;
  border-top: 1px solid rgba(255, 255, 255, 0.2);
  box-shadow: 0 -4px 16px rgba(0, 0, 0, 0.2);
}

.banner-ad-overlay h3 {
  margin: 0 0 0.5rem 0;
  font-size: 1.25rem;
  font-weight: 600;
}

.banner-ad-overlay p {
  margin: 0;
  font-size: 0.9rem;
  opacity: 0.9;
}

/* 作品瀑布流 */
.works-masonry {
  padding: 2rem;
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  /* gap: 1.5rem; */
  grid-auto-rows: 8px;
}

.work-item {
  cursor: pointer;
  border-radius: 12px;
  overflow: hidden;
  position: relative;
  background: rgba(255, 255, 255, 0.05);
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
}

.work-item:hover {
  transform: translateY(-8px);
  box-shadow: 0 20px 40px rgba(0, 0, 0, 0.5);
}

.work-item.work-large {
  grid-row-end: span 30;
}

.work-item.work-medium {
  grid-row-end: span 24;
}

.work-item.work-small {
  grid-row-end: span 20;
}

.work-image-wrapper {
  position: relative;
  width: 100%;
  height: 100%;
  overflow: hidden;
  display: flex;
  align-items: center;
  justify-content: center;
}

.work-image {
  width: 100%;
  max-height: 100%;
  object-fit: contain;
  transition: transform 0.5s ease;
}

.work-item:hover .work-image {
  transform: scale(1.1);
}

.work-overlay {
  position: absolute;
  bottom: 0;
  left: 0;
  right: 0;
  background: linear-gradient(to top, rgba(0, 0, 0, 0.9), transparent);
  padding: 1.25rem;
  opacity: 0;
  transition: opacity 0.3s ease;
}

.work-item:hover .work-overlay {
  opacity: 1;
}

.work-info {
  color: white;
}

.work-title {
  margin: 0 0 0.75rem 0;
  font-size: 1.1rem;
  font-weight: 600;
  line-height: 1.4;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
  color: white;
}

.work-meta {
  display: flex;
  align-items: center;
  gap: 1rem;
  font-size: 0.85rem;
  opacity: 0.9;
}

.work-author,
.work-stats {
  display: flex;
  align-items: center;
  gap: 0.35rem;
}

.work-price-badge {
  position: absolute;
  top: 1rem;
  right: 1rem;
  background: rgba(102, 126, 234, 0.9);
  color: white;
  padding: 0.4rem 0.8rem;
  border-radius: 20px;
  font-size: 0.75rem;
  font-weight: 600;
  backdrop-filter: blur(10px);
}

.work-price-badge.free {
  background: rgba(67, 194, 58, 0.9);
}

/* 加载更多 */
.load-more {
  padding: 2rem;
  text-align: center;
}

:deep(.load-more .el-button) {
  background: rgba(102, 126, 234, 0.2);
  border: 1px solid rgba(102, 126, 234, 0.5);
  color: rgba(255, 255, 255, 0.9);
  padding: 0.75rem 2rem;
  border-radius: 24px;
}

:deep(.load-more .el-button:hover) {
  background: rgba(102, 126, 234, 0.3);
  border-color: rgba(102, 126, 234, 0.7);
}

/* 空状态 */
:deep(.el-empty) {
  padding: 4rem 2rem;
}

:deep(.el-empty__description) {
  color: rgba(255, 255, 255, 0.5);
}

/* 上传对话框样式 */
:deep(.el-dialog) {
  background: #ffffff;
  border: 1px solid rgba(0, 0, 0, 0.1);
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.15);
}

:deep(.el-dialog__header) {
  color: #303133;
  border-bottom: 1px solid rgba(0, 0, 0, 0.1);
}

:deep(.el-dialog__title) {
  color: #303133;
  font-weight: 600;
}

:deep(.el-dialog__body) {
  color: #606266;
}

:deep(.el-form-item__label) {
  color: #606266;
  font-weight: 500;
}

:deep(.el-input__wrapper) {
  background: #ffffff;
  border: 1px solid #dcdfe6;
  box-shadow: none;
}

:deep(.el-input__wrapper:hover) {
  border-color: #c0c4cc;
}

:deep(.el-input__wrapper.is-focus) {
  border-color: #667eea;
  box-shadow: 0 0 0 2px rgba(102, 126, 234, 0.1);
}

:deep(.el-input__inner) {
  color: #303133;
}

:deep(.el-input__inner::placeholder) {
  color: #c0c4cc;
}

:deep(.el-textarea__inner) {
  background: #ffffff;
  border: 1px solid #dcdfe6;
  color: #303133;
}

:deep(.el-textarea__inner:hover) {
  border-color: #c0c4cc;
}

:deep(.el-textarea__inner:focus) {
  border-color: #667eea;
  box-shadow: 0 0 0 2px rgba(102, 126, 234, 0.1);
}

:deep(.el-input-number) {
  width: 100%;
}

:deep(.el-input-number__decrease),
:deep(.el-input-number__increase) {
  background: #f5f7fa;
  border-color: #dcdfe6;
  color: #606266;
}

:deep(.el-input-number__decrease:hover),
:deep(.el-input-number__increase:hover) {
  color: #667eea;
  border-color: #667eea;
}

.image-uploader {
  width: 100%;
}

:deep(.el-upload) {
  width: 100%;
}

:deep(.el-upload-dragger) {
  width: 100%;
  max-height: 400px;
  background: #fafafa;
  border: 2px dashed #dcdfe6;
  border-radius: 8px;
  padding: 2rem;
  transition: all 0.3s ease;
  overflow: hidden;
  display: flex;
  align-items: center;
  justify-content: center;
}

:deep(.el-upload-dragger:hover) {
  border-color: #667eea;
  background: #f0f4ff;
}

.uploaded-image {
  max-width: 80% !important;
  max-height: 300px !important;
  width: auto !important;
  height: auto !important;
  object-fit: contain !important;
  border-radius: 8px;
  display: block;
  margin: 0 auto;
}

.uploader-icon {
  font-size: 4rem;
  color: #c0c4cc;
  margin-bottom: 1rem;
}

.uploader-text {
  color: #606266;
  text-align: center;
}

.uploader-text p {
  margin: 0.5rem 0;
}

.uploader-hint {
  font-size: 0.85rem;
  color: #909399;
}

/* 响应式 */
@media (max-width: 768px) {
  .gallery-header {
    flex-direction: column;
    padding: 1rem;
  }
  
  .header-tabs {
    width: 100%;
    overflow-x: auto;
    padding-bottom: 0.5rem;
  }
  
  .header-actions {
    width: 100%;
    flex-direction: column;
  }
  
  .header-search {
    width: 100%;
  }
  
  .search-input {
    width: 100%;
  }
  
  .upload-btn {
    width: 100%;
    justify-content: center;
  }
  
  .works-masonry {
    grid-template-columns: repeat(auto-fill, minmax(160px, 1fr));
    gap: 1rem;
    padding: 1rem;
  }
  
  .banner-ads {
    padding: 1rem;
  }
  
  .banner-ad-item {
    min-width: 300px;
    height: 150px;
  }
}
</style>
