<template>
  <div class="min-h-screen bg-gray-100 dark:bg-gray-900">
    <el-container class="min-h-screen">
      <el-aside width="220px" class="bg-white dark:bg-gray-800 border-r border-gray-200 dark:border-gray-700">
        <div class="px-6 py-4 border-b border-gray-200 dark:border-gray-700">
          <div class="text-lg font-semibold text-gray-800 dark:text-gray-100">管理后台</div>
          <div class="text-xs text-gray-500 dark:text-gray-400 mt-1">子非鱼AI平台</div>
        </div>
        <el-menu
          :default-active="activeMenu"
          class="border-0"
          router
          background-color="transparent"
        >
          <el-menu-item index="/dashboard">
            <el-icon><DataBoard /></el-icon>
            <span>数据大屏</span>
          </el-menu-item>
          <el-menu-item index="/works-audit">
            <el-icon><DocumentChecked /></el-icon>
            <span>作品审核</span>
          </el-menu-item>
          <el-menu-item index="/works-manage">
            <el-icon><Collection /></el-icon>
            <span>作品管理</span>
          </el-menu-item>
          <el-menu-item index="/users">
            <el-icon><User /></el-icon>
            <span>用户管理</span>
          </el-menu-item>
          <el-menu-item index="/scores">
            <el-icon><Coin /></el-icon>
            <span>积分管理</span>
          </el-menu-item>
          <el-menu-item index="/ads">
            <el-icon><Promotion /></el-icon>
            <span>广告管理</span>
          </el-menu-item>
          <el-menu-item index="/chat">
            <el-icon><ChatLineRound /></el-icon>
            <span>聊天室管理</span>
          </el-menu-item>
          <el-menu-item index="/tasks">
            <el-icon><List /></el-icon>
            <span>任务管理</span>
          </el-menu-item>
          <el-menu-item index="/notices">
            <el-icon><Bell /></el-icon>
            <span>系统通知</span>
          </el-menu-item>
          <el-menu-item index="/prompts">
            <el-icon><EditPen /></el-icon>
            <span>提示词管理</span>
          </el-menu-item>
        </el-menu>
      </el-aside>
      <el-container>
        <el-header class="flex items-center justify-between px-6 py-4 bg-white dark:bg-gray-800 border-b border-gray-200 dark:border-gray-700">
          <div class="text-base font-medium text-gray-700 dark:text-gray-200">
            {{ currentTitle }}
          </div>
          <div class="flex items-center space-x-4 text-sm text-gray-600 dark:text-gray-300">
            <span>管理员：{{ userStore.user?.username }}</span>
            <el-button type="text" @click="handleLogout">退出登录</el-button>
          </div>
        </el-header>
        <el-main class="bg-gray-50 dark:bg-gray-900" :class="{ 'dashboard-main': isDashboard }">
          <div v-if="!isDashboard" class="max-w-7xl mx-auto px-6 py-6">
            <router-view />
          </div>
          <router-view v-else />
        </el-main>
      </el-container>
    </el-container>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { DocumentChecked, User, Coin, Collection, DataBoard, ChatLineRound, List, Promotion, Bell, EditPen } from '@element-plus/icons-vue'
import { useUserStore } from '../stores/user'
import { ElMessage } from 'element-plus'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()

const menuTitleMap = {
  '/dashboard': '数据大屏',
  '/works-audit': '作品审核',
  '/works-manage': '作品管理',
  '/users': '用户管理',
  '/scores': '积分管理',
  '/ads': '广告管理',
  '/chat': '聊天室管理',
  '/tasks': '任务管理',
  '/notices': '系统通知',
  '/prompts': '提示词管理'
}

const activeMenu = computed(() => {
  const path = route.path
  if (path === '/' || path.startsWith('/dashboard')) {
    return '/dashboard'
  }
  if (path.startsWith('/works-audit')) {
    return '/works-audit'
  }
  if (path.startsWith('/works-manage')) {
    return '/works-manage'
  }
  if (path.startsWith('/users')) {
    return '/users'
  }
  if (path.startsWith('/scores')) {
    return '/scores'
  }
  if (path.startsWith('/ads')) {
    return '/ads'
  }
  if (path.startsWith('/chat')) {
    return '/chat'
  }
  if (path.startsWith('/tasks')) {
    return '/tasks'
  }
  if (path.startsWith('/notices')) {
    return '/notices'
  }
  if (path.startsWith('/prompts')) {
    return '/prompts'
  }
  return path
})

const currentTitle = computed(() => {
  return menuTitleMap[activeMenu.value] || '管理控制台'
})

const isDashboard = computed(() => {
  return route.path === '/' || route.path.startsWith('/dashboard')
})

const handleLogout = async () => {
  await userStore.logout()
  ElMessage.success('已退出登录')
  router.push('/login')
}
</script>

<style scoped>
.el-menu-item {
  color: rgb(75 85 99);
  font-weight: 500;
}

.el-menu-item.is-active {
  color: rgb(59 130 246);
  background: rgba(59, 130, 246, 0.12);
  border-right: 3px solid rgb(59 130 246);
}

.dark .el-menu-item {
  color: rgb(209 213 219);
}

.dark .el-menu-item.is-active {
  color: rgb(96 165 250);
  background: rgba(96, 165, 250, 0.12);
  border-right: 3px solid rgb(96 165 250);
}

.dashboard-main {
  padding: 0 !important;
  overflow: hidden;
}
</style>

