<!--
  结果展示组件
  作用：统一展示AI处理结果，支持单图和多图展示
  功能：
  - 显示原图（可选）
  - 显示处理结果（支持单图和多图）
  - 单图下载
  - 批量下载
  - 重新生成操作
  - 图片预览（点击放大）
-->
<template>
  <div v-if="result && !loading" class="result-container">
    <div v-if="showOriginal && originalImageUrl" class="mb-6">
      <h4 class="text-sm font-medium mb-2 text-gray-500">原图</h4>
      <div class="flex justify-center">
        <el-image
          :src="originalImageUrl"
          fit="contain"
          class="original-image"
          :preview-src-list="originalImageUrl ? [originalImageUrl] : []"
        />
      </div>
    </div>
    
    <div class="mb-6">
      <h4 class="text-sm font-medium mb-2 text-gray-500">{{ resultTitle || '处理结果' }}</h4>
      <div v-if="resultImages && resultImages.length > 1" class="grid grid-cols-1 md:grid-cols-2 gap-4">
        <div 
          v-for="(path, index) in resultImages" 
          :key="index"
          class="result-card"
        >
          <el-image
            :src="path"
            fit="contain"
            class="result-image"
            @click="openResultPreview(index)"
          />
          <div v-if="showDownloadButton" class="flex justify-center mt-2">
            <el-button size="small" @click="handleDownload(path)">
              <span class="flex items-center gap-1">
                <el-icon><Download /></el-icon>
                {{ downloadButtonText || '下载' }}
              </span>
            </el-button>
          </div>
        </div>
      </div>
      <div v-else class="flex justify-center">
        <div class="result-card">
          <el-image
            :src="primaryImage"
            fit="contain"
            class="result-image"
            @click="openResultPreview(0)"
          />
          <div v-if="showDownloadButton && resultImages && resultImages.length === 1" class="flex justify-center mt-2">
            <el-button size="small" @click="handleDownload(primaryImage)">
              <span class="flex items-center gap-1">
                <el-icon><Download /></el-icon>
                {{ downloadButtonText || '下载' }}
              </span>
            </el-button>
          </div>
        </div>
      </div>
    </div>
    
    <div v-if="showActionButtons" class="flex justify-center mt-6 gap-4">
      <el-button 
        v-if="showDownloadButton && resultImages && resultImages.length > 1" 
        type="primary" 
        @click="handleDownloadAll"
      >
        <span class="flex items-center gap-2">
          <el-icon><Download /></el-icon>
          {{ downloadAllButtonText || '下载结果' }}
        </span>
      </el-button>
      <el-button v-if="showResetButton" @click="handleReset">
        <span class="flex items-center gap-2">
          <el-icon><RefreshRight /></el-icon>
          {{ resetButtonText || '重新生成' }}
        </span>
      </el-button>
    </div>
    
    <el-image-viewer
      v-if="isResultPreviewVisible"
      :url-list="previewList"
      :initial-index="resultPreviewIndex"
      @close="closeResultPreview"
    />
  </div>
</template>

<script setup>
import { computed, ref } from 'vue'
import { Download, RefreshRight } from '@element-plus/icons-vue'

const props = defineProps({
  result: {
    type: Object,
    default: null
  },
  loading: {
    type: Boolean,
    default: false
  },
  originalImageUrl: {
    type: String,
    default: ''
  },
  showOriginal: {
    type: Boolean,
    default: true
  },
  resultTitle: {
    type: String,
    default: '处理结果'
  },
  showDownloadButton: {
    type: Boolean,
    default: true
  },
  downloadButtonText: {
    type: String,
    default: '下载'
  },
  downloadAllButtonText: {
    type: String,
    default: '下载结果'
  },
  showActionButtons: {
    type: Boolean,
    default: true
  },
  showResetButton: {
    type: Boolean,
    default: true
  },
  resetButtonText: {
    type: String,
    default: '重新生成'
  }
})

const emit = defineEmits(['download', 'download-all', 'reset'])

const resultImages = computed(() => {
  if (!props.result) return []
  
  // 优先使用 output_paths
  if (props.result.output_paths && Array.isArray(props.result.output_paths)) {
    return props.result.output_paths.filter(Boolean)
  }
  
  // 否则使用 output_path
  if (props.result.output_path) {
    return [props.result.output_path]
  }
  
  return []
})

const primaryImage = computed(() => {
  if (resultImages.value.length > 0) {
    return resultImages.value[0]
  }
  return props.result?.output_path || ''
})

const previewList = computed(() => {
  if (resultImages.value.length > 0) {
    return resultImages.value
  }
  return props.result?.output_path ? [props.result.output_path] : []
})

const isResultPreviewVisible = ref(false)
const resultPreviewIndex = ref(0)

const openResultPreview = (index = 0) => {
  if (!previewList.value.length) return
  resultPreviewIndex.value = Math.min(
    Math.max(index, 0),
    previewList.value.length - 1
  )
  isResultPreviewVisible.value = true
}

const closeResultPreview = () => {
  isResultPreviewVisible.value = false
}

const handleDownload = (path) => {
  if (path) {
    window.open(path, '_blank')
  }
  emit('download', path)
}

const handleDownloadAll = () => {
  resultImages.value.forEach(path => {
    if (path) {
      window.open(path, '_blank')
    }
  })
  emit('download-all', resultImages.value)
}

const handleReset = () => {
  emit('reset')
}
</script>

<style scoped>
.result-container {
  width: 100%;
}

.original-image {
  max-width: 100%;
  height: 200px;
  object-fit: contain;
  border-radius: 8px;
  border: 1px solid var(--border-color);
  background: rgba(0, 0, 0, 0.03);
}

.result-image {
  width: 100%;
  height: 250px;
  object-fit: contain;
  border-radius: 8px;
  border: 1px solid var(--border-color);
  background: rgba(0, 0, 0, 0.03);
  cursor: zoom-in;
}

.result-card {
  padding: 8px;
  border-radius: 12px;
  /* 移除过渡动画 */
  /* transition: all 0.3s ease; */
}

/* 移除hover效果 - hover-lift类已不再使用 */
/* .hover-lift {
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
}

.hover-lift:hover {
  transform: translateY(-5px);
  box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.1), 0 10px 10px -5px rgba(0, 0, 0, 0.04);
} */

@media (max-width: 768px) {
  .result-image {
    height: 200px;
  }
}
</style>

