<!--
  主题切换组件
  作用：提供应用的主题切换功能，支持多种主题模式
  功能：
  - 渐变背景主题
  - 毛玻璃主题
  - 主题状态持久化
-->
<template>
  <div class="theme-switcher">
    <el-dropdown trigger="click" @command="handleThemeChange">
      <div class="theme-btn glass-effect">
        <component :is="currentThemeIcon" class="icon" />
        <span class="label">{{ currentThemeLabel }}</span>
        <el-icon class="arrow"><arrow-down /></el-icon>
      </div>
      <template #dropdown>
        <el-dropdown-menu class="theme-dropdown">
          <el-dropdown-item 
            command="gradient" 
            :class="{ active: themeMode === 'gradient' }"
          >
            <div class="theme-option">
              <el-icon><Sunny /></el-icon>
              <div class="theme-info">
                <div class="theme-name">渐变背景</div>
                <div class="theme-desc">动态彩色渐变</div>
              </div>
              <el-icon v-if="themeMode === 'gradient'" class="check"><Check /></el-icon>
            </div>
          </el-dropdown-item>
          
          <el-dropdown-item 
            command="glass" 
            :class="{ active: themeMode === 'glass' }"
          >
            <div class="theme-option">
              <el-icon><MagicStick /></el-icon>
              <div class="theme-info">
                <div class="theme-name">毛玻璃</div>
                <div class="theme-desc">磨砂玻璃效果</div>
              </div>
              <el-icon v-if="themeMode === 'glass'" class="check"><Check /></el-icon>
            </div>
          </el-dropdown-item>
          
        </el-dropdown-menu>
      </template>
    </el-dropdown>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useAppStore } from '../stores/app'
import { Sunny, MagicStick, ArrowDown, Check } from '@element-plus/icons-vue'

const appStore = useAppStore()
const themeMode = computed(() => appStore.themeMode)

const themeConfig = {
  gradient: { icon: Sunny, label: '渐变' },
  glass: { icon: MagicStick, label: '毛玻璃' },
}

// 兼容旧数据：如果 themeMode 是 light/dark 等未知值，统一按 glass 显示
const currentThemeIcon = computed(() => themeConfig[themeMode.value]?.icon || themeConfig.glass.icon)
const currentThemeLabel = computed(() => themeConfig[themeMode.value]?.label || themeConfig.glass.label)

const handleThemeChange = (mode) => {
  appStore.setThemeMode(mode)
}
</script>

<style scoped>
.theme-switcher {
  display: flex;
  align-items: center;
}

.theme-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
  padding: 8px 12px;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.3s ease;
  user-select: none;
  background: transparent;
  border: 1px solid transparent;
  color: var(--text-primary);
  width: 100px;
  white-space: nowrap;
  writing-mode: horizontal-tb;
}

.theme-btn:hover {
  background: var(--btn-secondary-bg);
  border-color: var(--border-color);
}

.theme-btn .icon {
  font-size: 16px;
  color: var(--text-primary);
}

.theme-btn .label {
  font-size: 13px;
  font-weight: 500;
  color: var(--text-primary);
  white-space: nowrap;
  writing-mode: horizontal-tb;
}

.theme-btn .arrow {
  font-size: 14px;
  transition: transform 0.3s ease;
  color: var(--text-secondary);
}

.theme-btn:hover .arrow {
  transform: rotate(180deg);
}

:deep(.theme-dropdown) {
  padding: 8px;
  border-radius: 12px;
  backdrop-filter: blur(20px);
  -webkit-backdrop-filter: blur(20px);
  min-width: 220px;
}

body.theme-gradient :deep(.theme-dropdown),
body.theme-glass :deep(.theme-dropdown) {
  background: rgba(20, 27, 45, 0.95);
  border: 1px solid rgba(255, 255, 255, 0.1);
}

body.theme-light :deep(.theme-dropdown) {
  background: rgba(255, 255, 255, 0.95);
  border: 1px solid rgba(59, 130, 246, 0.2);
}

:deep(.el-dropdown-menu__item) {
  padding: 0;
  border-radius: 8px;
  margin-bottom: 4px;
}

:deep(.el-dropdown-menu__item:last-child) {
  margin-bottom: 0;
}

.theme-option {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px;
  width: 100%;
  transition: all 0.3s ease;
}

:deep(.el-dropdown-menu__item:hover) .theme-option {
  background: rgba(59, 130, 246, 0.15);
}

body.theme-light :deep(.el-dropdown-menu__item:hover) .theme-option {
  background: rgba(59, 130, 246, 0.1);
}

:deep(.el-dropdown-menu__item.active) .theme-option {
  background: rgba(59, 130, 246, 0.2);
}

.theme-option .el-icon {
  font-size: 20px;
  flex-shrink: 0;
}

.theme-info {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.theme-name {
  font-size: 14px;
  font-weight: 500;
}

body.theme-gradient .theme-name,
body.theme-glass .theme-name {
  color: rgba(15, 23, 42, 0.95);
}

body.theme-light .theme-name {
  color: rgba(15, 23, 42, 0.95);
}

.theme-desc {
  font-size: 12px;
  opacity: 0.6;
}

.check {
  color: #67c23a;
  font-size: 18px;
}
</style>
