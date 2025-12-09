<template>
  <div class="ai-layout">
    <!-- 全屏背景图片 - 带呼吸动画 -->
    <img 
      src="/static/background.jpg" 
      alt="全屏背景" 
      class="fullscreen-bg"
    >
    <div class="content-overlay"></div>
    <div class="w-full px-6 pt-1 pb-1 relative z-10">
      <div class="grid grid-cols-1 lg:grid-cols-[130px,minmax(0,1fr)] gap-2">
        <!-- Sidebar -->
        <div class="h-[calc(100vh-152px)] self-start">
          <AISidebar />
        </div>
        
        <!-- Main Content -->
        <div class="self-start">
          <keep-alive>
          <router-view />
          </keep-alive>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import AISidebar from '../components/ai/AISidebar.vue'
</script>

<style scoped>
.ai-layout {
  min-height: calc(100vh - 80px);
  position: relative;
}

.content-overlay {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background-color: rgba(255, 255, 255, 0.08);
  backdrop-filter: blur(100px);
  -webkit-backdrop-filter: blur(100px);
  z-index: 1;
  animation: breathe-blur 5s ease-in-out infinite;
}

/* 全屏背景图片样式 */
.fullscreen-bg {
  position: fixed;
  top: 0;
  left: 0;
  width: 100vw;
  height: 100vh;
  object-fit: cover;
  z-index: -1;
  animation: breathe-bg 6s ease-in-out infinite;
}
</style>
