import { ref, nextTick } from 'vue'
import { ElMessage } from 'element-plus'

export function useHistoryImageViewer() {
  const selectedHistoryItem = ref(null)
  const historyImageRef = ref(null)
  const historyImageRotation = ref(0)
  const historyImageScale = ref(1)
  const historyImageTranslateX = ref(0)
  const historyImageTranslateY = ref(0)
  const isHistoryImageDragging = ref(false)
  const historyImageDragStart = ref({ x: 0, y: 0 })

  // 查看历史记录项（在中间区域展示）
  const viewHistoryItem = (item, clearResult) => {
    if (!item.url) return
    
    // 清除当前处理结果，显示历史记录图片
    if (clearResult) {
      clearResult()
    }
    selectedHistoryItem.value = item
    
    // 重置图片变换
    resetHistoryImageTransform()
    
    // 等待 DOM 更新后居中图片
    setTimeout(() => {
      centerHistoryImage()
    }, 100)
  }

  // 重置历史记录图片变换
  const resetHistoryImageTransform = () => {
    historyImageRotation.value = 0
    historyImageScale.value = 1
    historyImageTranslateX.value = 0
    historyImageTranslateY.value = 0
    setTimeout(() => {
      centerHistoryImage()
    }, 50)
  }

  // 居中历史记录图片
  const centerHistoryImage = () => {
    if (!historyImageRef.value || !selectedHistoryItem.value) return
    
    const container = document.querySelector('.history-view-container')
    if (!container) return
    
    const containerRect = container.getBoundingClientRect()
    const img = historyImageRef.value
    const naturalWidth = img.naturalWidth || img.width || 0
    const naturalHeight = img.naturalHeight || img.height || 0
    
    if (naturalWidth === 0 || naturalHeight === 0) {
      img.onload = () => {
        const containerRect = container.getBoundingClientRect()
        const w = img.naturalWidth || img.width
        const h = img.naturalHeight || img.height
        
        const fitScale = Math.min(containerRect.width / w, containerRect.height / h, 1)
        
        if (historyImageScale.value === 1) {
          historyImageScale.value = fitScale
        }
        
        historyImageTranslateX.value = (containerRect.width - w * historyImageScale.value) / 2
        historyImageTranslateY.value = (containerRect.height - h * historyImageScale.value) / 2
      }
      return
    }
    
    const fitScale = Math.min(
      containerRect.width / naturalWidth,
      containerRect.height / naturalHeight,
      1
    )
    
    if (historyImageScale.value === 1) {
      historyImageScale.value = fitScale
    }
    
    historyImageTranslateX.value = (containerRect.width - naturalWidth * historyImageScale.value) / 2
    historyImageTranslateY.value = (containerRect.height - naturalHeight * historyImageScale.value) / 2
  }

  // 旋转历史记录图片
  const rotateHistoryImage = (angle) => {
    historyImageRotation.value += angle
  }

  // 缩放历史记录图片
  const zoomHistoryImage = (type) => {
    if (type === 'in') {
      historyImageScale.value = Math.min(historyImageScale.value * 1.2, 5)
    } else {
      historyImageScale.value = Math.max(historyImageScale.value / 1.2, 0.1)
    }
  }

  // 鼠标滚轮缩放历史记录图片
  const handleHistoryImageWheel = (e) => {
    e.preventDefault()
    const delta = e.deltaY > 0 ? 0.9 : 1.1
    historyImageScale.value = Math.max(0.1, Math.min(5, historyImageScale.value * delta))
  }

  // 鼠标拖拽历史记录图片
  const handleHistoryImageMouseDown = (e) => {
    if (e.button !== 0) return
    isHistoryImageDragging.value = true
    historyImageDragStart.value = { 
      x: e.clientX - historyImageTranslateX.value, 
      y: e.clientY - historyImageTranslateY.value 
    }
    
    const handleMouseMove = (e) => {
      if (!isHistoryImageDragging.value) return
      historyImageTranslateX.value = e.clientX - historyImageDragStart.value.x
      historyImageTranslateY.value = e.clientY - historyImageDragStart.value.y
    }
    
    const handleMouseUp = () => {
      isHistoryImageDragging.value = false
      document.removeEventListener('mousemove', handleMouseMove)
      document.removeEventListener('mouseup', handleMouseUp)
    }
    
    document.addEventListener('mousemove', handleMouseMove)
    document.addEventListener('mouseup', handleMouseUp)
  }

  // 下载历史记录图片
  const downloadHistoryImage = () => {
    if (!selectedHistoryItem.value || !selectedHistoryItem.value.url) return
    
    const link = document.createElement('a')
    link.href = selectedHistoryItem.value.url
    link.download = selectedHistoryItem.value.url.split('/').pop() || 'image.png'
    link.target = '_blank'
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
    
    ElMessage.success('开始下载')
  }

  // 清除选中的历史记录项
  const clearSelectedHistoryItem = () => {
    selectedHistoryItem.value = null
  }

  return {
    selectedHistoryItem,
    historyImageRef,
    historyImageRotation,
    historyImageScale,
    historyImageTranslateX,
    historyImageTranslateY,
    isHistoryImageDragging,
    viewHistoryItem,
    resetHistoryImageTransform,
    rotateHistoryImage,
    zoomHistoryImage,
    handleHistoryImageWheel,
    handleHistoryImageMouseDown,
    downloadHistoryImage,
    clearSelectedHistoryItem
  }
}

