<!--
  AI功能侧边栏组件
  作用：提供AI功能列表导航菜单
  功能：
  - 显示所有AI功能列表
  - 当前路由高亮显示
  - 点击跳转到对应功能页面
-->
<template>
  <div class="ai-sidebar">
    <h3 class="sidebar-title">AI功能</h3>
    <div class="sidebar-menu">
      <component
        v-for="item in aiFeatures"
        :key="item.path || item.title"
        :is="item.available ? 'router-link' : 'div'"
        v-bind="item.available ? { to: item.path } : {}"
        class="sidebar-item"
        :class="{
          active: item.available && isActive(item.path),
          'sidebar-item--disabled': !item.available
        }"
      >
        <div class="sidebar-item-icon">
        </div>
        <div class="sidebar-item-content">
          <div class="sidebar-item-title">{{ item.title }}</div>
          <div class="sidebar-item-desc" :title="item.description">{{ item.description }}</div>
        </div>
        <span v-if="!item.available" class="sidebar-item-badge">敬请期待</span>
      </component>
    </div>
  </div>
</template>

<script setup>
import { computed, markRaw } from 'vue'
import { useRoute } from 'vue-router'
import {
  Picture,
  MagicStick,
  Connection,
  Brush,
  Files,
  VideoPlay
} from '@element-plus/icons-vue'

const route = useRoute()

const aiFeatures = [
  {
    title: '印花提取',
    description: '智能提取印花图案，支持标准/进阶/进阶Pro',
    path: '/ai/extract-pattern',
    icon: markRaw(Picture),
    available: true
  },
  {
    title: 'AI接回位',
    description: '四方连续图案处理',
    path: '/ai/seamless',
    icon: markRaw(Brush),
    available: true
  },
  {
    title: 'AI矢量化',
    description: '将图片转换为矢量图',
    path: '/ai/vectorize',
    icon: markRaw(Files),
    available: true
  },
  {
    title: 'AI重绘',
    description: '使用Ultra进行图像重绘',
    path: '/ai/repaint',
    icon: markRaw(VideoPlay),
    available: true
  }
]

// Check if the current route matches the sidebar item
const isActive = (path) => {
  return route.path === path
}
</script>

<style scoped>
.ai-sidebar {
  width: 100%;
  max-width: 100%;
  height: 100%;
  margin-left: auto;
  padding: 12px;
  border-radius: 16px;
  background: linear-gradient(135deg, rgba(255, 255, 255, 0.2) 0%, rgba(255, 255, 255, 0.1) 100%);
  backdrop-filter: blur(20px);
  -webkit-backdrop-filter: blur(20px);
  border: 1px solid rgba(255, 255, 255, 0.25);
  box-shadow: 
    0 8px 32px rgba(0, 0, 0, 0.12),
    0 2px 8px rgba(0, 0, 0, 0.08),
    inset 0 1px 0 rgba(255, 255, 255, 0.3);
  display: flex;
  flex-direction: column;
  transition: all 0.3s ease;
}

/* 适配暗色主题 */
/* body.theme-dark .ai-sidebar,
body.theme-gradient .ai-sidebar,
body.theme-glass .ai-sidebar {
} */

.sidebar-title {
  font-size: 18px;
  font-weight: 700;
  margin-bottom: 12px;
  padding-bottom: 12px;
  border-bottom: 2px solid rgba(255, 255, 255, 0.2);
  color: #1e293b;
  background: linear-gradient(135deg, #1e293b 0%, #475569 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  letter-spacing: -0.5px;
}

.sidebar-menu {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.sidebar-item {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 100%;
  margin: 0 auto;
  padding: 10px 16px;
  border-radius: 9999px;
  cursor: pointer;
  text-decoration: none;
  color: #475569;
  background: rgba(255, 255, 255, 0.1);
  border: 1px solid rgba(255, 255, 255, 0.15);
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  position: relative;
  overflow: visible;
}

.sidebar-item::after {
  content: '';
  position: absolute;
  top: 50%;
  left: 50%;
  width: 0;
  height: 0;
  border-radius: 50%;
  background: radial-gradient(circle, rgba(72, 118, 255, 0.4) 0%, transparent 70%);
  transform: translate(-50%, -50%);
  transition: width 0.4s ease, height 0.4s ease;
  pointer-events: none;
  z-index: 0;
}

.sidebar-item:hover {
  background: rgba(255, 255, 255, 0.2);
  transform: translateX(4px);
  border-color: rgba(255, 255, 255, 0.25);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.sidebar-item:hover .sidebar-item-desc {
  opacity: 1;
  max-height: 20px;
  margin-top: 2px;
}

.sidebar-item:active {
  transform: translateX(4px) scale(0.98);
}

.sidebar-item.active {
  background: #4876ff;
  color: #4876ff;
  border-color: rgba(72, 118, 255, 0.5);
  box-shadow: 
    0 8px 24px rgba(72, 118, 255, 0.35),
    0 4px 12px rgba(72, 118, 255, 0.25),
    inset 0 1px 0 rgba(255, 255, 255, 0.3),
    inset 0 -1px 0 rgba(0, 0, 0, 0.1),
    0 0 20px rgba(72, 118, 255, 0.2);
  transform: translateX(4px) translateY(-1px);
}

.sidebar-item.active::after {
  width: 200px;
  height: 200px;
  background: radial-gradient(circle, rgba(72, 118, 255, 0.15) 0%, transparent 70%);
}

.sidebar-item--disabled {
  cursor: not-allowed;
  opacity: 0.6;
}

.sidebar-item-icon {
  display: none;
  align-items: center;
  justify-content: center;
  width: 38px;
  height: 38px;
  border-radius: 10px;
  margin-right: 10px;
  flex-shrink: 0;
  transition: all 0.3s ease;
  position: relative;
  z-index: 1;
}

.sidebar-item:hover .sidebar-item-icon {
  background: rgba(255, 255, 255, 0.25);
  transform: scale(1.05);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.sidebar-item.active .sidebar-item-icon {
  background: rgba(72, 118, 255, 0.4);
  border-color: rgba(72, 118, 255, 0.5);
  box-shadow: 
    0 6px 16px rgba(72, 118, 255, 0.35),
    inset 0 1px 0 rgba(255, 255, 255, 0.4),
    0 0 15px rgba(72, 118, 255, 0.3);
  transform: scale(1.08);
}

.sidebar-item.active .sidebar-item-icon :deep(svg) {
  color: #4876ff;
  filter: drop-shadow(0 0 4px rgba(72, 118, 255, 0.6));
}

.sidebar-item-content {
  flex: 1;
  position: relative;
  z-index: 1;
  text-align: center;
}

.sidebar-item-title {
  font-weight: 600;
  margin-bottom: 0;
  font-size: 14px;
  transition: color 0.3s ease;
  line-height: 1.4;
  color: #1e293b;
}

.sidebar-item.active .sidebar-item-title {
  font-weight: 800;
  color: white;
}

.sidebar-item-desc {
  position: absolute;
  bottom: calc(100% + 10px);
  left: 50%;
  transform: translate(-50%, 6px);
  white-space: nowrap;
  padding: 4px 12px;
  border-radius: 999px;
  font-size: 11px;
  line-height: 1.2;
  background: rgba(255, 255, 255, 0.95);
  border: 1px solid rgba(72, 118, 255, 0.3);
  color: #1e293b;
  box-shadow: 0 6px 15px rgba(15, 23, 42, 0.15);
  opacity: 0;
  visibility: hidden;
  pointer-events: none;
  transition: opacity 0.2s ease, transform 0.2s ease;
  z-index: 1000;
}

.sidebar-item-desc::after {
  content: '';
  position: absolute;
  top: 100%;
  left: 50%;
  width: 8px;
  height: 8px;
  background: rgba(255, 255, 255, 0.95);
  border-top: 1px solid rgba(72, 118, 255, 0.3);
  border-left: 1px solid rgba(72, 118, 255, 0.3);
  border-radius: 2px;
  transform-origin: center;
  transform: translate(-50%, -4px) rotate(45deg);
}

.sidebar-item:hover .sidebar-item-desc {
  opacity: 1;
  visibility: visible;
  transform: translate(-50%, 0);
}

.sidebar-item.active .sidebar-item-desc {
  opacity: 0;
  visibility: hidden;
}

.sidebar-item-badge {
  margin-left: auto;
  font-size: 12px;
  color: var(--text-secondary);
}

/* Responsive adjustments */
@media (max-width: 768px) {
  .sidebar-item {
    padding: 10px;
  }
  
  .sidebar-item-icon {
    width: 32px;
    height: 32px;
    margin-right: 8px;
  }
  
  .sidebar-item-desc {
    display: none;
  }
}
</style>
