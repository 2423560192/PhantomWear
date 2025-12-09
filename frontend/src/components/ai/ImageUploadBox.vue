<!--
  图片上传框组件
  作用：提供图片上传和预览功能
  功能：
  - 拖拽上传图片
  - 点击上传图片
  - 图片预览
  - 替换图片
  - 删除图片
  - 自动清理URL资源
-->
<template>
  <div :class="wrapperClasses">
    <el-upload
      class="upload-box"
      drag
      :auto-upload="false"
      :on-change="handleFileChange"
      :file-list="fileList"
      :show-file-list="false"
      accept="image/jpeg,image/png,image/jpg"
    >
      <!-- 无文件时的上传引导 -->
      <template v-if="!file">
        <div class="upload-empty">
          <el-icon class="upload-icon"><UploadFilled /></el-icon>
          <div class="upload-text">
            <h3>拖入图片或点击上传</h3>
            <p>支持 JPG/PNG 格式，单图≤20MB</p>
          </div>
          <el-button type="primary" size="large">选择图片</el-button>
        </div>
      </template>
      
      <!-- 有文件时的预览（占满上传框） -->
      <template v-else-if="fileUrl">
        <div class="upload-preview">
          <!-- 图片预览（占满容器） -->
          <div class="image-container">
            <img :src="fileUrl" class="preview-img" alt="预览图" />
          </div>
          
          <!-- 悬浮操作栏 -->
          <div class="action-bar">
            <el-button 
              :icon="Refresh" 
              size="small" 
              @click="handleReplace"
            />
            <el-button 
              :icon="Delete" 
              type="danger" 
              size="small" 
              @click="clearFile"
            />
          </div>
        </div>
      </template>
    </el-upload>
  </div>
</template>

<script setup>
import { ref, watch, onBeforeUnmount, computed } from 'vue'
import { UploadFilled, Delete, Refresh } from '@element-plus/icons-vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { inflate } from 'pako'

const props = defineProps({
  modelValue: {
    type: [File, String],
    default: null
  },
  size: {
    type: String,
    default: 'small',
    validator: (value) => ['small', 'medium', 'large'].includes(value)
  }
})

const emit = defineEmits(['update:modelValue', 'change'])

const file = ref(props.modelValue)
const fileUrl = ref('')
const fileList = ref([])
const textDecoder = new TextDecoder()
const wrapperClasses = computed(() => [
  'upload-wrapper',
  `upload-wrapper--${props.size}`
])

// 判断是否为URL字符串
const isUrlString = (value) => {
  return typeof value === 'string' && (value.startsWith('http://') || value.startsWith('https://') || value.startsWith('/'))
}

const resetUploadState = () => {
  file.value = null
  fileList.value = []
  clearFileUrl()
}

// 监听外部传入的文件变化
watch(() => props.modelValue, (newValue) => {
  if (newValue !== file.value) {
    file.value = newValue
    if (newValue) {
      if (isUrlString(newValue)) {
        // 如果是URL字符串，直接使用
        clearFileUrl()
        fileUrl.value = newValue
      } else {
        // 如果是File对象，创建ObjectURL
        updateFileUrl(newValue)
      }
    } else {
      clearFileUrl()
    }
  }
}, { immediate: true })

// 监听内部文件变化
watch(file, (newFile) => {
  emit('update:modelValue', newFile)
  emit('change', newFile)
})

// 更新文件预览URL
const updateFileUrl = (fileObj) => {
  clearFileUrl()
  if (fileObj) {
    // 只有 File 对象才调用 createObjectURL
    if (fileObj instanceof File || fileObj instanceof Blob) {
    fileUrl.value = URL.createObjectURL(fileObj)
    } else if (typeof fileObj === 'string') {
      // 如果是 URL 字符串，直接使用
      fileUrl.value = fileObj
    }
  }
}

// 清除文件预览URL
const clearFileUrl = () => {
  if (fileUrl.value) {
    // 只有 blob URL 才需要 revoke
    if (fileUrl.value.startsWith('blob:')) {
    URL.revokeObjectURL(fileUrl.value)
    }
    fileUrl.value = ''
  }
}

// 检查图片尺寸（已移除分辨率限制）
const checkImageDimensions = (fileObj) => {
  return new Promise((resolve, reject) => {
    const img = new Image()
    const url = URL.createObjectURL(fileObj)
    
    img.onload = () => {
      URL.revokeObjectURL(url)
      const width = img.width
      const height = img.height
      
      // 不再检查分辨率限制，直接通过
        resolve({ width, height })
    }
    
    img.onerror = () => {
      URL.revokeObjectURL(url)
      reject(new Error('无法读取图片尺寸'))
    }
    
    img.src = url
  })
}

// 文件上传处理
const handleFileChange = async (uploadFile) => {
  const rawFile = uploadFile.raw
  if (!rawFile) {
    return
  }

  try {
    const colorMode = await detectImageColorMode(rawFile)
    if (colorMode === 'cmyk') {
      await showCmykAlert()
      return
    }
  } catch (error) {
    console.warn('[ImageUploadBox] 色彩模式检测失败', error)
  }
  
  // 检查图片尺寸（仅用于验证图片是否可读，不再限制分辨率）
  try {
    await checkImageDimensions(rawFile)
    file.value = rawFile
    updateFileUrl(rawFile)
  } catch (error) {
    // 如果图片无法读取，仍然允许上传（可能是某些特殊格式）
    // 只显示警告，不阻止上传
    console.warn('图片尺寸检查失败，但仍允许上传:', error.message)
    file.value = rawFile
    updateFileUrl(rawFile)
  }
}

const showCmykAlert = async () => {
  resetUploadState()
  try {
    await ElMessageBox.alert(
      '检测到图片为 CMYK 颜色模式，暂不支持 CMYK JPG/PNG，请转换为 RGB 后重新上传。',
      '提示',
      {
        type: 'warning',
        confirmButtonText: '好的'
      }
    )
  } catch (error) {
    // 用户取消弹窗等情况无需处理
  }
}

const detectImageColorMode = async (fileObj) => {
  const buffer = await fileObj.arrayBuffer()
  const bytes = new Uint8Array(buffer)
  const fileType = (fileObj.type || '').toLowerCase()
  const fileName = (fileObj.name || '').toLowerCase()

  if (fileType.includes('jpeg') || fileType.includes('jpg') || fileName.endsWith('.jpg') || fileName.endsWith('.jpeg')) {
    return detectJpegColorMode(bytes)
  }

  if (fileType.includes('png') || fileName.endsWith('.png')) {
    return detectPngColorMode(bytes)
  }

  return 'unknown'
}

const detectJpegColorMode = (bytes) => {
  if (bytes.length < 4 || bytes[0] !== 0xff || bytes[1] !== 0xd8) {
    return 'unknown'
  }

  let offset = 2
  while (offset + 3 < bytes.length) {
    if (bytes[offset] !== 0xff) {
      break
    }

    const marker = bytes[offset + 1]
    if (marker === 0xd9 || marker === 0xda) {
      break
    }

    const length = (bytes[offset + 2] << 8) + bytes[offset + 3]
    if (length < 2 || offset + 2 + length > bytes.length) {
      break
    }

    // Start Of Frame markers
    if ((marker >= 0xc0 && marker <= 0xc3) || (marker >= 0xc5 && marker <= 0xc7) || (marker >= 0xc9 && marker <= 0xcb) || (marker >= 0xcd && marker <= 0xcf)) {
      const componentCount = bytes[offset + 9]
      if (componentCount === 4) {
        return 'cmyk'
      }
      return 'rgb'
    }

    // Adobe APP14 marker
    if (marker === 0xee && length >= 12) {
      const identifier = getStringFromBytes(bytes, offset + 4, 5)
      if (identifier === 'Adobe') {
        const transform = bytes[offset + 13]
        if (transform === 2) {
          return 'cmyk'
        }
        if (transform === 0 || transform === 1) {
          return 'rgb'
        }
      }
    }

    offset += 2 + length
  }

  return 'rgb'
}

const detectPngColorMode = (bytes) => {
  const signature = [137, 80, 78, 71, 13, 10, 26, 10]
  if (bytes.length < signature.length) {
    return 'unknown'
  }
  for (let i = 0; i < signature.length; i += 1) {
    if (bytes[i] !== signature[i]) {
      return 'unknown'
    }
  }

  let offset = 8
  while (offset + 8 <= bytes.length) {
    const chunkLength = readUint32(bytes, offset)
    const chunkType = getStringFromBytes(bytes, offset + 4, 4)
    const dataStart = offset + 8

    if (dataStart + chunkLength > bytes.length) {
      break
    }

    if (chunkType === 'iCCP') {
      const iccBytes = extractPngIccProfile(bytes, dataStart, chunkLength)
      if (iccBytes) {
        const colorSpace = detectColorSpaceFromIcc(iccBytes)
        if (colorSpace === 'cmyk') {
          return 'cmyk'
        }
      }
    }

    if (chunkType === 'IEND') {
      break
    }

    offset += 12 + chunkLength
  }

  return 'rgb'
}

const extractPngIccProfile = (bytes, start, length) => {
  let nameEnd = start
  const dataEnd = start + length
  while (nameEnd < dataEnd && bytes[nameEnd] !== 0) {
    nameEnd += 1
  }

  if (nameEnd + 1 >= dataEnd) {
    return null
  }

  const compressionMethod = bytes[nameEnd + 1]
  if (compressionMethod !== 0) {
    return null
  }

  const compressedStart = nameEnd + 2
  const compressedBytes = bytes.slice(compressedStart, dataEnd)

  try {
    return inflate(compressedBytes)
  } catch (error) {
    console.warn('[ImageUploadBox] PNG ICC 解压失败', error)
    return null
  }
}

const detectColorSpaceFromIcc = (iccBytes) => {
  if (!iccBytes || iccBytes.length < 20) {
    return 'unknown'
  }

  const signature = getStringFromBytes(iccBytes, 16, 4)
  if (signature === 'CMYK') {
    return 'cmyk'
  }

  const profileText = safeDecodeText(iccBytes)
  if (profileText && /CMYK/i.test(profileText)) {
    return 'cmyk'
  }

  return 'rgb'
}

const getStringFromBytes = (bytes, start, length) => {
  const slice = bytes.slice(start, start + length)
  return Array.from(slice)
    .map((byte) => String.fromCharCode(byte))
    .join('')
}

const readUint32 = (bytes, offset) => {
  return (
    ((bytes[offset] << 24) | (bytes[offset + 1] << 16) | (bytes[offset + 2] << 8) | bytes[offset + 3]) >>> 0
  )
}

const safeDecodeText = (data) => {
  try {
    return textDecoder.decode(data)
  } catch (error) {
    return ''
  }
}

// 替换图片方法
const handleReplace = () => {
  const uploadElement = document.querySelector('.upload-box .el-upload')
  if (uploadElement) {
    uploadElement.click()
  }
}

// 清除文件
const clearFile = () => {
  resetUploadState()
}

// 组件销毁时清理URL
onBeforeUnmount(() => {
  clearFileUrl()
})
</script>

<style scoped>
/* 全新上传框样式 */
.upload-wrapper {
  width: 100%;
  overflow: hidden;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
  border-radius: 12px;
  --upload-padding: 16px;
  --upload-min-height: 160px;
  --upload-icon-size: 32px;
  --upload-title-size: 14px;
  --upload-text-size: 12px;
}

.upload-wrapper--medium {
  --upload-padding: 20px;
  --upload-min-height: 180px;
  --upload-icon-size: 36px;
  --upload-title-size: 15px;
  --upload-text-size: 13px;
}

.upload-wrapper--large {
  --upload-padding: 24px;
  --upload-min-height: 200px;
  --upload-icon-size: 40px;
  --upload-title-size: 16px;
  --upload-text-size: 14px;
}

.upload-box {
  width: 100%;
  height: 100%;
}

/* 隐藏上传框的默认提示文字 */
.upload-box :deep(.el-upload-dragger) {
  width: 100%;
  height: 100%;
  border: none;
  background: transparent;
  padding: 0;
  display: flex;
  align-items: center;
  justify-content: center;
}

.upload-box :deep(.el-upload-dragger__text) {
  display: none;
}

.upload-box :deep(.el-upload__text) {
  display: none;
}

.upload-box :deep(.el-upload__tip) {
  display: none;
}

.upload-box :deep(.el-upload-dragger) {
  width: 100%;
  height: 100%;
  padding: 0;
  border: none;
  background: transparent;
}

.upload-box :deep(.el-upload-list) {
  display: none !important;
}

/* 无文件时的上传引导样式 */
.upload-empty {
  width: 100%;
  min-height: var(--upload-min-height);
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: var(--upload-padding);
  background: linear-gradient(145deg, #f8fafc, #eef2ff);
  border: 2px dashed #cbd5e1;
  border-radius: 12px;
}

/* 移除hover效果 */
/* .upload-empty:hover {
  border-color: #6366f1;
  background: linear-gradient(145deg, #f0f9ff, #e0e7ff);
} */

.upload-icon {
  font-size: var(--upload-icon-size);
  color: #4876ff;
  margin-bottom: 10px;
}

.upload-text {
  text-align: center;
  margin-bottom: 16px;
}

.upload-text h3 {
  font-size: var(--upload-title-size);
  font-weight: 600;
  color: #1e293b;
  margin-bottom: 6px;
}

.upload-text p {
  font-size: var(--upload-text-size);
  color: #64748b;
}

.upload-empty :deep(.el-button) {
  padding: 0 20px;
  height: 40px;
  font-size: 14px;
}

/* 有文件时的预览样式（占满上传框） */
.upload-preview {
  width: 100%;
  min-height: var(--upload-min-height);
  position: relative;
  border-radius: 12px;
  overflow: hidden;
  border: 1px solid #e2e8f0;
  background-color: #f8fafc;
}

.image-container {
  width: 100%;
  height: 100%; /* 图片容器占满整个上传框 */
  display: flex;
  align-items: center;
  justify-content: center;
  background-color: #f8fafc;
}

.preview-img {
  max-width: 100%;
  max-height: 100%;
  width: auto;
  height: auto;
  object-fit: contain; /* 保持比例，等比例缩放填充容器 */
  display: block;
  /* 对于宽图，让它尽可能大地显示 */
  min-width: 0;
  min-height: 0;
}

/* 悬浮操作按钮 */
.action-bar {
  position: absolute;
  top: 12px;
  right: 12px;
  display: flex;
  gap: 8px;
  z-index: 10;
}

.action-bar .el-button {
  width: 36px;
  height: 36px;
  border-radius: 50%;
  background-color: rgba(255, 255, 255, 0.85);
  box-shadow: 0 2px 6px rgba(0, 0, 0, 0.1);
  padding: 0;
}
.action-bar .el-button.el-button--danger {
  border-color: rgba(239, 68, 68, 0.6);
}
.action-bar .el-button.el-button--danger :deep(.el-icon),
.action-bar .el-button.el-button--danger :deep(svg) {
  color: #ef4444;
  fill: currentColor;
}

/* 响应式调整 */
@media (max-width: 768px) {
  .upload-wrapper {
    height: 320px;
  }
  
  .upload-empty {
    padding: 24px;
  }
  
  .upload-icon {
    font-size: 36px;
  }
  
  .upload-text h3 {
    font-size: 16px;
  }
  
  .action-bar .el-button {
    width: 32px;
    height: 32px;
  }
}
</style>
