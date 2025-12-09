import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import api from '../api'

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

export const useUserStore = defineStore('user', () => {
  const user = ref(null)
  const token = ref(localStorage.getItem('token') || '')
  const refreshToken = ref(localStorage.getItem('refreshToken') || '')
  
  const isAuthenticated = computed(() => !!token.value && !!user.value && !isTokenExpired(token.value))
  
  // 保存token到localStorage
  function saveTokens(accessToken, refreshTokenValue) {
    token.value = accessToken
    refreshToken.value = refreshTokenValue
    localStorage.setItem('token', accessToken)
    localStorage.setItem('refreshToken', refreshTokenValue)
    api.defaults.headers.common['Authorization'] = `Bearer ${accessToken}`
  }
  
  // 清除token
  function clearTokens() {
    token.value = ''
    refreshToken.value = ''
    localStorage.removeItem('token')
    localStorage.removeItem('refreshToken')
    delete api.defaults.headers.common['Authorization']
  }
  
  // 检查并清理过期的token
  function checkAndClearExpiredTokens() {
    // 检查access token是否过期
    if (token.value && isTokenExpired(token.value)) {
      // access token已过期，检查refresh token是否也过期
      if (!refreshToken.value || isTokenExpired(refreshToken.value)) {
        // 两个token都过期，清除
        clearTokens()
        user.value = null
        return false
      } else {
        // refresh token未过期，可以尝试刷新（但这里不自动刷新，让API拦截器处理）
        // 只清除access token
        token.value = ''
        localStorage.removeItem('token')
        delete api.defaults.headers.common['Authorization']
      }
    }
    return true
  }
  
  // 刷新token
  async function refreshAccessToken() {
    if (!refreshToken.value) {
      return { success: false, message: '没有refresh token' }
    }
    
    try {
      const response = await api.post('/auth/refresh-token/', {
        refresh: refreshToken.value
      })
      if (response.data.success) {
        const newAccessToken = response.data.data.access
        const newRefreshToken = response.data.data.refresh
        saveTokens(newAccessToken, newRefreshToken)
        return { success: true, token: newAccessToken }
      }
      return { success: false, message: response.data.message || '刷新token失败' }
    } catch (error) {
      clearTokens()
      return { 
        success: false, 
        message: error.response?.data?.message || '刷新token失败' 
      }
    }
  }
  
  async function login(username, password, captchaKey, captchaCode) {
    try {
      const payload = {
        username,
        password,
      }
      if (captchaKey && captchaCode) {
        payload.captcha_key = captchaKey
        payload.captcha_code = captchaCode
      }
      const response = await api.post('/auth/login/', payload)
      if (response.data.success) {
        const accessToken = response.data.data.tokens.access
        const refreshTokenValue = response.data.data.tokens.refresh
        saveTokens(accessToken, refreshTokenValue)
        user.value = response.data.data.user
        return { success: true }
      }
      return { 
        success: false, 
        message: response.data.message,
        errors: response.data.errors
      }
    } catch (error) {
      return { 
        success: false, 
        message: error.response?.data?.message || '登录失败',
        errors: error.response?.data?.errors
      }
    }
  }
  
  async function register(data) {
    try {
      const response = await api.post('/auth/register/', data)
      if (response.data.success) {
        const accessToken = response.data.data.tokens.access
        const refreshTokenValue = response.data.data.tokens.refresh
        saveTokens(accessToken, refreshTokenValue)
        user.value = response.data.data.user
        return { success: true }
      }
      return { 
        success: false, 
        message: response.data.message,
        errors: response.data.errors
      }
    } catch (error) {
      return { 
        success: false, 
        message: error.response?.data?.message || '注册失败',
        errors: error.response?.data?.errors
      }
    }
  }

  async function fetchCaptcha() {
    try {
      const response = await api.get('/auth/captcha/')
      if (response.data?.success && response.data.data) {
        return {
          success: true,
          captchaKey: response.data.data.captcha_key,
          imageBase64: response.data.data.image_base64
        }
      }
      return { success: false, message: response.data?.message || '获取验证码失败' }
    } catch (error) {
      console.error('获取验证码错误:', error)
      // 如果是 404 错误，提示检查后端服务器
      if (error.response?.status === 404) {
        return {
          success: false,
          message: '验证码接口未找到，请确认后端服务器是否在运行（端口 8000）'
        }
      }
      // 如果是网络错误，提示检查连接
      if (error.code === 'ERR_NETWORK' || error.message?.includes('Network Error')) {
        return {
          success: false,
          message: '无法连接到后端服务器，请确认后端服务是否运行在 http://localhost:8000'
        }
      }
      return {
        success: false,
        message: error.response?.data?.message || error.message || '获取验证码失败'
      }
    }
  }
  
  async function logout() {
    try {
      await api.post('/auth/logout/', { refresh: refreshToken.value })
    } catch (error) {
      console.error('Logout error:', error)
    } finally {
      user.value = null
      clearTokens()
    }
  }
  
  async function fetchUserInfo() {
    try {
      const response = await api.get('/auth/user-info/')
      if (response.data.success) {
        user.value = response.data.data
        return { success: true }
      }
      return { success: false }
    } catch (error) {
      return { success: false }
    }
  }

  async function refreshScore() {
    if (!isAuthenticated.value) {
      return { success: false }
    }

    try {
      const response = await api.get('/scores/summary/')
      if (response.data?.success) {
        const currentScore = response.data.data?.current_score
        if (currentScore !== undefined) {
          if (!user.value) {
            user.value = {}
          }
          user.value.count = currentScore
        }
        return { success: true, score: currentScore }
      }
      return { success: false }
    } catch (error) {
      console.error('刷新积分失败', error)
      return { success: false, message: error.message }
    }
  }
  
  async function sendOtp(target) {
    try {
      const response = await api.post('/auth/send-otp/', { target })
      if (response.data.success) {
        return { success: true, message: response.data.message || '验证码已发送' }
      }
      return { success: false, message: response.data.message || '发送失败' }
    } catch (error) {
      return { 
        success: false, 
        message: error.response?.data?.message || error.response?.data?.errors?.target?.[0] || '发送失败' 
      }
    }
  }
  
  async function emailLogin(email, otpCode, captchaKey, captchaCode) {
    try {
      const payload = {
        email,
        otp_code: otpCode,
      }
      if (captchaKey && captchaCode) {
        payload.captcha_key = captchaKey
        payload.captcha_code = captchaCode
      }
      const response = await api.post('/auth/email-login/', payload)
      if (response.data.success) {
        const accessToken = response.data.data.tokens.access
        const refreshTokenValue = response.data.data.tokens.refresh
        saveTokens(accessToken, refreshTokenValue)
        user.value = response.data.data.user
        return { success: true }
      }
      return { 
        success: false, 
        message: response.data.message,
        errors: response.data.errors
      }
    } catch (error) {
      return { 
        success: false, 
        message: error.response?.data?.message || error.response?.data?.errors?.otp_code?.[0] || error.response?.data?.errors?.email?.[0] || '登录失败',
        errors: error.response?.data?.errors
      }
    }
  }
  
  // 初始化时检查token是否过期
  if (token.value || refreshToken.value) {
    const isValid = checkAndClearExpiredTokens()
    if (isValid && token.value && !isTokenExpired(token.value)) {
      // token有效，设置请求头并获取用户信息
      api.defaults.headers.common['Authorization'] = `Bearer ${token.value}`
      fetchUserInfo()
    }
  }
  
  return {
    user,
    token,
    refreshToken,
    isAuthenticated,
    login,
    register,
    logout,
    fetchUserInfo,
    sendOtp,
    emailLogin,
    fetchCaptcha,
    refreshAccessToken,
    refreshScore
  }
})

