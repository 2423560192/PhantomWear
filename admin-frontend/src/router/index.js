import { createRouter, createWebHistory } from 'vue-router'
import { useUserStore } from '../stores/user'
import { ElMessage } from 'element-plus'

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('../views/Login.vue'),
    meta: { requiresAuth: false }
  },
  {
    path: '/',
    component: () => import('../layouts/AdminLayout.vue'),
    meta: { requiresAuth: true, requiresAdmin: true },
    children: [
      {
        path: '',
        redirect: '/dashboard'
      },
      {
        path: 'dashboard',
        name: 'AdminDashboard',
        component: () => import('../views/Dashboard.vue')
      },
      {
        path: 'works-audit',
        name: 'AdminWorksAudit',
        component: () => import('../views/WorksAudit.vue')
      },
      {
        path: 'works-manage',
        name: 'AdminWorksManage',
        component: () => import('../views/WorksManage.vue')
      },
      {
        path: 'users',
        name: 'AdminUsers',
        component: () => import('../views/UserManage.vue')
      },
      {
        path: 'scores',
        name: 'AdminScores',
        component: () => import('../views/ScoreManage.vue')
      },
      {
        path: 'ads',
        name: 'AdminAds',
        component: () => import('../views/AdsManage.vue')
      },
      {
        path: 'chat',
        name: 'AdminChat',
        component: () => import('../views/ChatManage.vue')
      },
      {
        path: 'tasks',
        name: 'AdminTasks',
        component: () => import('../views/TaskManage.vue')
      },
      {
        path: 'notices',
        name: 'AdminNotices',
        component: () => import('../views/NoticeManage.vue')
      },
      {
        path: 'prompts',
        name: 'AdminPrompts',
        component: () => import('../views/PromptManage.vue')
      }
    ]
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

// 路由守卫
router.beforeEach(async (to, from, next) => {
  const userStore = useUserStore()
  const requiresAuth = to.matched.some(record => record.meta?.requiresAuth)
  const requiresAdmin = to.matched.some(record => record.meta?.requiresAdmin)

  const ensureUserLoaded = async () => {
    if (!userStore.user && userStore.token) {
      const result = await userStore.fetchUserInfo()
      return result?.success
    }
    return !!userStore.user
  }

  if (requiresAuth) {
    if (!userStore.isAuthenticated) {
      const ok = await ensureUserLoaded()
      if (!ok) {
        next({ name: 'Login', query: { redirect: to.fullPath } })
        return
      }
    }
  }

  if (requiresAdmin) {
    const ok = await ensureUserLoaded()
    if (!ok || !userStore.user?.is_staff) {
      ElMessage.error('您没有管理员权限')
      next({ name: 'Login' })
      return
    }
  }

  next()
})

export default router

