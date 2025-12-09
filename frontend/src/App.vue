<template>
  <div id="app">
    <!-- 毛玻璃壁纸背景 -->
    <GlassmorphismBackground />
    <router-view />
  </div>
</template>

<script setup>
import { onMounted, watch } from 'vue'
import { useRoute } from 'vue-router'
import { useAppStore } from './stores/app'
import GlassmorphismBackground from './components/GlassmorphismBackground.vue'

const appStore = useAppStore()
const route = useRoute()

// 根据路由控制页面滚动
const updateScrollBehavior = () => {
  // 首页允许滚动，其他页面禁止主页面滚动
  const isHomePage = route.path === '/'
  
  if (isHomePage) {
    // 首页：允许滚动
    document.body.style.overflow = 'auto'
    document.documentElement.style.overflow = 'auto'
    document.body.classList.remove('no-scroll')
    document.documentElement.classList.remove('no-scroll')
    document.getElementById('app')?.classList.remove('no-scroll')
  } else {
    // 其他页面：禁止主页面滚动
    document.body.style.overflow = 'hidden'
    document.documentElement.style.overflow = 'hidden'
    document.body.classList.add('no-scroll')
    document.documentElement.classList.add('no-scroll')
    document.getElementById('app')?.classList.add('no-scroll')
  }
}

// 监听路由变化
watch(() => route.path, () => {
  updateScrollBehavior()
}, { immediate: true })

onMounted(() => {
  // 初始化应用
  appStore.init()
  // 初始化滚动行为
  updateScrollBehavior()
})
</script>

<style scoped>
#app {
  position: relative;
  z-index: 1;
  background: transparent;
}

#app:not(.no-scroll) {
  min-height: 100vh;
}

#app.no-scroll {
  height: 100vh;
  overflow: hidden;
}
</style>

<style>
/* 全局样式：让 body 背景为白色，使用我们的背景组件 */
body {
  background: #ffffff !important;
}

/* 隐藏 body 的伪元素背景 */
body::before {
  display: none !important;
}

/* 确保背景组件显示在最底层 */
.glassmorphism-background {
  z-index: -1 !important;
}

/* 禁止主页面滚动时的样式 */
body.no-scroll {
  overflow: hidden !important;
  height: 100vh !important;
}

html.no-scroll {
  overflow: hidden !important;
  height: 100vh !important;
}

/* 确保 #app 在非首页时也是固定高度 */
#app:not(.home-page) {
  /* height: 100vh; */
  overflow: hidden;
}
</style>

