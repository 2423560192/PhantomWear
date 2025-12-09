<!--
  处理日志组件
  作用：展示AI处理过程中的日志信息
  功能：
  - 显示处理日志列表
  - 自动格式化日志时间
  - 支持滚动查看长日志
-->
<template>
  <div v-if="logs && logs.length > 0" class="processing-logs">
    <h3 class="text-sm font-medium mb-2 text-white">处理日志</h3>
    <div class="log-container glass-card p-2 max-h-32 overflow-y-auto text-xs text-white">
      <div v-for="(log, index) in logs" :key="index" class="log-item py-1">
        <span class="text-white/70 mr-2">{{ formatLogTime(index) }}</span>
        <span>{{ log }}</span>
      </div>
    </div>
  </div>
</template>

<script setup>
const props = defineProps({
  logs: {
    type: Array,
    default: () => []
  }
})

const formatLogTime = (index) => {
  const now = new Date()
  return now.toLocaleTimeString('zh-CN', {
    hour: '2-digit',
    minute: '2-digit',
    second: '2-digit'
  })
}
</script>

<style scoped>
.processing-logs {
  margin-top: 16px;
}

.log-container {
  background: rgba(255, 255, 255, 0.15);
  backdrop-filter: blur(16px);
  -webkit-backdrop-filter: blur(16px);
  border: 1px solid rgba(255, 255, 255, 0.3);
  border-radius: 8px;
}

.log-item {
  line-height: 1.5;
}
</style>

