<!--
  表情选择器组件
  功能：
  - 显示常用表情列表
  - 显示用户收藏的表情
  - 支持添加表情到收藏
  - 支持删除收藏的表情
-->
<template>
  <div class="emoji-picker-container" ref="pickerContainerRef">
    <!-- 触发按钮 -->
    <el-button
      text
      class="emoji-trigger-btn"
      @click="togglePicker"
      :disabled="disabled"
    >
      <el-icon class="emoji-icon"><ChatDotRound /></el-icon>
      <span>表情</span>
    </el-button>

    <!-- 表情选择面板 -->
    <transition name="picker-fade">
      <div v-if="showPicker" class="emoji-picker-panel">
        <div class="picker-header">
          <div class="picker-tabs">
            <div
              class="tab-item"
              :class="{ active: activeTab === 'common' }"
              @click="activeTab = 'common'"
            >
              常用
            </div>
            <div
              class="tab-item"
              :class="{ active: activeTab === 'saved' }"
              @click="activeTab = 'saved'"
            >
              收藏
            </div>
          </div>
        </div>

        <div class="picker-content">
          <!-- 常用表情 -->
          <div v-if="activeTab === 'common'" class="emoji-list common-emojis">
            <div
              v-for="(group, groupName) in commonEmojis"
              :key="groupName"
              class="emoji-group"
            >
              <div class="group-title">{{ groupName }}</div>
              <div class="group-emojis">
                <div
                  v-for="emoji in group"
                  :key="emoji"
                  class="emoji-item"
                  @click="selectEmoji(emoji)"
                  @mouseenter="showTooltip = emoji"
                  @mouseleave="showTooltip = null"
                >
                  <span class="emoji-char">{{ emoji }}</span>
                  <div v-if="showTooltip === emoji" class="emoji-tooltip">
                    {{ emoji }}
                    <el-icon
                      v-if="!isEmojiSaved(emoji)"
                      class="save-icon"
                      @click.stop="saveEmoji(emoji)"
                    >
                      <Star />
                    </el-icon>
                    <el-icon
                      v-else
                      class="saved-icon"
                      @click.stop="removeEmoji(emoji)"
                    >
                      <StarFilled />
                    </el-icon>
                  </div>
                </div>
              </div>
            </div>
          </div>

          <!-- 收藏表情 -->
          <div v-if="activeTab === 'saved'" class="emoji-list saved-emojis">
            <el-empty
              v-if="savedEmojis.length === 0 && !loadingSaved"
              description="暂无收藏表情"
              :image-size="80"
            />
            <div v-else class="saved-emojis-grid">
              <div
                v-for="item in savedEmojis"
                :key="item.id"
                class="emoji-item saved-item"
                @click="selectEmoji(item.emoji)"
                @mouseenter="showTooltip = item.emoji"
                @mouseleave="showTooltip = null"
              >
                <span class="emoji-char">{{ item.emoji }}</span>
                <div v-if="showTooltip === item.emoji" class="emoji-tooltip">
                  {{ item.emoji }}
                  <el-icon
                    class="delete-icon"
                    @click.stop="removeEmojiById(item.id)"
                  >
                    <Delete />
                  </el-icon>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </transition>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onBeforeUnmount, watch } from 'vue'
import { ElMessage } from 'element-plus'
import { ChatDotRound, Star, StarFilled, Delete } from '@element-plus/icons-vue'
import api from '../api'

const props = defineProps({
  disabled: {
    type: Boolean,
    default: false
  }
})

const emit = defineEmits(['select'])

const showPicker = ref(false)
const activeTab = ref('common')
const showTooltip = ref(null)
const savedEmojis = ref([])
const loadingSaved = ref(false)
const pickerContainerRef = ref(null)

// 常用表情分组
const commonEmojis = {
  '表情': ['😀', '😃', '😄', '😁', '😆', '😅', '🤣', '😂', '🙂', '🙃', '😉', '😊', '😇', '🥰', '😍', '🤩', '😘', '😗', '😚', '😙'],
  '手势': ['👋', '🤚', '🖐', '✋', '🖖', '👌', '🤏', '✌️', '🤞', '🤟', '🤘', '🤙', '👈', '👉', '👆', '🖕', '👇', '☝️', '👍', '👎'],
  '心形': ['❤️', '🧡', '💛', '💚', '💙', '💜', '🖤', '🤍', '🤎', '💔', '❣️', '💕', '💞', '💓', '💗', '💖', '💘', '💝', '💟'],
  '符号': ['✅', '❌', '⭐', '🌟', '💫', '✨', '💥', '💯', '🔥', '💢', '💤', '💨', '👁️', '👀', '🧠', '👄', '💋'],
  '动物': ['🐶', '🐱', '🐭', '🐹', '🐰', '🦊', '🐻', '🐼', '🐨', '🐯', '🦁', '🐮', '🐷', '🐸', '🐵', '🐔', '🐧', '🐦'],
  '食物': ['🍎', '🍊', '🍋', '🍌', '🍉', '🍇', '🍓', '🍈', '🍒', '🍑', '🥭', '🍍', '🥥', '🥝', '🍅', '🍆', '🥑', '🥦'],
}

// 检查表情是否已收藏
const isEmojiSaved = (emoji) => {
  return savedEmojis.value.some(item => item.emoji === emoji)
}

// 获取收藏表情
const fetchSavedEmojis = async () => {
  loadingSaved.value = true
  try {
    const res = await api.get('/chat/emojis/')
    if (res.data?.success) {
      savedEmojis.value = res.data.data || []
    }
  } catch (error) {
    console.error('获取收藏表情失败', error)
  } finally {
    loadingSaved.value = false
  }
}

// 保存表情
const saveEmoji = async (emoji) => {
  try {
    const res = await api.post('/chat/emojis/create/', { emoji })
    if (res.data?.success) {
      ElMessage.success('表情已收藏')
      await fetchSavedEmojis()
    }
  } catch (error) {
    ElMessage.error(error?.response?.data?.message || '收藏失败')
  }
}

// 删除表情（通过表情字符）
const removeEmoji = async (emoji) => {
  const item = savedEmojis.value.find(e => e.emoji === emoji)
  if (item) {
    await removeEmojiById(item.id)
  }
}

// 删除表情（通过ID）
const removeEmojiById = async (id) => {
  try {
    const res = await api.delete(`/chat/emojis/${id}/delete/`)
    if (res.data?.success) {
      ElMessage.success('表情已取消收藏')
      await fetchSavedEmojis()
    }
  } catch (error) {
    ElMessage.error(error?.response?.data?.message || '删除失败')
  }
}

// 选择表情
const selectEmoji = (emoji) => {
  emit('select', emoji)
  showPicker.value = false
}

// 切换选择器
const togglePicker = () => {
  showPicker.value = !showPicker.value
  if (showPicker.value && activeTab.value === 'saved') {
    fetchSavedEmojis()
  }
}

// 关闭选择器
const closePicker = () => {
  showPicker.value = false
}

// 监听标签切换
watch(activeTab, (newTab) => {
  if (newTab === 'saved' && showPicker.value) {
    fetchSavedEmojis()
  }
})

// 点击外部关闭
const handleClickOutside = (event) => {
  if (pickerContainerRef.value && !pickerContainerRef.value.contains(event.target)) {
    showPicker.value = false
  }
}

onMounted(() => {
  // 如果默认显示收藏标签，加载收藏表情
  if (activeTab.value === 'saved') {
    fetchSavedEmojis()
  }
  // 监听全局点击事件
  document.addEventListener('click', handleClickOutside)
})

onBeforeUnmount(() => {
  // 移除事件监听
  document.removeEventListener('click', handleClickOutside)
})
</script>

<style scoped>
.emoji-picker-container {
  position: relative;
  display: inline-block;
}

.emoji-trigger-btn {
  display: inline-flex;
  align-items: center;
  gap: 0.25rem;
  color: #667eea;
  font-size: 0.875rem;
  padding: 0.5rem;
  transition: all 0.3s ease;
}

.emoji-trigger-btn:hover:not(:disabled) {
  background: rgba(102, 126, 234, 0.1);
  border-radius: 6px;
}

.emoji-icon {
  font-size: 1.1rem;
}

.emoji-picker-panel {
  position: absolute;
  bottom: calc(100% + 8px);
  left: 0;
  width: 340px;
  max-height: 400px;
  background: white;
  border-radius: 12px;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.15);
  border: 1px solid rgba(0, 0, 0, 0.1);
  z-index: 1000;
  overflow: hidden;
  display: flex;
  flex-direction: column;
}

.picker-fade-enter-active,
.picker-fade-leave-active {
  transition: opacity 0.2s ease, transform 0.2s ease;
}

.picker-fade-enter-from,
.picker-fade-leave-to {
  opacity: 0;
  transform: translateY(10px);
}

.picker-header {
  padding: 0.75rem;
  border-bottom: 1px solid rgba(0, 0, 0, 0.1);
  background: rgba(102, 126, 234, 0.05);
}

.picker-tabs {
  display: flex;
  gap: 0.5rem;
}

.tab-item {
  padding: 0.5rem 1rem;
  border-radius: 6px;
  cursor: pointer;
  font-size: 0.875rem;
  font-weight: 500;
  color: #666;
  transition: all 0.3s ease;
}

.tab-item:hover {
  background: rgba(102, 126, 234, 0.1);
  color: #667eea;
}

.tab-item.active {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
}

.picker-content {
  flex: 1;
  overflow-y: auto;
  padding: 0.75rem;
  max-height: 320px;
}

.emoji-list {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.emoji-group {
  margin-bottom: 1rem;
}

.group-title {
  font-size: 0.75rem;
  font-weight: 600;
  color: #999;
  margin-bottom: 0.5rem;
  text-transform: uppercase;
}

.group-emojis {
  display: grid;
  grid-template-columns: repeat(8, 1fr);
  gap: 0.25rem;
}

.saved-emojis-grid {
  display: grid;
  grid-template-columns: repeat(8, 1fr);
  gap: 0.5rem;
}

.emoji-item {
  position: relative;
  width: 36px;
  height: 36px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.2s ease;
  background: rgba(102, 126, 234, 0.05);
}

.emoji-item:hover {
  background: rgba(102, 126, 234, 0.15);
  transform: scale(1.1);
}

.emoji-char {
  font-size: 1.5rem;
  line-height: 1;
  user-select: none;
}

.emoji-tooltip {
  position: absolute;
  bottom: calc(100% + 8px);
  left: 50%;
  transform: translateX(-50%);
  padding: 0.5rem 0.75rem;
  background: rgba(0, 0, 0, 0.8);
  color: white;
  border-radius: 6px;
  font-size: 0.875rem;
  white-space: nowrap;
  display: flex;
  align-items: center;
  gap: 0.5rem;
  z-index: 1001;
}

.emoji-tooltip::after {
  content: '';
  position: absolute;
  top: 100%;
  left: 50%;
  transform: translateX(-50%);
  border: 5px solid transparent;
  border-top-color: rgba(0, 0, 0, 0.8);
}

.save-icon,
.saved-icon,
.delete-icon {
  font-size: 0.875rem;
  cursor: pointer;
  transition: color 0.2s ease;
}

.save-icon:hover {
  color: #fbbf24;
}

.saved-icon {
  color: #fbbf24;
}

.delete-icon:hover {
  color: #ef4444;
}

/* 滚动条美化 */
.picker-content::-webkit-scrollbar {
  width: 6px;
}

.picker-content::-webkit-scrollbar-track {
  background: transparent;
}

.picker-content::-webkit-scrollbar-thumb {
  background: rgba(102, 126, 234, 0.3);
  border-radius: 3px;
}

.picker-content::-webkit-scrollbar-thumb:hover {
  background: rgba(102, 126, 234, 0.5);
}

</style>
