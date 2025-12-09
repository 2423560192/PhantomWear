<!--
  毛玻璃背景组件
  作用：提供带有毛玻璃效果的背景图片和呼吸动画效果
  功能：
  - 全屏背景图片显示
  - 增强的呼吸动画效果
  - 多层叠加效果增强视觉层次
-->
<template>
  <div class="glassmorphism-background">
    <!-- 全屏背景图片 -->
    <img 
      src="/static/background.jpg" 
      alt="全屏背景" 
      class="fullscreen-bg base-layer"
    >
    
    <!-- 增强呼吸感的叠加层 -->
    <div class="overlay overlay-1"></div>
    <div class="overlay overlay-2"></div>
  </div>
</template>

<script setup>
// 纯背景组件，专注于增强的呼吸效果
</script>

<style scoped>
.glassmorphism-background {
  position: fixed;
  top: 0;
  left: 0;
  width: 100vw;
  height: 100vh;
  z-index: -1;
  overflow: hidden;
}

.fullscreen-bg {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  object-fit: cover;
}

/* 基础层呼吸动画 - 更明显的缩放和透明度变化 */
.base-layer {
  animation: breathe 6s ease-in-out infinite;
}

/* 叠加层增强呼吸感和流动效果 */
.overlay {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  pointer-events: none;
  background-size: 200% 200%;
}

/* 第一层叠加 - 增强色彩呼吸 */
.overlay-1 {
  background: 
    radial-gradient(circle at 30% 30%, rgba(59, 130, 246, 0.08) 0%, transparent 50%),
    radial-gradient(circle at 70% 70%, rgba(139, 92, 246, 0.08) 0%, transparent 50%);
  animation: breathe 7s ease-in-out infinite 0.5s, flow 20s linear infinite;
}

/* 第二层叠加 - 增强流动感 */
.overlay-2 {
  background: 
    radial-gradient(circle at 60% 20%, rgba(236, 72, 153, 0.06) 0%, transparent 40%),
    radial-gradient(circle at 20% 80%, rgba(59, 130, 246, 0.06) 0%, transparent 40%);
  animation: breathe 8s ease-in-out infinite 1s, flow 25s linear infinite reverse;
}

/* 增强版呼吸动画 - 更明显的变化幅度 */
@keyframes breathe {
  0%, 100% { 
    opacity: 0.7; 
    transform: scale(1);
  }
  50% { 
    opacity: 1; 
    transform: scale(1.1);
  }
}

/* 流动动画 - 增加缓慢的位置变化 */
@keyframes flow {
  0% {
    background-position: 0% 0%;
    transform: translate(0, 0);
  }
  25% {
    background-position: 15% 5%;
    transform: translate(-2%, 1%);
  }
  50% {
    background-position: 30% 10%;
    transform: translate(-4%, 2%);
  }
  75% {
    background-position: 10% 15%;
    transform: translate(-2%, 1%);
  }
  100% {
    background-position: 0% 0%;
    transform: translate(0, 0);
  }
}
</style>