<!--
  登录页面
  作用：用户登录界面
  功能：
  - 密码登录
  - 短信验证码登录
  - 登录表单验证
  - 记住我功能
  - 跳转到注册页面
-->
<template>
  <div class="login-page">
    <!-- 应用毛玻璃背景 -->
    <GlassmorphismBackground />
    
    <!-- 登录表单容器 -->
    <div class="login-container">
      <div class="login-card">
        <!-- 标题区域 -->
        <div class="login-header">
          <h1 class="login-title">欢迎回来</h1>
          <p class="login-subtitle">登录您的账户以继续</p>
        </div>
        
        <!-- 登录方式切换 -->
        <div class="login-type-switch">
          <el-button
            :type="loginType === 'password' ? 'primary' : ''"
            :plain="loginType !== 'password'"
            size="large"
            class="switch-button"
            @click="loginType = 'password'"
          >
            密码登录
          </el-button>
          <el-button
            :type="loginType === 'email' ? 'primary' : ''"
            :plain="loginType !== 'email'"
            size="large"
            class="switch-button"
            @click="loginType = 'email'"
          >
            邮箱验证码登录
          </el-button>
        </div>
        
        <!-- 表单区域 -->
        <el-form
          ref="formRef"
          :model="form"
          :rules="currentRules"
          @submit.prevent="handleLogin"
          class="login-form"
        >
          <!-- 密码登录表单 -->
          <template v-if="loginType === 'password'">
            <el-form-item prop="username">
              <div class="form-label">
                <span class="label-text">用户名/手机号/邮箱</span>
                <span class="required">*</span>
              </div>
              <el-input
                v-model="form.username"
                placeholder="请输入用户名、手机号或邮箱"
                size="large"
                class="custom-input"
                clearable
              >
                <template #prefix>
                  <el-icon class="input-icon"><User /></el-icon>
                </template>
              </el-input>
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

            <!-- 图形验证码（密码登录） -->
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
          </template>
          
          <!-- 邮箱验证码登录表单 -->
          <template v-else>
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
            
            <el-form-item prop="otp_code">
              <div class="form-label">
                <span class="label-text">验证码</span>
                <span class="required">*</span>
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
                    <el-icon class="input-icon"><Lock /></el-icon>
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

            <!-- 图形验证码（仅邮箱验证码登录下显示） -->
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
          </template>
          
          <el-form-item>
            <el-button
              type="primary"
              size="large"
              class="login-button"
              :loading="loading"
              @click="handleLogin"
            >
              <span v-if="!loading">登录</span>
              <span v-else>登录中...</span>
            </el-button>
          </el-form-item>
          
          <div class="login-footer">
            <el-link 
              type="primary" 
              class="register-link"
              @click="$router.push('/register')"
            >
              还没有账号？<span class="link-text">立即注册</span>
            </el-link>
          </div>
        </el-form>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, computed, watch, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useUserStore } from '../stores/user'
import { ElMessage } from 'element-plus'
import { User, Lock, MessageBox } from '@element-plus/icons-vue'
import GlassmorphismBackground from '../components/GlassmorphismBackground.vue'

const router = useRouter()
const route = useRoute()
const userStore = useUserStore()

const formRef = ref()
const loading = ref(false)
const loginType = ref('password') // 'password' 或 'email'
const sendingOtp = ref(false)
const countdown = ref(0)
let countdownTimer = null

const captchaKey = ref('')
const captchaImage = ref('')

const form = reactive({
  username: '',
  password: '',
  email: '',
  otp_code: '',
  captcha_code: ''
})

// 验证邮箱格式
const validateEmail = (rule, value, callback) => {
  if (!value) {
    callback(new Error('请输入邮箱'))
  } else if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(value)) {
    callback(new Error('请输入正确的邮箱格式'))
  } else {
    callback()
  }
}

// 验证验证码
const validateOtpCode = (rule, value, callback) => {
  if (!value) {
    callback(new Error('请输入验证码'))
  } else if (value.length !== 6) {
    callback(new Error('验证码为6位数字'))
  } else {
    callback()
  }
}

// 密码登录规则
const passwordRules = {
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' }
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, message: '密码长度不能少于6位', trigger: 'blur' }
  ],
  captcha_code: [
    { required: false, trigger: 'blur' }
  ]
}

// 邮箱验证码登录规则
const emailRules = {
  email: [
    { required: true, message: '请输入邮箱', trigger: 'blur' },
    { validator: validateEmail, trigger: 'blur' }
  ],
  otp_code: [
    { required: true, message: '请输入验证码', trigger: 'blur' },
    { validator: validateOtpCode, trigger: 'blur' }
  ],
  captcha_code: [
    { required: false, trigger: 'blur' }
  ]
}

// 当前使用的规则
const currentRules = computed(() => {
  return loginType.value === 'password' ? passwordRules : emailRules
})

// 是否可以发送验证码
const canSendOtp = computed(() => {
  if (form.email) {
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/
    return emailRegex.test(form.email)
  }
  return false
})

// 监听登录方式切换，清空表单
watch(loginType, () => {
  if (loginType.value === 'password') {
    form.email = ''
    form.otp_code = ''
    form.captcha_code = ''
    // 切换到密码登录时加载验证码
    refreshCaptcha()
  } else {
    form.username = ''
    form.password = ''
    form.captcha_code = ''
  }
  // 清空表单验证状态
  if (formRef.value) {
    formRef.value.clearValidate()
  }
})

// 发送验证码
const handleSendOtp = async () => {
  if (!canSendOtp.value || countdown.value > 0) return
  
  if (!form.email) {
    ElMessage.warning('请先输入邮箱')
    return
  }
  
  // 先验证邮箱格式
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(form.email)) {
    ElMessage.warning('请输入正确的邮箱格式')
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
  const result = await userStore.fetchCaptcha()
  if (result.success) {
    captchaKey.value = result.captchaKey
    captchaImage.value = result.imageBase64
  } else {
    ElMessage.error(result.message || '获取图片验证码失败')
  }
}

// 处理登录
const handleLogin = async () => {
  if (!formRef.value) return
  
  await formRef.value.validate(async (valid) => {
    if (valid) {
      loading.value = true
      try {
        let result
        if (loginType.value === 'password') {
          // 密码登录
          result = await userStore.login(
            form.username, 
            form.password,
            captchaKey.value || undefined,
            form.captcha_code || undefined
          )
        } else {
          // 邮箱验证码登录
          if (!form.otp_code) {
            ElMessage.warning('请先获取并输入验证码')
            loading.value = false
            return
          }
          const payload = {
            email: form.email,
            otp_code: form.otp_code,
            captcha_key: captchaKey.value || undefined,
            captcha_code: form.captcha_code || undefined
          }
          result = await userStore.emailLogin(payload.email, payload.otp_code, payload.captcha_key, payload.captcha_code)
        }
        
        if (result.success) {
          ElMessage.success('登录成功')
          const redirect = route.query.redirect || '/'
          router.push(redirect)
        } else {
          // 检测是否为验证码错误，如果是则自动刷新验证码
          if (result.errors && result.errors.captcha_code) {
            refreshCaptcha()
            // 清空验证码输入框
            form.captcha_code = ''
          }
          ElMessage.error(result.message || '登录失败')
        }
      } finally {
        loading.value = false
      }
    }
  })
}

// 页面加载时，根据当前登录类型加载验证码
onMounted(() => {
  if (loginType.value === 'password') {
    refreshCaptcha()
  }
})
</script>

<style scoped>
.login-page {
  position: relative;
  min-height: 100vh;
  width: 100vw;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 20px;
  overflow: hidden;
}

.login-container {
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

.login-card {
  background: rgba(255, 255, 255, 0.85);
  backdrop-filter: blur(20px);
  -webkit-backdrop-filter: blur(20px);
  border-radius: 24px;
  border: 1px solid rgba(255, 255, 255, 0.5);
  box-shadow: 
    0 8px 32px rgba(0, 0, 0, 0.1),
    inset 0 1px 0 rgba(255, 255, 255, 0.5);
  padding: 48px 40px;
  transition: all 0.3s ease;
}

.login-card:hover {
  box-shadow: 
    0 12px 48px rgba(0, 0, 0, 0.15),
    inset 0 1px 0 rgba(255, 255, 255, 0.4);
  transform: translateY(-2px);
}

.login-header {
  text-align: center;
  margin-bottom: 40px;
}

.login-title {
  font-size: 32px;
  font-weight: 700;
  color: #000000;
  margin: 0 0 8px 0;
  letter-spacing: -0.5px;
}

.login-subtitle {
  font-size: 15px;
  color: #000000;
  margin: 0;
  font-weight: 400;
  opacity: 0.7;
}

.login-type-switch {
  display: flex;
  gap: 12px;
  margin-bottom: 32px;
  padding: 4px;
  background: rgba(0, 0, 0, 0.05);
  border-radius: 12px;
}

.switch-button {
  flex: 1;
  border-radius: 8px;
  font-size: 14px;
  font-weight: 500;
  transition: all 0.3s ease;
}

.login-form {
  margin-top: 0;
}

.otp-input-group {
  display: flex;
  gap: 12px;
  align-items: flex-start;
}

.otp-input {
  flex: 1;
}

.send-otp-button {
  white-space: nowrap;
  min-width: 120px;
  border-radius: 12px;
  font-size: 14px;
  font-weight: 500;
  transition: all 0.3s ease;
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
  transition: all 0.3s ease;
}

.captcha-image-wrapper:hover {
  background: rgba(0, 0, 0, 0.06);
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

.required {
  color: #ff4757;
  font-size: 14px;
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
  margin-bottom: 24px;
}

:deep(.el-form-item__error) {
  color: #ff4757;
  font-size: 12px;
  margin-top: 6px;
}

.login-button {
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

:deep(.login-button) {
  color: #ffffff;
}

:deep(.login-button span) {
  color: #ffffff;
}

.login-button:hover {
  background: linear-gradient(135deg, #764ba2 0%, #667eea 100%);
  box-shadow: 
    0 6px 20px rgba(102, 126, 234, 0.5),
    0 4px 12px rgba(0, 0, 0, 0.15);
  transform: translateY(-2px);
}

.login-button:active {
  transform: translateY(0);
  box-shadow: 
    0 2px 10px rgba(102, 126, 234, 0.4),
    0 1px 4px rgba(0, 0, 0, 0.1);
}

.login-footer {
  text-align: center;
  margin-top: 24px;
  padding-top: 24px;
  border-top: 1px solid rgba(0, 0, 0, 0.1);
}

.register-link {
  font-size: 14px;
  color: #000000;
  text-decoration: none;
  transition: all 0.3s ease;
  opacity: 0.8;
}

.register-link:hover {
  color: #000000;
  opacity: 1;
}

.link-text {
  color: #2563eb;
  font-weight: 600;
  transition: all 0.3s ease;
}

.register-link:hover .link-text {
  color: #3b82f6;
}

/* 响应式设计 */
@media (max-width: 640px) {
  .login-card {
    padding: 36px 28px;
    border-radius: 20px;
  }
  
  .login-title {
    font-size: 28px;
  }
  
  .login-subtitle {
    font-size: 14px;
  }
}
</style>

