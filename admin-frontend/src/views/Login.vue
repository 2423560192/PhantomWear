<template>
  <div class="min-h-screen bg-gray-100 flex items-center justify-center">
    <div class="bg-white rounded-lg shadow-lg p-8 w-full max-w-md">
      <div class="text-center mb-8">
        <h1 class="text-2xl font-bold text-gray-800 mb-2">管理后台登录</h1>
        <p class="text-sm text-gray-500">子非鱼AI平台</p>
      </div>
      
      <!-- 登录方式切换 -->
      <el-tabs v-model="loginType" class="mb-6">
        <el-tab-pane label="密码登录" name="password">
          <el-form
            ref="passwordFormRef"
            :model="passwordForm"
            :rules="passwordRules"
            @submit.prevent="handlePasswordLogin"
          >
            <el-form-item prop="username">
              <el-input
                v-model="passwordForm.username"
                placeholder="请输入用户名"
                size="large"
                clearable
              >
                <template #prefix>
                  <el-icon><User /></el-icon>
                </template>
              </el-input>
            </el-form-item>
            
            <el-form-item prop="password">
              <el-input
                v-model="passwordForm.password"
                type="password"
                placeholder="请输入密码"
                size="large"
                show-password
                clearable
              >
                <template #prefix>
                  <el-icon><Lock /></el-icon>
                </template>
              </el-input>
            </el-form-item>
            
            <el-form-item>
              <el-button
                type="primary"
                size="large"
                class="w-full"
                :loading="loading"
                @click="handlePasswordLogin"
              >
                <span v-if="!loading">登录</span>
                <span v-else>登录中...</span>
              </el-button>
            </el-form-item>
          </el-form>
        </el-tab-pane>
        
        <el-tab-pane label="短信登录" name="sms">
          <el-form
            ref="smsFormRef"
            :model="smsForm"
            :rules="smsRules"
            @submit.prevent="handleSMSLogin"
          >
            <el-form-item prop="phone">
              <el-input
                v-model="smsForm.phone"
                placeholder="请输入手机号"
                size="large"
                clearable
                maxlength="11"
              >
                <template #prefix>
                  <el-icon><Phone /></el-icon>
                </template>
              </el-input>
            </el-form-item>
            
            <el-form-item prop="otpCode">
              <div class="flex gap-2">
                <el-input
                  v-model="smsForm.otpCode"
                  placeholder="请输入验证码"
                  size="large"
                  clearable
                  maxlength="6"
                  class="flex-1"
                >
                  <template #prefix>
                    <el-icon><Message /></el-icon>
                  </template>
                </el-input>
                <el-button
                  :disabled="countdown > 0"
                  :loading="sendingOTP"
                  @click="handleSendOTP"
                >
                  {{ countdown > 0 ? `${countdown}秒后重发` : '发送验证码' }}
                </el-button>
              </div>
            </el-form-item>
            
            <el-form-item>
              <el-button
                type="primary"
                size="large"
                class="w-full"
                :loading="loading"
                @click="handleSMSLogin"
              >
                <span v-if="!loading">登录</span>
                <span v-else>登录中...</span>
              </el-button>
            </el-form-item>
          </el-form>
        </el-tab-pane>
      </el-tabs>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onUnmounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useUserStore } from '../stores/user'
import { ElMessage } from 'element-plus'
import { User, Lock, Phone, Message } from '@element-plus/icons-vue'

const router = useRouter()
const route = useRoute()
const userStore = useUserStore()

const loginType = ref('password')
const passwordFormRef = ref(null)
const smsFormRef = ref(null)
const loading = ref(false)
const sendingOTP = ref(false)
const countdown = ref(0)
let countdownTimer = null

const passwordForm = reactive({
  username: '',
  password: ''
})

const smsForm = reactive({
  phone: '',
  otpCode: ''
})

const passwordRules = {
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' }
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, message: '密码长度不能少于6位', trigger: 'blur' }
  ]
}

const validatePhone = (rule, value, callback) => {
  if (!value) {
    callback(new Error('请输入手机号'))
  } else if (!/^1[3-9]\d{9}$/.test(value)) {
    callback(new Error('请输入正确的手机号'))
  } else {
    callback()
  }
}

const smsRules = {
  phone: [
    { required: true, validator: validatePhone, trigger: 'blur' }
  ],
  otpCode: [
    { required: true, message: '请输入验证码', trigger: 'blur' },
    { len: 6, message: '验证码为6位数字', trigger: 'blur' }
  ]
}

const handlePasswordLogin = async () => {
  if (!passwordFormRef.value) return
  
  await passwordFormRef.value.validate(async (valid) => {
    if (!valid) return
    
    loading.value = true
    try {
      const result = await userStore.login(passwordForm.username, passwordForm.password)
      
      if (result.success) {
        // 检查是否为管理员
        if (!userStore.user?.is_staff) {
          ElMessage.error('您没有管理员权限')
          await userStore.logout()
          return
        }
        
        ElMessage.success('登录成功')
        const redirect = route.query.redirect || '/'
        router.push(redirect)
      } else {
        ElMessage.error(result.message || '登录失败')
      }
    } catch (error) {
      ElMessage.error('登录失败，请稍后重试')
    } finally {
      loading.value = false
    }
  })
}

const handleSendOTP = async () => {
  if (!smsFormRef.value) return
  
  // 只验证手机号
  await smsFormRef.value.validateField('phone', async (valid) => {
    if (!valid) return
    
    sendingOTP.value = true
    try {
      const result = await userStore.sendOTP(smsForm.phone)
      if (result.success) {
        ElMessage.success(result.message || '验证码已发送')
        // 开始倒计时
        countdown.value = 60
        if (countdownTimer) {
          clearInterval(countdownTimer)
        }
        countdownTimer = setInterval(() => {
          countdown.value--
          if (countdown.value <= 0) {
            clearInterval(countdownTimer)
            countdownTimer = null
          }
        }, 1000)
      } else {
        ElMessage.error(result.message || '发送失败')
      }
    } catch (error) {
      ElMessage.error('发送验证码失败，请稍后重试')
    } finally {
      sendingOTP.value = false
    }
  })
}

const handleSMSLogin = async () => {
  if (!smsFormRef.value) return
  
  await smsFormRef.value.validate(async (valid) => {
    if (!valid) return
    
    loading.value = true
    try {
      const result = await userStore.smsLogin(smsForm.phone, smsForm.otpCode)
      
      if (result.success) {
        // 检查是否为管理员
        if (!userStore.user?.is_staff) {
          ElMessage.error('您没有管理员权限')
          await userStore.logout()
          return
        }
        
        ElMessage.success('登录成功')
        const redirect = route.query.redirect || '/'
        router.push(redirect)
      } else {
        const errorMsg = typeof result.message === 'object' 
          ? result.message.otp_code?.[0] || result.message.phone?.[0] || '登录失败'
          : result.message || '登录失败'
        ElMessage.error(errorMsg)
      }
    } catch (error) {
      ElMessage.error('登录失败，请稍后重试')
    } finally {
      loading.value = false
    }
  })
}

// 组件卸载时清理定时器
onUnmounted(() => {
  if (countdownTimer) {
    clearInterval(countdownTimer)
    countdownTimer = null
  }
})
</script>

<style scoped>
</style>

