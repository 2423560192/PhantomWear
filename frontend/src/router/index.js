import { createRouter, createWebHistory } from 'vue-router'
import { ElMessage } from 'element-plus'
import { useUserStore } from '../stores/user'

const routes = [
  {
    path: '/scores',
    name: 'Scores',
    component: () => import('../layouts/MainLayout.vue'),
    meta: { requiresAuth: false },
    children: [
      {
        path: '',
        name: 'ScoresPage',
        component: () => import('../views/Scores.vue')
      }
    ]
  },
  {
    path: '/account',
    component: () => import('../layouts/MainLayout.vue'),
    meta: { requiresAuth: true },
    children: [
      {
        path: 'recharge',
        name: 'Recharge',
        component: () => import('../views/Payments.vue')
      },
      {
        path: 'favorites',
        name: 'Favorites',
        component: () => import('../views/Favorites.vue')
      },
      {
        path: 'earnings',
        name: 'Earnings',
        component: () => import('../views/Earnings.vue')
      }
    ]
  },
  {
    path: '/',
    name: 'Home',
    component: () => import('../views/HomePage.vue'),
    meta: { requiresAuth: false }
  },
  {
    path: '/home-tech',
    name: 'HomeTech',
    component: () => import('../views/HomeTech.vue'),
    meta: { requiresAuth: false }
  },
  {
    path: '/login',
    name: 'Login',
    component: () => import('../views/Login.vue'),
    meta: { requiresAuth: false }
  },
  {
    path: '/register',
    name: 'Register',
    component: () => import('../views/Register.vue'),
    meta: { requiresAuth: false }
  },
  {
    path: '/ai',
    component: () => import('../layouts/MainLayout.vue'),
    meta: { requiresAuth: false },
    children: [
      {
        path: '',
        component: () => import('../layouts/AILayout.vue'),
        children: [
          {
            path: 'workspace',
            name: 'AIWorkspace',
            component: () => import('../views/AIWorkspace.vue'),
            meta: { keepAlive: true }
          },
          {
            path: 'extract-pattern',
            name: 'AIExtractPattern',
            component: () => import('../views/ai/ExtractPattern.vue'),
            meta: { keepAlive: true }
          },
          {
            path: 'seamless',
            name: 'AISeamless',
            component: () => import('../views/ai/RestorePosition.vue'),
            meta: { keepAlive: true }
          },
          {
            path: 'vectorize',
            name: 'AIVectorize',
            component: () => import('../views/ai/Vectorization.vue'),
            meta: { keepAlive: true }
          },
          {
            path: 'repaint',
            name: 'AIRepaint',
            component: () => import('../views/ai/Redraw.vue'),
            meta: { keepAlive: true }
          }
        ]
      }
    ]
  },
  {
    path: '/works',
    component: () => import('../layouts/MainLayout.vue'),
    meta: { requiresAuth: false },
    children: [
      {
        path: '',
        name: 'Works',
        component: () => import('../views/works/WorksList.vue')
      },
      {
        path: ':id',
        name: 'WorkDetail',
        component: () => import('../views/works/WorkDetail.vue')
      }
    ]
  },
  {
    path: '/chat',
    component: () => import('../layouts/MainLayout.vue'),
    meta: { requiresAuth: false },
    children: [
      {
        path: '',
        name: 'Chat',
        component: () => import('../views/Chat.vue')
      }
    ]
  },
  {
    path: '/payment/success',
    name: 'PaymentSuccess',
    component: () => import('../views/PaymentSuccess.vue'),
    meta: { requiresAuth: false }
  },
  {
    path: '/payment/failed',
    name: 'PaymentFailed',
    component: () => import('../views/PaymentFailed.vue'),
    meta: { requiresAuth: false }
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
      ElMessage.error('需要管理员权限')
      next({ name: 'Home' })
      return
    }
  }

  next()
})

export default router
