<!--
  Before/After 图片对比组件
  功能：显示两张图片的对比，可以通过拖动中间的分割线来查看对比效果
-->
<template>
<div
  class="before-after-container"
  :class="{ 'full-height': fullHeight }"
  ref="containerRef"
>
    <!-- 错误提示 -->
    <div v-if="beforeImageError || afterImageError" class="error-message">
      <p v-if="beforeImageError">原图加载失败: {{ beforeImage }}</p>
      <p v-if="afterImageError">处理后图片加载失败: {{ afterImage }}</p>
    </div>
    
    <div class="before-after-wrapper">
      <!-- 原图（Before） -->
      <div class="image-layer before-layer">
        <img
          :src="beforeImage"
          alt="原图"
          class="comparison-image"
          @load="() => handleImageLoad('before')"
          @error="(e) => handleImageError('before')"
        />
        <div class="label before-label">{{ reverse ? '处理后' : '原图' }}</div>
      </div>

      <!-- 处理后图片（After） -->
      <div
        class="image-layer after-layer"
        :style="{ clipPath: reverse ? `inset(0 0 0 ${position}%)` : `inset(0 ${100 - position}% 0 0)` }"
      >
        <img
          :src="afterImage"
          alt="处理后"
          class="comparison-image"
          @load="() => handleImageLoad('after')"
          @error="(e) => handleImageError('after')"
        />
        <div class="label after-label">{{ reverse ? '原图' : '处理后' }}</div>
      </div>

      <!-- 拖动条 -->
      <div
        class="slider-handle"
        :style="{ left: `${position}%` }"
        @mousedown="handleMouseDown"
        @touchstart="handleTouchStart"
      >
        <div class="slider-line"></div>
        <div class="slider-icon">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M8 6 L16 6 M8 12 L16 12 M8 18 L16 18" />
          </svg>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onBeforeUnmount } from 'vue'

const props = defineProps({
  beforeImage: {
    type: String,
    required: true
  },
  afterImage: {
    type: String,
    required: true
  },
  initialPosition: {
    type: Number,
    default: 50
  },
  reverse: {
    type: Boolean,
    default: false
  },
  fullHeight: {
    type: Boolean,
    default: false
  }
})

const containerRef = ref(null)
const position = ref(props.initialPosition)
const isDragging = ref(false)

const beforeImageLoaded = ref(false)
const afterImageLoaded = ref(false)
const beforeImageError = ref(false)
const afterImageError = ref(false)

const handleImageError = (type) => {
  console.error(`[BeforeAfter] ${type === 'before' ? '原图' : '处理后图片'}加载失败`, type === 'before' ? props.beforeImage : props.afterImage)
  if (type === 'before') {
    beforeImageError.value = true
  } else {
    afterImageError.value = true
  }
}

const handleImageLoad = (type) => {
  if (type === 'before') {
    beforeImageLoaded.value = true
  } else {
    afterImageLoaded.value = true
  }
}

const updatePosition = (clientX) => {
  if (!containerRef.value) return
  
  const rect = containerRef.value.getBoundingClientRect()
  const x = clientX - rect.left
  const percent = Math.max(0, Math.min(100, (x / rect.width) * 100))
  position.value = percent
}

const handleMouseDown = (e) => {
  e.preventDefault()
  isDragging.value = true
  updatePosition(e.clientX)
  
  const handleMouseMove = (e) => {
    if (isDragging.value) {
      updatePosition(e.clientX)
    }
  }
  
  const handleMouseUp = () => {
    isDragging.value = false
    document.removeEventListener('mousemove', handleMouseMove)
    document.removeEventListener('mouseup', handleMouseUp)
  }
  
  document.addEventListener('mousemove', handleMouseMove)
  document.addEventListener('mouseup', handleMouseUp)
}

const handleTouchStart = (e) => {
  e.preventDefault()
  isDragging.value = true
  const touch = e.touches[0]
  updatePosition(touch.clientX)
  
  const handleTouchMove = (e) => {
    if (isDragging.value && e.touches[0]) {
      updatePosition(e.touches[0].clientX)
    }
  }
  
  const handleTouchEnd = () => {
    isDragging.value = false
    document.removeEventListener('touchmove', handleTouchMove)
    document.removeEventListener('touchend', handleTouchEnd)
  }
  
  document.addEventListener('touchmove', handleTouchMove, { passive: false })
  document.addEventListener('touchend', handleTouchEnd)
}

onBeforeUnmount(() => {
  // 清理事件监听
  isDragging.value = false
})
</script>

<style scoped>
.before-after-container {
  width: 100%;
  position: relative;
  border-radius: 12px;
  overflow: hidden;
  border: 1px solid var(--border-color);
  background: rgba(255, 255, 255, 0.8);
  height: clamp(280px, 45vw, 520px);
  max-height: 520px;
}

.before-after-container.full-height {
  height: 100%;
  max-height: none;
}

.before-after-wrapper {
  position: relative;
  width: 100%;
  height: 100%;
  overflow: hidden;
  user-select: none;
  touch-action: none;
}

.image-layer {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  overflow: hidden;
}

.before-layer {
  z-index: 1;
}

.after-layer {
  z-index: 2;
}

.comparison-image {
  width: 100%;
  height: 100%;
  object-fit: contain;
  display: block;
  pointer-events: none;
  background: #f5f5f5;
}

.label {
  position: absolute;
  top: 16px;
  padding: 6px 12px;
  background: rgba(0, 0, 0, 0.6);
  color: white;
  font-size: 14px;
  font-weight: 600;
  border-radius: 6px;
  z-index: 10;
  pointer-events: none;
  backdrop-filter: blur(4px);
}

.before-label {
  left: 16px;
}

.after-label {
  right: 16px;
}

.slider-handle {
  position: absolute;
  top: 0;
  bottom: 0;
  width: 4px;
  margin-left: -2px;
  cursor: ew-resize;
  z-index: 20;
  display: flex;
  align-items: center;
  justify-content: center;
}

.slider-line {
  position: absolute;
  top: 0;
  bottom: 0;
  width: 2px;
  background: white;
  box-shadow: 0 0 8px rgba(0, 0, 0, 0.3);
}

.slider-icon {
  position: absolute;
  width: 40px;
  height: 40px;
  background: white;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.2);
  color: #333;
  /* 移除过渡动画 */
  /* transition: transform 0.2s ease; */
}

/* 移除hover效果 */
/* .slider-handle:hover .slider-icon {
  transform: scale(1.1);
} */

.slider-icon svg {
  width: 20px;
  height: 20px;
}

.error-message {
  padding: 16px;
  background: #fee;
  border: 1px solid #fcc;
  border-radius: 8px;
  color: #c33;
  margin-bottom: 16px;
}

.error-message p {
  margin: 4px 0;
  font-size: 12px;
  word-break: break-all;
}

/* 响应式调整 */
@media (max-width: 768px) {
  .label {
    font-size: 12px;
    padding: 4px 8px;
    top: 12px;
  }
  
  .before-label {
    left: 12px;
  }
  
  .after-label {
    right: 12px;
  }
  
  .slider-icon {
    width: 32px;
    height: 32px;
  }
  
  .slider-icon svg {
    width: 16px;
    height: 16px;
  }
}
</style>

