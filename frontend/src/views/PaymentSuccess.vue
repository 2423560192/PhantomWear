<!--
  支付成功页面
  作用：显示支付成功的提示信息
  功能：
  - 支付成功提示
  - 查看积分按钮
  - 前往使用按钮
-->
<template>
  <div class="container mx-auto px-4 py-16 text-center">
    <el-result
      icon="success"
      title="支付成功"
      sub-title="积分将在片刻内到账，如未到账可在“积分中心”查看或稍后刷新。"
    >
      <template #extra>
        <div class="flex justify-center gap-3">
          <el-button type="primary" @click="$router.push('/scores')">查看积分</el-button>
          <el-button @click="$router.push('/ai/extract-basic')">前往使用</el-button>
        </div>
      </template>
    </el-result>
  </div>
</template>

<script setup>
</script>


