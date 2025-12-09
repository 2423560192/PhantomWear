<!--
  AI功能标题组件
  作用：统一展示AI功能页面的标题、描述、消耗积分等信息
  功能：
  - 显示功能标题和描述
  - 显示消耗积分标签
  - 支持提示信息（tooltip）
  - 支持两种样式变体（default 和 purple）
-->
<template>
  <div class="feature-header glass-card">
    <div class="header-content">
      <div class="flex items-center gap-4">
        <div class="icon-wrapper">
          <slot name="icon">
            <el-icon v-if="icon" :size="22" class="feature-icon"><component :is="icon" /></el-icon>
          </slot>
        </div>
        <div class="header-text">
          <h1 class="text-xl font-bold" :class="titleClass">{{ title }}</h1>
          <p class="text-xs mt-0.5" :class="descriptionClass">{{ description }}</p>
        </div>
      </div>
      <div class="header-actions">
        <el-tag 
          v-if="costTag" 
          size="small" 
          effect="plain" 
          :class="costTagClass"
        >
          {{ costTag }}
        </el-tag>
        <el-tooltip v-if="tooltip" :content="tooltip" placement="top">
          <el-icon class="cursor-help ml-2" :class="tooltipIconClass" :size="18">
            <QuestionFilled />
          </el-icon>
        </el-tooltip>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { QuestionFilled } from '@element-plus/icons-vue'

const props = defineProps({
  title: {
    type: String,
    required: true
  },
  description: {
    type: String,
    required: true
  },
  icon: {
    type: [String, Object],
    default: null
  },
  costTag: {
    type: String,
    default: ''
  },
  tooltip: {
    type: String,
    default: ''
  },
  variant: {
    type: String,
    default: 'default', // 'default' | 'purple'
    validator: (value) => ['default', 'purple'].includes(value)
  }
})

const titleClass = computed(() => {
  return props.variant === 'purple' 
    ? 'text-white'
    : 'text-white'
})

const descriptionClass = computed(() => {
  return props.variant === 'purple'
    ? 'text-white opacity-80'
    : 'text-white opacity-80'
})

const costTagClass = computed(() => {
  if (props.variant === 'purple') {
    return 'text-xs py-0.5 px-2 bg-white/20 border-white/30 text-black cost-tag-rounded'
  }
  return 'text-xs py-0.5 px-2 bg-gray-100 dark:bg-gray-800 text-black border-gray-300 dark:border-gray-600 cost-tag-rounded'
})


const tooltipIconClass = computed(() => {
  return props.variant === 'purple'
    ? ''
    : 'text-gray-500 dark:text-gray-400'
})
</script>

<style scoped>
.feature-header {
  position: relative;
  overflow: hidden;
  padding: 16px 20px;
  background: linear-gradient(135deg, rgba(255, 255, 255, 0.25) 0%, rgba(255, 255, 255, 0.15) 100%);
  backdrop-filter: blur(20px);
  -webkit-backdrop-filter: blur(20px);
  border: 1px solid rgba(255, 255, 255, 0.3);
  border-radius: 16px;
  box-shadow: 
    0 8px 32px rgba(0, 0, 0, 0.1),
    0 2px 8px rgba(0, 0, 0, 0.05),
    inset 0 1px 0 rgba(255, 255, 255, 0.4);
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
}

.feature-header::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 2px;
  background: linear-gradient(90deg, 
    rgba(99, 102, 241, 0.8) 0%, 
    rgba(168, 85, 247, 0.8) 50%, 
    rgba(236, 72, 153, 0.8) 100%);
  opacity: 0.6;
}

.feature-header:hover {
  transform: translateY(-2px);
  box-shadow: 
    0 12px 40px rgba(0, 0, 0, 0.15),
    0 4px 12px rgba(0, 0, 0, 0.08),
    inset 0 1px 0 rgba(255, 255, 255, 0.5);
}

.header-content {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
}

.icon-wrapper {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 44px;
  height: 44px;
  border-radius: 12px;
  background: linear-gradient(135deg, rgba(99, 102, 241, 0.2) 0%, rgba(168, 85, 247, 0.2) 100%);
  backdrop-filter: blur(10px);
  border: 1px solid rgba(255, 255, 255, 0.3);
  box-shadow: 
    0 4px 12px rgba(99, 102, 241, 0.2),
    inset 0 1px 0 rgba(255, 255, 255, 0.3);
  transition: all 0.3s ease;
}

.feature-header:hover .icon-wrapper {
  transform: scale(1.05) rotate(5deg);
  box-shadow: 
    0 6px 16px rgba(99, 102, 241, 0.3),
    inset 0 1px 0 rgba(255, 255, 255, 0.4);
}

.feature-icon {
  color: #4876ff;
  filter: drop-shadow(0 2px 4px rgba(72, 118, 255, 0.3));
}

.header-text {
  flex: 1;
}

.header-actions {
  display: flex;
  align-items: center;
  gap: 8px;
}

.titleClass {
  background: linear-gradient(135deg, #1e293b 0%, #475569 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.descriptionClass {
  color: #64748b;
}

.costTagClass {
  background: rgba(72, 118, 255, 0.15);
  border: 1px solid rgba(72, 118, 255, 0.3);
  color: #4876ff;
  font-weight: 600;
  padding: 6px 12px;
  border-radius: 8px;
  backdrop-filter: blur(10px);
  box-shadow: 0 2px 8px rgba(72, 118, 255, 0.15);
}

.cost-tag-rounded {
  border-radius: 9999px !important;
}

.cost-tag-rounded :deep(*) {
  border-radius: 9999px !important;
}

.tooltipIconClass {
  color: #94a3b8;
  transition: all 0.2s ease;
}

.tooltipIconClass:hover {
  color: #4876ff;
  transform: scale(1.1);
}
</style>

