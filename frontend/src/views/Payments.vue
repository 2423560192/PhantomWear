<!--
  充值中心页面
  作用：提供积分充值功能
  功能：
  - 充值套餐列表展示
  - 创建支付订单
  - 跳转到支付页面
-->
<template>
  <div class="container mx-auto px-4 py-8">
    <h2 class="text-2xl font-bold mb-6">充值中心</h2>

    <el-row :gutter="16">
      <el-col :xs="24" :sm="12" :md="8" v-for="pkg in packages" :key="pkg.id" class="mb-4">
        <el-card>
          <template #header>
            <div class="flex items-center justify-between">
              <span class="font-semibold">{{ pkg.name }}</span>
              <el-tag type="success">{{ pkg.score }} 积分</el-tag>
            </div>
          </template>
          <div class="flex items-center justify-between">
            <div class="text-xl font-bold text-primary-600">¥ {{ pkg.price }}</div>
            <el-button type="primary" :loading="creatingId === pkg.id" @click="createOrder(pkg.id)">
              立即充值
            </el-button>
          </div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import api from '../api'

const packages = ref([])
const creatingId = ref('')

async function fetchPackages() {
  try {
    const res = await api.get('/payments/packages/')
    if (res.data?.success) {
      packages.value = res.data.data
    } else {
      ElMessage.error(res.data?.message || '获取充值套餐失败')
    }
  } catch (error) {
    ElMessage.error(error?.response?.data?.message || '获取充值套餐失败')
  }
}

async function createOrder(packageId) {
  creatingId.value = packageId
  try {
    const res = await api.post('/payments/create/', { package_id: packageId })
    if (res.data?.success) {
      const url = res.data.data.payment_url
      const amount = res.data.data.amount
      const score = res.data.data.score
      await ElMessageBox.confirm(
        `即将打开支付页面，请完成支付后返回。订单金额 ¥${amount}，可获得 ${score} 积分。`,
        '确认充值',
        {
          confirmButtonText: '继续',
          cancelButtonText: '取消',
          type: 'info'
        }
      )
      window.open(url, '_blank')
    } else {
      ElMessage.error(res.data?.message || '创建订单失败')
    }
  } catch (error) {
    if (error === 'cancel' || error === 'close') return
    ElMessage.error(error?.response?.data?.message || '创建订单失败')
  } finally {
    creatingId.value = ''
  }
}

onMounted(() => {
  fetchPackages()
})
</script>


