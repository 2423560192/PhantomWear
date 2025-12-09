import axios from 'axios'
import { ElMessage } from 'element-plus'

const api = axios.create({
  baseURL: '/api',
  timeout: 60000,
  withCredentials: true
})

// 标记是否正在刷新token，防止并发请求时多次刷新
let isRefreshing = false
// 存储等待token刷新完成的请求
let failedQueue = []

// 处理等待队列中的请求
const processQueue = (error, token = null) => {
  failedQueue.forEach(prom => {
    if (error) {
      prom.reject(error)
    } else {
      prom.resolve(token)
    }
  })
  failedQueue = []
}

// 检查JWT token是否过期
function isTokenExpired(token) {
  if (!token) return true
  
  try {
    // JWT格式：header.payload.signature
    const parts = token.split('.')
    if (parts.length !== 3) return true
    
    // 解析payload（base64解码）
    const payload = JSON.parse(atob(parts[1]))
    
    // 检查是否有exp字段（过期时间戳，单位：秒）
    if (!payload.exp) return true
    
    // 将过期时间戳转换为毫秒并比较
    const expirationTime = payload.exp * 1000
    const currentTime = Date.now()
    
    // 如果当前时间大于过期时间，token已过期
    return currentTime >= expirationTime
  } catch (error) {
    // 解析失败，认为token无效
    return true
  }
}

// 请求拦截器
api.interceptors.request.use(
  config => {
    const token = localStorage.getItem('token')
    
    // 检查是否为认证相关接口（不需要token）
    const isAuthEndpoint = config.url && (
      config.url.includes('/auth/login') ||
      config.url.includes('/auth/register') ||
      config.url.includes('/auth/refresh-token') ||
      config.url.includes('/auth/captcha') ||
      config.url.includes('/auth/send-otp')
    )
    
    if (token && !isAuthEndpoint) {
      // 检查access token是否过期
      if (isTokenExpired(token)) {
        // access token已过期，检查refresh token
        const refreshToken = localStorage.getItem('refreshToken')
        if (!refreshToken || isTokenExpired(refreshToken)) {
          // refresh token也过期或不存在，清除所有token
          localStorage.removeItem('token')
          localStorage.removeItem('refreshToken')
          // 不在这里拒绝请求，让响应拦截器处理401错误，以便统一处理跳转登录
        } else {
          // refresh token未过期，清除过期的access token，让响应拦截器自动刷新
          localStorage.removeItem('token')
        }
      } else {
        // access token有效，设置请求头
        config.headers.Authorization = `Bearer ${token}`
      }
    } else if (token && isAuthEndpoint) {
      // 认证接口，即使有token也设置（如刷新token接口可能需要）
      config.headers.Authorization = `Bearer ${token}`
    }
    
    // AI相关请求不设置超时，允许长时间等待
    if (config.url && config.url.startsWith('/ai/')) {
      delete config.timeout // 删除超时设置，允许无限制等待
    }
    
    return config
  },
  error => {
    return Promise.reject(error)
  }
)

// 响应拦截器
api.interceptors.response.use(
  response => {
    return response
  },
  async error => {
    const originalRequest = error.config
    
    if (error.response) {
      const { status, data } = error.response
      
      // 401错误且不是刷新token的请求，尝试自动刷新
      if (status === 401 && !originalRequest._retry && !originalRequest.url.includes('/auth/refresh-token/')) {
        if (isRefreshing) {
          // 如果正在刷新，将请求加入队列
          return new Promise((resolve, reject) => {
            failedQueue.push({ resolve, reject })
          }).then(token => {
            originalRequest.headers.Authorization = `Bearer ${token}`
            return api(originalRequest)
          }).catch(err => {
            return Promise.reject(err)
          })
        }
        
        originalRequest._retry = true
        isRefreshing = true
        
        const refreshToken = localStorage.getItem('refreshToken')
        if (!refreshToken) {
          // 没有refresh token，直接跳转登录
          processQueue(new Error('没有refresh token'))
          localStorage.removeItem('token')
          localStorage.removeItem('refreshToken')
          window.location.href = '/login'
          return Promise.reject(error)
        }
        
        try {
          // 尝试刷新token
          const response = await axios.post('/api/auth/refresh-token/', {
            refresh: refreshToken
          }, {
            withCredentials: true
          })
          
          if (response.data.success) {
            const newAccessToken = response.data.data.access
            const newRefreshToken = response.data.data.refresh
            localStorage.setItem('token', newAccessToken)
            localStorage.setItem('refreshToken', newRefreshToken)
            
            // 更新请求头
            originalRequest.headers.Authorization = `Bearer ${newAccessToken}`
            
            // 处理等待队列
            processQueue(null, newAccessToken)
            isRefreshing = false
            
            // 重试原始请求
            return api(originalRequest)
          } else {
            throw new Error('刷新token失败')
          }
        } catch (refreshError) {
          // 刷新失败，清除token并跳转登录
          processQueue(refreshError)
          isRefreshing = false
          localStorage.removeItem('token')
          localStorage.removeItem('refreshToken')
          ElMessage.error('登录已过期，请重新登录')
          window.location.href = '/login'
          return Promise.reject(refreshError)
        }
      } else if (status === 401) {
        // 刷新token也失败，跳转登录
        localStorage.removeItem('token')
        localStorage.removeItem('refreshToken')
        ElMessage.error('登录已过期，请重新登录')
        window.location.href = '/login'
      } else if (status === 403) {
        ElMessage.error(data.message || '无权限访问')
      } else if (status === 429) {
        ElMessage.error('请求过于频繁，请稍后再试')
      } else {
        ElMessage.error(data.message || '请求失败')
      }
    } else {
      ElMessage.error('网络错误，请检查网络连接')
    }
    return Promise.reject(error)
  }
)

export default api

