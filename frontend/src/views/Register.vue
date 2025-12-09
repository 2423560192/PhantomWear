<!--
  注册页面
  作用：用户注册界面
  功能：
  - 用户注册表单
  - 表单验证
  - 验证码输入
  - 跳转到登录页面
-->
<template>
  <div class="register-page">
    <!-- 应用毛玻璃背景 -->
    <GlassmorphismBackground />
    
    <!-- 注册表单容器 -->
    <div class="register-container">
      <div class="register-card">
        <!-- 标题区域 -->
        <div class="register-header">
          <h1 class="register-title">创建账户</h1>
          <p class="register-subtitle">注册新账户以开始使用</p>
        </div>
        
        <!-- 表单区域 -->
        <el-form
          ref="formRef"
          :model="form"
          :rules="rules"
          @submit.prevent="handleRegister"
          class="register-form"
        >
          <el-form-item prop="username">
            <div class="form-label">
              <span class="label-text">用户名</span>
              <span class="required">*</span>
            </div>
            <el-input
              v-model="form.username"
              placeholder="请输入用户名"
              size="large"
              class="custom-input"
              clearable
            >
              <template #prefix>
                <el-icon class="input-icon"><User /></el-icon>
              </template>
            </el-input>
          </el-form-item>
          
          <!-- 图形验证码 -->
          <el-form-item prop="captcha_code">
            <div class="form-label">
              <span class="label-text">图片验证码</span>
            </div>
            <div class="captcha-group">
              <el-input
                v-model="form.captcha_code"
                placeholder="请输入图片中的字符"
                size="large"
                class="custom-input captcha-input"
                clearable
                maxlength="6"
              >
                <template #prefix>
                  <el-icon class="input-icon"><Lock /></el-icon>
                </template>
              </el-input>
              <div class="captcha-image-wrapper" @click="refreshCaptcha">
                <img
                  v-if="captchaImage"
                  :src="captchaImage"
                  alt="验证码"
                  class="captcha-image"
                />
                <span v-else class="captcha-placeholder">点击获取验证码</span>
              </div>
            </div>
          </el-form-item>
          
          <el-form-item prop="email">
            <div class="form-label">
              <span class="label-text">邮箱</span>
              <span class="required">*</span>
            </div>
            <el-input
              v-model="form.email"
              placeholder="请输入邮箱"
              size="large"
              class="custom-input"
              clearable
            >
              <template #prefix>
                <el-icon class="input-icon"><MessageBox /></el-icon>
              </template>
            </el-input>
          </el-form-item>
          
          <el-form-item prop="phone">
            <div class="form-label">
              <span class="label-text">手机号</span>
              <span class="label-hint">（选填）</span>
            </div>
            <el-input
              v-model="form.phone"
              placeholder="请输入手机号（选填）"
              size="large"
              class="custom-input"
              clearable
            >
              <template #prefix>
                <el-icon class="input-icon"><Iphone /></el-icon>
              </template>
            </el-input>
          </el-form-item>
          
          <el-form-item prop="otp_code">
            <div class="form-label">
              <span class="label-text">验证码</span>
              <span class="required">*</span>
              <span class="label-hint">（邮箱验证码）</span>
            </div>
            <div class="otp-input-group">
              <el-input
                v-model="form.otp_code"
                placeholder="请输入验证码"
                size="large"
                class="custom-input otp-input"
                clearable
                maxlength="6"
              >
                <template #prefix>
                  <el-icon class="input-icon"><MessageBox /></el-icon>
                </template>
              </el-input>
              <el-button
                type="primary"
                size="large"
                class="send-otp-button"
                :disabled="!canSendOtp || countdown > 0"
                :loading="sendingOtp"
                @click="handleSendOtp"
              >
                <span v-if="countdown > 0">{{ countdown }}秒后重发</span>
                <span v-else>获取验证码</span>
              </el-button>
            </div>
          </el-form-item>
          
          <el-form-item prop="password">
            <div class="form-label">
              <span class="label-text">密码</span>
              <span class="required">*</span>
            </div>
            <el-input
              v-model="form.password"
              type="password"
              placeholder="请输入密码"
              size="large"
              class="custom-input"
              show-password
              clearable
            >
              <template #prefix>
                <el-icon class="input-icon"><Lock /></el-icon>
              </template>
            </el-input>
          </el-form-item>
          
          <el-form-item prop="password_confirm">
            <div class="form-label">
              <span class="label-text">确认密码</span>
              <span class="required">*</span>
            </div>
            <el-input
              v-model="form.password_confirm"
              type="password"
              placeholder="请再次输入密码"
              size="large"
              class="custom-input"
              show-password
              clearable
            >
              <template #prefix>
                <el-icon class="input-icon"><Lock /></el-icon>
              </template>
            </el-input>
          </el-form-item>
          
          <el-form-item>
            <el-button
              type="primary"
              size="large"
              class="register-button"
              :loading="loading"
              @click="handleRegister"
            >
              <span v-if="!loading">注册</span>
              <span v-else>注册中...</span>
            </el-button>
          </el-form-item>
          
          <div class="register-footer">
            <el-link 
              type="primary" 
              class="login-link"
              @click="$router.push('/login')"
            >
              已有账号？<span class="link-text">立即登录</span>
            </el-link>
          </div>
        </el-form>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, computed, watch, onBeforeUnmount, onMounted, nextTick } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '../stores/user'
import { ElMessage } from 'element-plus'
import { User, Lock, Iphone, MessageBox } from '@element-plus/icons-vue'
import GlassmorphismBackground from '../components/GlassmorphismBackground.vue'

const router = useRouter()
const userStore = useUserStore()

const formRef = ref()
const loading = ref(false)
const sendingOtp = ref(false)
const countdown = ref(0)
let countdownTimer = null

const captchaKey = ref('')
const captchaImage = ref('')

// 组件销毁时清理定时器
onBeforeUnmount(() => {
  if (countdownTimer) {
    clearInterval(countdownTimer)
    countdownTimer = null
  }
})

const form = reactive({
  username: '',
  phone: '',
  email: '',
  password: '',
  password_confirm: '',
  otp_code: '',
  captcha_code: ''
})

// 验证邮箱格式（必填）
const validateEmail = (rule, value, callback) => {
  if (!value) {
    callback(new Error('请输入邮箱'))
    return
  }
  const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/
  if (!emailRegex.test(value)) {
    callback(new Error('请输入正确的邮箱地址'))
  } else {
    callback()
  }
}

// 验证手机号格式（选填）
const validatePhone = (rule, value, callback) => {
  if (!value) {
    callback()
    return
  }
  const phoneRegex = /^1[3-9]\d{9}$/
  if (!phoneRegex.test(value)) {
    callback(new Error('请输入正确的手机号'))
  } else {
    callback()
  }
}

// 验证验证码（必填，手机号验证码）
const validateOtpCode = (rule, value, callback) => {
  if (!value) {
    callback(new Error('请输入验证码'))
  } else if (value.length !== 6) {
    callback(new Error('验证码为6位数字'))
  } else {
    callback()
  }
}

const validatePasswordConfirm = (rule, value, callback) => {
  if (value !== form.password) {
    callback(new Error('两次密码输入不一致'))
  } else {
    callback()
  }
}

const rules = {
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' }
  ],
  email: [
    { required: true, message: '请输入邮箱', trigger: 'blur' },
    { validator: validateEmail, trigger: 'blur' }
  ],
  phone: [
    { validator: validatePhone, trigger: 'blur' }
  ],
  otp_code: [
    { required: true, message: '请输入验证码', trigger: 'blur' },
    { validator: validateOtpCode, trigger: 'blur' }
  ],
  captcha_code: [
    { required: false, trigger: 'blur' }
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, message: '密码长度不能少于6位', trigger: 'blur' }
  ],
  password_confirm: [
    { required: true, message: '请确认密码', trigger: 'blur' },
    { validator: validatePasswordConfirm, trigger: 'blur' }
  ]
}

// 是否可以发送验证码（邮箱验证码）
const canSendOtp = computed(() => {
  if (form.email) {
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/
    return emailRegex.test(form.email)
  }
  return false
})

// 监听邮箱变化，重新验证验证码字段
watch(() => form.email, () => {
  // 重新验证验证码字段
  if (formRef.value) {
    formRef.value.validateField('otp_code')
  }
})

// 监听手机号变化
watch(() => form.phone, () => {
  if (formRef.value) {
    formRef.value.validateField('phone')
  }
})

// 发送验证码（邮箱验证码）
const handleSendOtp = async () => {
  if (!canSendOtp.value || countdown.value > 0) return
  
  if (!form.email) {
    ElMessage.warning('请先输入邮箱')
    return
  }
  
  const target = form.email
  
  sendingOtp.value = true
  try {
    const result = await userStore.sendOtp(target)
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
  } finally {
    sendingOtp.value = false
  }
}

// 获取 / 刷新图形验证码
const refreshCaptcha = async () => {
  // 确保 store 方法和 fetchCaptcha 存在
  if (!userStore || typeof userStore.fetchCaptcha !== 'function') {
    console.error('userStore.fetchCaptcha 方法不存在')
    ElMessage.error('验证码功能初始化失败，请刷新页面重试')
    return
  }
  
  try {
    const result = await userStore.fetchCaptcha()
    if (result && result.success) {
      captchaKey.value = result.captchaKey
      captchaImage.value = result.imageBase64
    } else {
      ElMessage.error(result?.message || '获取图片验证码失败')
    }
  } catch (error) {
    console.error('获取验证码失败:', error)
    ElMessage.error('获取图片验证码失败')
  }
}

const handleRegister = async () => {
  if (!formRef.value) return
  
  await formRef.value.validate(async (valid) => {
    if (valid) {
      loading.value = true
      try {
        // 验证码必填检查（邮箱必填，验证码也必填）
        if (!form.otp_code) {
          ElMessage.warning('请先获取并输入邮箱验证码')
          loading.value = false
          return
        }
        
        const payload = {
          ...form,
          captcha_key: captchaKey.value || undefined
        }
        const result = await userStore.register(payload)
        if (result.success) {
          ElMessage.success('注册成功')
          router.push('/')
        } else {
          // 处理错误信息
          const errorMsg = result.message || '注册失败'
          
          // 检测是否为验证码错误，如果是则自动刷新验证码
          if (result.errors && result.errors.captcha_code) {
            refreshCaptcha()
            // 清空验证码输入框
            form.captcha_code = ''
          }
          
          if (result.errors) {
            // 如果有详细错误信息，显示第一个错误
            const firstError = Object.values(result.errors)[0]
            if (Array.isArray(firstError) && firstError.length > 0) {
              ElMessage.error(firstError[0])
            } else {
              ElMessage.error(errorMsg)
            }
          } else {
            ElMessage.error(errorMsg)
          }
        }
      } finally {
        loading.value = false
      }
    }
  })
}

// 组件挂载后获取一次图形验证码
onMounted(() => {
  // 使用 nextTick 确保 store 完全初始化
  nextTick(() => {
    refreshCaptcha()
  })
})
</script>

<style scoped>
.register-page {
  position: relative;
  min-height: 100vh;
  width: 100vw;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 20px;
  overflow: hidden;
}

.register-container {
  position: relative;
  z-index: 1;
  width: 100%;
  max-width: 440px;
  animation: fadeInUp 0.6s ease-out;
}

@keyframes fadeInUp {
  from {
    opacity: 0;
    transform: translateY(30px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.register-card {
  background: rgba(255, 255, 255, 0.85);
  backdrop-filter: blur(20px);
  -webkit-backdrop-filter: blur(20px);
  border-radius: 24px;
  border: 1px solid rgba(255, 255, 255, 0.5);
  box-shadow: 
    0 8px 32px rgba(0, 0, 0, 0.1),
    inset 0 1px 0 rgba(255, 255, 255, 0.5);
  padding: 40px 32px;
  transition: all 0.3s ease;
}

.register-card:hover {
  box-shadow: 
    0 12px 48px rgba(0, 0, 0, 0.15),
    inset 0 1px 0 rgba(255, 255, 255, 0.4);
  transform: translateY(-2px);
}

.register-header {
  text-align: center;
  margin-bottom: 24px;
}

.register-title {
  font-size: 32px;
  font-weight: 700;
  color: #000000;
  margin: 0 0 6px 0;
  letter-spacing: -0.5px;
}

.register-subtitle {
  font-size: 15px;
  color: #000000;
  margin: 0;
  font-weight: 400;
  opacity: 0.7;
}

.register-form {
  margin-top: 16px;
}

.form-label {
  display: flex;
  align-items: center;
  gap: 4px;
  margin-bottom: 8px;
}

.label-text {
  font-size: 14px;
  font-weight: 500;
  color: #000000;
}

.label-hint {
  font-size: 12px;
  color: rgba(0, 0, 0, 0.5);
  font-weight: 400;
  margin-left: 4px;
}

.required {
  color: #ff4757;
  font-size: 14px;
}

.otp-input-group {
  display: flex;
  gap: 12px;
  align-items: flex-start;
}

.captcha-group {
  display: flex;
  gap: 12px;
  align-items: center;
}

.captcha-input {
  flex: 1;
}

.captcha-image-wrapper {
  width: 120px;
  height: 40px;
  border-radius: 8px;
  overflow: hidden;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(0, 0, 0, 0.04);
  cursor: pointer;
  user-select: none;
}

.captcha-image {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.captcha-placeholder {
  font-size: 12px;
  color: rgba(0, 0, 0, 0.5);
}

.otp-input {
  flex: 1;
}

.send-otp-button {
  white-space: nowrap;
  min-width: 120px;
  border-radius: 12px;
  font-size: 14px;
  height: 40px;
}

:deep(.custom-input) {
  border-radius: 12px;
  overflow: hidden;
}

:deep(.custom-input .el-input__wrapper) {
  background: rgba(255, 255, 255, 0.9);
  backdrop-filter: blur(10px);
  -webkit-backdrop-filter: blur(10px);
  border: 1px solid rgba(0, 0, 0, 0.1);
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  transition: all 0.3s ease;
}

:deep(.custom-input .el-input__wrapper:hover) {
  background: rgba(255, 255, 255, 1);
  border-color: rgba(0, 0, 0, 0.2);
}

:deep(.custom-input.is-focus .el-input__wrapper) {
  background: rgba(255, 255, 255, 1);
  border-color: rgba(59, 130, 246, 0.6);
  box-shadow: 
    0 0 0 3px rgba(59, 130, 246, 0.1),
    0 4px 12px rgba(0, 0, 0, 0.15);
}

:deep(.custom-input .el-input__inner) {
  color: #000000;
  font-size: 15px;
}

:deep(.custom-input .el-input__inner::placeholder) {
  color: rgba(0, 0, 0, 0.5);
}

.input-icon {
  color: rgba(0, 0, 0, 0.6);
  font-size: 18px;
}

:deep(.custom-input.is-focus .input-icon) {
  color: rgba(59, 130, 246, 0.9);
}

:deep(.el-form-item) {
  margin-bottom: 16px;
}

:deep(.el-form-item__error) {
  color: #ff4757;
  font-size: 12px;
  margin-top: 6px;
}

.register-button {
  width: 100%;
  height: 48px;
  border-radius: 12px;
  font-size: 16px;
  font-weight: 600;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border: none;
  box-shadow: 
    0 4px 15px rgba(102, 126, 234, 0.4),
    0 2px 8px rgba(0, 0, 0, 0.1);
  transition: all 0.3s ease;
  margin-top: 8px;
}

:deep(.register-button) {
  color: #ffffff;
}

:deep(.register-button span) {
  color: #ffffff;
}

.register-button:hover {
  background: linear-gradient(135deg, #764ba2 0%, #667eea 100%);
  box-shadow: 
    0 6px 20px rgba(102, 126, 234, 0.5),
    0 4px 12px rgba(0, 0, 0, 0.15);
  transform: translateY(-2px);
}

.register-button:active {
  transform: translateY(0);
  box-shadow: 
    0 2px 10px rgba(102, 126, 234, 0.4),
    0 1px 4px rgba(0, 0, 0, 0.1);
}

.register-footer {
  text-align: center;
  margin-top: 16px;
  padding-top: 16px;
  border-top: 1px solid rgba(0, 0, 0, 0.1);
}

.login-link {
  font-size: 14px;
  color: #000000;
  text-decoration: none;
  transition: all 0.3s ease;
  opacity: 0.8;
}

.login-link:hover {
  color: #000000;
  opacity: 1;
}

.link-text {
  color: #2563eb;
  font-weight: 600;
  transition: all 0.3s ease;
}

.login-link:hover .link-text {
  color: #3b82f6;
}

/* 响应式设计 */
@media (max-width: 640px) {
  .register-card {
    padding: 32px 24px;
    border-radius: 20px;
  }
  
  .register-title {
    font-size: 28px;
  }
  
  .register-subtitle {
    font-size: 14px;
  }
}
</style>
