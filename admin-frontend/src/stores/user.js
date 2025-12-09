import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import api from '../api'

export const useUserStore = defineStore('user', () => {
  const user = ref(null)
  const token = ref(localStorage.getItem('token') || '')
  
  const isAuthenticated = computed(() => !!token.value && !!user.value)
  
  async function login(username, password) {
    try {
      const response = await api.post('/auth/login/', { username, password })
      if (response.data.success) {
        token.value = response.data.data.tokens.access
        user.value = response.data.data.user
        localStorage.setItem('token', token.value)
        api.defaults.headers.common['Authorization'] = `Bearer ${token.value}`
        return { success: true }
      }
      return { success: false, message: response.data.message }
    } catch (error) {
      return { success: false, message: error.response?.data?.message || '登录失败' }
    }
  }
  
  async function smsLogin(phone, otpCode) {
    try {
      const response = await api.post('/auth/sms-login/', { phone, otp_code: otpCode })
      if (response.data.success) {
        token.value = response.data.data.tokens.access
        user.value = response.data.data.user
        localStorage.setItem('token', token.value)
        api.defaults.headers.common['Authorization'] = `Bearer ${token.value}`
        return { success: true }
      }
      return { success: false, message: response.data.message }
    } catch (error) {
      return { success: false, message: error.response?.data?.errors || error.response?.data?.message || '登录失败' }
    }
  }
  
  async function sendOTP(target) {
    try {
      const response = await api.post('/auth/send-otp/', { target })
      if (response.data.success) {
        return { success: true, message: response.data.message || '验证码已发送' }
      }
      return { success: false, message: response.data.message || '发送失败' }
    } catch (error) {
      return { success: false, message: error.response?.data?.message || error.response?.data?.errors?.target?.[0] || '发送失败' }
    }
  }
  
  async function logout() {
    try {
      await api.post('/auth/logout/')
    } catch (error) {
      console.error('Logout error:', error)
    } finally {
      token.value = ''
      user.value = null
      localStorage.removeItem('token')
      delete api.defaults.headers.common['Authorization']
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
  
  // 初始化时如果有token，获取用户信息
  if (token.value) {
    api.defaults.headers.common['Authorization'] = `Bearer ${token.value}`
    fetchUserInfo()
  }
  
  return {
    user,
    token,
    isAuthenticated,
    login,
    smsLogin,
    sendOTP,
    logout,
    fetchUserInfo
  }
})

