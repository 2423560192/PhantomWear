<!--
  处理中状态显示组件
  作用：统一展示AI处理中的加载动画和提示信息
  功能：
  - 显示加载动画
  - 自定义消息和副消息
  - 可选的进度条显示
  - 可配置是否显示进度文本
-->
<template>
  <div class="processing-display flex-1 flex flex-col items-center justify-center">
    <div class="processing-animation mb-6">
      <div class="processing-circle"></div>
    </div>
    <p class="text-lg font-medium text-white">{{ message || '正在处理中...' }}</p>
    <p v-if="subMessage" class="text-white/80 mt-2">{{ subMessage }}</p>
    <div v-if="showProgress" class="progress-bar mt-4 w-64 h-2 bg-white/20 rounded-full overflow-hidden">
      <div 
        class="h-full bg-indigo-500 transition-all duration-300"
        :style="{ width: `${progress}%` }"
      ></div>
    </div>
    <p v-if="showProgress && showProgressText" class="text-xs text-white/80 mt-1">{{ progress }}%</p>
  </div>
</template>

<script setup>
defineProps({
  message: {
    type: String,
    default: '正在处理中...'
  },
  subMessage: {
    type: String,
    default: ''
  },
  progress: {
    type: Number,
    default: 0
  },
  showProgress: {
    type: Boolean,
    default: false
  },
  showProgressText: {
    type: Boolean,
    default: true
  }
})
</script>

<style scoped>
.processing-animation {
  width: 80px;
  height: 80px;
  position: relative;
}

.processing-circle {
  position: absolute;
  width: 100%;
  height: 100%;
  border: 4px solid rgba(0, 0, 0, 0.1);
  border-top-color: var(--el-color-primary);
  border-radius: 50%;
  animation: spin 1s linear infinite;
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}

.progress-bar {
  background-color: rgba(0, 0, 0, 0.05);
  border-radius: 9999px;
}

.progress-bar > div {
  background: #4876ff;
  border-radius: 9999px;
  transition: width 0.3s ease;
}
</style>

