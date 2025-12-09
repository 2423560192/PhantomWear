<!--
  支付失败页面
  作用：显示支付未完成的提示信息
  功能：
  - 支付失败提示
  - 返回积分中心
  - 查看积分按钮
-->
<template>
  <div class="container mx-auto px-4 py-16 text-center">
    <el-result
      icon="error"
      title="支付未完成"
      sub-title="如果已完成支付但仍显示失败，请稍后在“积分中心”确认或联系支持。"
    >
      <template #extra>
        <div class="flex justify-center gap-3">
          <el-button type="primary" @click="$router.push('/scores')">返回积分中心</el-button>
          <el-button @click="$router.push('/scores')">查看积分</el-button>
        </div>
      </template>
    </el-result>
  </div>
</template>

<script setup>
</script>


