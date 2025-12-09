<!--
  提示词设置组件
  作用：提供统一的提示词配置界面，包括风格选择、比例选择、提示词输入
  功能：
  - 风格选择下拉框
  - 输出比例选择下拉框
  - 提示词文本输入框
  - 支持v-model双向绑定
  - 可配置显示/隐藏各个选项
-->
<template>
  <div class="prompt-settings">
    <h3 v-if="showTitle" class="text-sm font-medium mb-2 text-black">提示词设置</h3>
    
    <div v-if="showStyleSelect && styles" class="mb-2">
      <el-select
        :model-value="selectedStyle"
        :placeholder="stylePlaceholder || '请选择风格'"
        size="default"
        class="w-full"
        @change="handleStyleChange"
      >
        <el-option
          v-for="(prompt, style) in styles"
          :key="style"
          :label="style"
          :value="style"
        />
      </el-select>
    </div>
    
    <div v-if="showRatioSelect && ratios" class="mb-2">
      <el-select
        :model-value="selectedRatio"
        :placeholder="ratioPlaceholder || '请选择输出比例'"
        size="default"
        class="w-full"
        @change="handleRatioChange"
      >
        <el-option
          v-for="ratio in ratios"
          :key="ratio"
          :label="ratio"
          :value="ratio"
        />
      </el-select>
    </div>
    
    <el-input
      :model-value="prompt"
      type="textarea"
      :rows="3"
      :placeholder="promptPlaceholder"
      resize="none"
      class="prompt-input"
      @update:model-value="handlePromptChange"
    />
  </div>
</template>

<script setup>
const props = defineProps({
  prompt: {
    type: String,
    required: true
  },
  selectedStyle: {
    type: String,
    default: ''
  },
  selectedRatio: {
    type: String,
    default: ''
  },
  styles: {
    type: Object,
    default: null
  },
  ratios: {
    type: Array,
    default: null
  },
  showStyleSelect: {
    type: Boolean,
    default: true
  },
  showRatioSelect: {
    type: Boolean,
    default: true
  },
  stylePlaceholder: {
    type: String,
    default: '请选择风格'
  },
  ratioPlaceholder: {
    type: String,
    default: '请选择输出比例'
  },
  promptPlaceholder: {
    type: String,
    default: '请输入提示词'
  },
  textareaRows: {
    type: Number,
    default: 4
  },
  showTitle: {
    type: Boolean,
    default: true
  }
})

const emit = defineEmits(['update:prompt', 'update:selectedStyle', 'update:selectedRatio', 'style-change', 'ratio-change'])

const handleStyleChange = (style) => {
  emit('update:selectedStyle', style)
  emit('style-change', style)
}

const handleRatioChange = (ratio) => {
  emit('update:selectedRatio', ratio)
  emit('ratio-change', ratio)
}

const handlePromptChange = (value) => {
  emit('update:prompt', value)
}
</script>

<style scoped>
.prompt-settings {
  width: 100%;
}

.prompt-input {
  width: 100%;
}
</style>

