import { defineStore } from 'pinia'
import { ref } from 'vue'

export const useAppStore = defineStore('app', () => {
  // 主题模式: gradient(渐变背景), glass(毛玻璃)
  // 兼容旧值: 如果本地是 light/dark 等无效值，统一切换为 glass
  const savedTheme = localStorage.getItem('themeMode') || 'glass'
  const initialTheme = (savedTheme === 'light' || savedTheme === 'dark') ? 'glass' : savedTheme
  if (initialTheme !== savedTheme) {
    localStorage.setItem('themeMode', initialTheme)
  }
  const themeMode = ref(initialTheme)
  const loading = ref(false)
  
  function setThemeMode(mode) {
    themeMode.value = mode
    localStorage.setItem('themeMode', mode)
    applyTheme(mode)
  }
  
  function applyTheme(mode) {
    const body = document.body
    // 移除所有主题类
    body.classList.remove('theme-gradient', 'theme-glass', 'theme-light')
    // 添加当前主题类
    body.classList.add(`theme-${mode}`)
  }
  
  function setLoading(value) {
    loading.value = value
  }
  
  function init() {
    // 初始化主题
    applyTheme(themeMode.value)
  }
  
  return {
    themeMode,
    loading,
    setThemeMode,
    setLoading,
    init
  }
})

