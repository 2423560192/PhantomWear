<!--
  主导航组件
  作用：提供网站的主要导航菜单，包括桌面端和移动端的导航栏
  功能：
  - 支持多级菜单（带子菜单的导航项）
  - 响应式设计（桌面端横排菜单，移动端下拉菜单）
  - 路由导航集成
  - 当前路由高亮显示
-->
<template>
  <nav class="main-navigation">
    <!-- Desktop Navigation -->
    <div class="hidden md:flex items-center space-x-1">
      <div 
        v-for="item in navigationItems" 
        :key="item.path" 
        class="nav-item-wrapper"
        :class="{ 'has-submenu': item.children }"
      >
        <router-link 
          :to="item.path" 
          class="nav-link"
        >
          <span class="flex items-center gap-1">
            <el-icon><component :is="item.icon" /></el-icon>
            {{ item.title }}
          </span>
          <el-icon v-if="item.children" class="submenu-arrow"><ArrowDown /></el-icon>
        </router-link>
        
        <!-- Submenu -->
        <div v-if="item.children" class="submenu">
          <router-link 
            v-for="child in item.children.filter(c => c.available)" 
            :key="child.path || child.title"
            :to="child.path" 
            class="submenu-item"
          >
            <span class="flex items-center gap-2">
              <el-icon><component :is="child.icon" /></el-icon>
              {{ child.title }}
            </span>
            <span v-if="child.badge" class="submenu-badge">{{ child.badge }}</span>
          </router-link>
          <div 
            v-for="child in item.children.filter(c => !c.available)" 
            :key="child.path || child.title"
            class="submenu-item submenu-item--disabled"
          >
            <span class="flex items-center gap-2">
              <el-icon><component :is="child.icon" /></el-icon>
              {{ child.title }}
            </span>
            <span class="submenu-badge">敬请期待</span>
          </div>
        </div>
      </div>
    </div>
    
    <!-- Mobile Navigation -->
    <div class="md:hidden">
      <el-dropdown trigger="click">
        <el-button class="mobile-menu-button">
          <el-icon><Menu /></el-icon>
        </el-button>
        
        <template #dropdown>
          <el-dropdown-menu>
            <template v-for="item in navigationItems">
              <!-- Main items -->
              <el-dropdown-item v-if="!item.children" :key="item.path" @click="$router.push(item.path)">
                <span class="flex items-center gap-2">
                  <el-icon><component :is="item.icon" /></el-icon>
                  {{ item.title }}
                </span>
              </el-dropdown-item>
              
              <!-- Items with children -->
              <template v-else>
                <el-dropdown-item :key="`${item.path}-header`" divided>
                  <span class="flex items-center gap-2 font-medium">
                    <el-icon><component :is="item.icon" /></el-icon>
                    {{ item.title }}
                  </span>
                </el-dropdown-item>
                
                <el-dropdown-item 
                  v-for="child in item.children" 
                  :key="child.path || child.title" 
                  :disabled="!child.available"
                  @click="child.available && $router.push(child.path)"
                >
                  <span class="flex items-center gap-2 pl-4">
                    <el-icon><component :is="child.icon" /></el-icon>
                    {{ child.title }}
                  </span>
                  <span class="submenu-badge ml-auto">
                    {{ child.available ? child.badge : '敬请期待' }}
                  </span>
                </el-dropdown-item>
              </template>
            </template>
          </el-dropdown-menu>
        </template>
      </el-dropdown>
    </div>
  </nav>
</template>

<script setup>
import { ref, markRaw } from 'vue'
import {
  Picture,
  MagicStick,
  Connection,
  Brush,
  Files,
  VideoPlay,
  Collection,
  User,
  Wallet,
  Menu,
  ArrowDown,
  House,
  ChatLineRound
} from '@element-plus/icons-vue'

const navigationItems = ref([
  {
    title: '首页',
    path: '/',
    icon: markRaw(House)
  },
  {
    title: 'AI工具',
    path: '/ai/extract-pattern',
    icon: markRaw(MagicStick),
    children: [
      {
        title: '印花提取',
        path: '/ai/extract-pattern',
        icon: markRaw(Picture),
        badge: '多版本',
        available: true
      },

      {
        title: 'AI接回位',
        path: '/ai/seamless',
        icon: markRaw(Brush),
        badge: '10积分',
        available: true
      },
      {
        title: 'AI矢量化',
        path: '/ai/vectorize',
        icon: markRaw(Files),
        badge: '15积分',
        available: true
      },
      {
        title: 'AI重绘',
        path: '/ai/repaint',
        icon: markRaw(VideoPlay),
        badge: '20积分',
        available: true
      }
    ]
  },
  {
    title: '作品广场',
    path: '/works',
    icon: markRaw(Collection)
  },
  {
    title: '交流室',
    path: '/chat',
    icon: markRaw(ChatLineRound)
  },
  {
    title: '积分中心',
    path: '/scores',
    icon: markRaw(Wallet)
  }
])
</script>

<style scoped>
.main-navigation {
  display: flex;
  align-items: center;
  position: relative;
  z-index: 10;
}

.nav-item-wrapper {
  position: relative;
  z-index: 100;
}

.nav-item-wrapper.has-submenu:hover {
  z-index: 1000;
}

.nav-item-wrapper.has-submenu:hover .submenu {
  opacity: 1;
  visibility: visible;
  transform: translateY(5px);
}

.nav-link {
  position: relative;
  display: flex;
  align-items: center;
  gap: 4px;
  padding: 4px 22px;
  border-radius: 12px;
  font-size: 20px;
  font-weight: 500;
  color: rgba(51, 65, 85, 0.9);
  transition: all 0.3s ease;
  text-decoration: none;
  cursor: pointer;
  z-index: 1;
  white-space: nowrap;
}

.nav-link:hover {
  background: rgba(99, 102, 241, 0.1);
  color: rgba(99, 102, 241, 0.95);
  transform: translateY(-1px);
}

.nav-link.router-link-active {
  background: var(--btn-primary-bg);
  color: white;
}

.has-submenu {
  padding-right: 28px;
}

.submenu-arrow {
  position: absolute;
  right: 3px;
  top: 50%;
  transform: translateY(-50%);
  transition: transform 0.3s ease;
}

.nav-item-wrapper.has-submenu:hover .submenu-arrow {
  transform: translateY(-50%) rotate(180deg);
}

.submenu {
  position: absolute;
  top: 100%;
  left: 0;
  width: 220px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border: 1px solid rgba(255, 255, 255, 0.2);
  border-radius: 12px;
  padding: 8px;
  box-shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.1);
  opacity: 0;
  visibility: hidden;
  transform: translateY(10px);
  transition: all 0.3s ease;
  z-index: 10000;
  backdrop-filter: blur(16px);
  -webkit-backdrop-filter: blur(16px);
  margin-top: 4px;
  pointer-events: auto;
  isolation: isolate;
}

.submenu-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 10px 16px;
  border-radius: 8px;
  font-size: 14px;
  color: rgba(255, 255, 255, 0.9);
  transition: all 0.2s ease;
  text-decoration: none;
  cursor: pointer;
}

.submenu-item:hover {
  background: rgba(255, 255, 255, 0.15);
  transform: translateX(2px);
  color: white;
}

.submenu-item--disabled {
  cursor: not-allowed;
  opacity: 0.6;
}

.submenu-item--disabled:hover {
  background: transparent;
  transform: none;
}

.submenu-badge {
  font-size: 12px;
  padding: 2px 6px;
  border-radius: 10px;
  background: rgba(255, 255, 255, 0.2);
  color: rgba(255, 255, 255, 0.9);
}

.mobile-menu-button {
  padding: 8px;
  border-radius: 8px;
  background: var(--btn-secondary-bg);
  border: 1px solid var(--border-color);
}

</style>
