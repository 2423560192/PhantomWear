import { createApp } from 'vue'
import { createPinia } from 'pinia'
import ElementPlus from 'element-plus'
import 'element-plus/dist/index.css'
import * as ElementPlusIconsVue from '@element-plus/icons-vue'
import zhCn from 'element-plus/dist/locale/zh-cn.mjs'
import './style.css'
import App from './App.vue'
import router from './router'
import { initAntiCrawl } from './utils/antiCrawl'

// 在创建应用前先初始化主题（仅保留 gradient / glass 两种）
let savedTheme = localStorage.getItem('themeMode') || 'glass'
// 如果之前保存的是 light / dark 等旧值，统一重置为 glass
if (savedTheme === 'light' || savedTheme === 'dark') {
  savedTheme = 'glass'
  localStorage.setItem('themeMode', savedTheme)
}
document.body.classList.add(`theme-${savedTheme}`)

// 尽早初始化反爬措施（在应用创建之前）
initAntiCrawl()

const app = createApp(App)
const pinia = createPinia()

// 注册所有图标
for (const [key, component] of Object.entries(ElementPlusIconsVue)) {
  app.component(key, component)
}

app.use(pinia)
app.use(router)
app.use(ElementPlus, {
  locale: zhCn,
})

app.mount('#app')

