<template>
  <div class="main-layout relative">
    <!-- 全屏背景图片 - 带呼吸动画 -->
    <img 
      src="/static/background.jpg" 
      alt="全屏背景" 
      class="fullscreen-bg"
    >
    
    <!-- 头部导航：圆角玻璃拟态，悬浮效果 -->
    <div class="sticky top-0 z-50 relative">
      <div class="px-4 relative">
        <div class="glass-effect nav-glass elevated-card soft-transition border border-white/10 rounded-2xl transform transition-all duration-300 hover:shadow-xl -mx-4 relative">
          <div class="w-full mx-auto px-8">
            <div class="flex items-center justify-between h-16">
              <div class="flex items-center space-x-8">
                <router-link to="/" class="logo-link hover:scale-105 transition-transform duration-300 ml-1">
                  <img src="/static/logo-zfy.png" alt="子非鱼AI" class="logo-image">
                </router-link>
                <MainNavigation />
              </div>
              <div class="flex items-center space-x-4">
                <!-- 系统通知图标 + 下拉面板 -->
                <div class="relative">
                  <el-button
                    class="soft-transition notice-icon-btn"
                    text
                    circle
                    @click="toggleNoticePanel"
                  >
                    <el-badge :is-dot="noticeList.length > 0" class="notice-badge-wrapper">
                      <el-icon><Bell /></el-icon>
                    </el-badge>
                  </el-button>

                  <!-- 系统通知下拉面板 -->
                  <transition name="fade">
                    <div
                      v-if="showNoticePanel"
                      class="notice-panel"
                    >
                      <div class="notice-panel-header">
                        <span class="notice-panel-title">系统通知</span>
                        <el-button text size="small" @click="showNoticePanel = false">关闭</el-button>
                      </div>
                      <div class="notice-panel-body" v-loading="noticeLoading">
                        <div
                          v-if="!noticeLoading && noticeList.length === 0"
                          class="notice-empty"
                        >
                          暂无系统通知
                        </div>
                        <div
                          v-for="item in noticeList"
                          :key="item.id"
                          class="notice-item-row"
                        >
                          <div class="notice-row-header">
                            <span class="notice-level" :class="`notice-level-${item.level}`">
                              {{ item.title }}
                            </span>
                            <span v-if="item.is_pinned" class="notice-tag-top">置顶</span>
                            <span class="notice-time">{{ formatNoticeTime(item.created_at) }}</span>
                          </div>
                          <div class="notice-row-content" v-if="item.content">{{ item.content }}</div>
                        </div>
                      </div>
                    </div>
                  </transition>
                </div>
                <!-- 联系客服按钮（登录前后都显示） -->
                <el-button
                  class="soft-transition top-nav-btn"
                  text
                  @click="showSupportDialog = true"
                  round
                >
                  <span class="flex items-center gap-1">
                    <el-icon><ChatDotRound /></el-icon>
                    联系客服
                  </span>
                </el-button>
                <template v-if="userStore.isAuthenticated">
                  <span 
                    class="hidden sm:flex items-center top-nav-score px-3 py-1.5 rounded-full bg-white/60 dark:bg-white/10 text-slate-700 dark:text-gray-200 border border-white/20 shadow-sm cursor-pointer hover:bg-white/80 dark:hover:bg-white/20 transition-all duration-200"
                    @click="handleShowScoreDialog"
                    title="查看积分详情"
                  >
                    <el-icon class="mr-1"><Coin /></el-icon>
                    积分 {{ userStore.user?.count || 0 }}
                  </span>
                  <el-button class="soft-transition pulse-on-hover top-nav-btn" type="primary" round @click="handleRecharge">
                    <el-icon class="mr-1"><Plus /></el-icon>
                    充值
                  </el-button>
                  <el-dropdown trigger="click">
                    <span class="cursor-pointer inline-flex items-center gap-2 top-nav-user hover:opacity-80 transition-opacity duration-200">
                      <span class="inline-flex items-center justify-center w-9 h-9 rounded-full bg-gradient-to-br from-primary-500/80 to-indigo-500/80 text-white shadow-md">
                        {{ userStore.user?.username?.slice(0,1)?.toUpperCase() }}
                      </span>
                      <span class="hidden sm:block text-slate-700 dark:text-gray-100 font-medium">
                        {{ userStore.user?.username }}
                      </span>
                      <el-icon class="transition-transform duration-200 transform group-hover:rotate-180"><arrow-down /></el-icon>
                    </span>
                    <template #dropdown>
                      <el-dropdown-menu class="user-dropdown">
                        <el-dropdown-item @click="goScores">
                          <span class="flex items-center gap-2">
                            <el-icon><Wallet /></el-icon>
                            积分中心
                          </span>
                        </el-dropdown-item>
                        <el-dropdown-item @click="goMyWorks">
                          <span class="flex items-center gap-2">
                            <el-icon><Collection /></el-icon>
                            我的作品
                          </span>
                        </el-dropdown-item>
                        <el-dropdown-item @click="goFavorites">
                          <span class="flex items-center gap-2">
                            <el-icon><Star /></el-icon>
                            我的收藏
                          </span>
                        </el-dropdown-item>
                        <el-dropdown-item @click="goEarnings">
                          <span class="flex items-center gap-2">
                            <el-icon><Money /></el-icon>
                            创作者收益
                          </span>
                        </el-dropdown-item>
                        <el-dropdown-item divided @click="handleLogout">
                          <span class="flex items-center gap-2 text-red-500">
                            <el-icon><SwitchButton /></el-icon>
                            退出登录
                          </span>
                        </el-dropdown-item>
                      </el-dropdown-menu>
                    </template>
                  </el-dropdown>
                  <ThemeSwitcher class="ml-8" />
                </template>
                <template v-else>
                  <el-button class="soft-transition" @click="$router.push('/login')" round>
                    <span class="flex items-center gap-1">
                      <el-icon><User /></el-icon>
                      登录
                    </span>
                  </el-button>
                  <el-button class="soft-transition pulse-on-hover" type="primary" @click="$router.push('/register')" round>
                    <span class="flex items-center gap-1">
                      <el-icon><UserFilled /></el-icon>
                      注册
                    </span>
                  </el-button>
                  <ThemeSwitcher class="ml-8" />
                </template>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 主要内容 -->
    <div class="px-4 py-8 relative z-10 flex-1 overflow-hidden">
      <div class="mx-auto h-full">
          <div class="page-transition h-full overflow-hidden">
            <router-view v-slot="{ Component }">
              <transition name="fade" mode="out-in">
                <component :is="Component" />
              </transition>
            </router-view>
          </div>
      </div>
    </div>

    <!-- 积分使用详情弹窗 -->
    <el-dialog
      v-model="showScoreDialog"
      title="积分使用详情"
      width="85%"
      :close-on-click-modal="false"
      class="score-detail-dialog"
      @opened="fetchScoreData"
    >
      <div v-loading="scoreLoading">
        <!-- 积分概览 -->
        <div class="score-summary-section mb-6">
          <h3 class="text-lg font-semibold mb-4 text-gray-800 dark:text-gray-200">积分概览</h3>
          <div class="grid grid-cols-2 md:grid-cols-4 gap-4">
            <div class="summary-card summary-primary">
              <div class="summary-icon">💰</div>
              <div class="summary-content">
                <div class="summary-label">当前积分</div>
                <div class="summary-value">{{ scoreSummary.current_score.toLocaleString() }}</div>
              </div>
            </div>
            
            <div class="summary-card summary-success">
              <div class="summary-icon">📈</div>
              <div class="summary-content">
                <div class="summary-label">累计获得</div>
                <div class="summary-value">{{ scoreSummary.total_added.toLocaleString() }}</div>
              </div>
            </div>
            
            <div class="summary-card summary-warning">
              <div class="summary-icon">📉</div>
              <div class="summary-content">
                <div class="summary-label">累计消耗</div>
                <div class="summary-value">{{ scoreSummary.total_deducted.toLocaleString() }}</div>
              </div>
            </div>
            
            <div class="summary-card summary-info">
              <div class="summary-icon">📊</div>
              <div class="summary-content">
                <div class="summary-label">今日净变动</div>
                <div class="summary-value" :class="(scoreSummary.today_added - scoreSummary.today_deducted) >= 0 ? 'positive' : 'negative'">
                  {{ (scoreSummary.today_added - scoreSummary.today_deducted) >= 0 ? '+' : '' }}{{ (scoreSummary.today_added - scoreSummary.today_deducted).toLocaleString() }}
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- 积分历史记录 -->
        <div class="score-history-section">
          <div class="flex justify-between items-center mb-4">
            <h3 class="text-lg font-semibold text-gray-800 dark:text-gray-200">积分明细</h3>
            <div class="flex gap-2">
              <el-select v-model="scoreFilters.feature" placeholder="功能类型" clearable style="width: 150px" size="small">
                <el-option v-for="opt in featureOptions" :key="opt.value" :label="opt.label" :value="opt.value" />
              </el-select>
              <el-date-picker
                v-model="scoreDateRange"
                type="daterange"
                range-separator="至"
                start-placeholder="开始日期"
                end-placeholder="结束日期"
                value-format="YYYY-MM-DD"
                style="width: 240px"
                size="small"
              />
              <el-button type="primary" size="small" @click="fetchScoreHistory">
                <el-icon><Search /></el-icon>
                查询
              </el-button>
            </div>
          </div>

          <div class="history-table-wrapper">
            <el-table 
              :data="scoreRecords" 
              v-loading="historyLoading" 
              stripe 
              class="history-table" 
              :show-header="true"
              max-height="400"
              :default-sort="{prop: 'ts', order: 'descending'}"
            >
              <el-table-column prop="ts" label="时间" width="200" align="left">
                <template #default="{ row }">
                  <div class="time-cell">
                    {{ formatDate(row.ts) }}
                  </div>
                </template>
              </el-table-column>
              <el-table-column prop="feature" label="功能类型" min-width="160" align="left">
                <template #default="{ row }">
                  <el-tag :type="getFeatureTagType(row.feature)" size="small" class="feature-tag">
                    {{ getFeatureLabel(row.feature) }}
                  </el-tag>
                </template>
              </el-table-column>
              <el-table-column prop="delta" label="变动" width="140" align="center">
                <template #default="{ row }">
                  <span class="delta-value" :class="row.delta >= 0 ? 'positive' : 'negative'">
                    {{ row.delta >= 0 ? '+' : '' }}{{ row.delta }}
                  </span>
                </template>
              </el-table-column>
              <el-table-column prop="before_score" label="变动前" width="130" align="center">
                <template #default="{ row }">
                  <span class="score-cell">{{ row.before_score?.toLocaleString() || '-' }}</span>
                </template>
              </el-table-column>
              <el-table-column prop="after_score" label="变动后" width="130" align="center">
                <template #default="{ row }">
                  <span class="score-cell score-after">{{ row.after_score?.toLocaleString() || '-' }}</span>
                </template>
              </el-table-column>
            </el-table>
          </div>

          <div class="pagination-wrapper mt-4 flex justify-end">
            <el-pagination
              background
              layout="prev, pager, next, sizes, total"
              :total="scoreTotal"
              :page-size="scorePageSize"
              :current-page="scorePage"
              @current-change="handleScorePageChange"
              @size-change="handleScoreSizeChange"
              :page-sizes="[10, 20, 50]"
            />
          </div>
        </div>
      </div>

      <template #footer>
        <div class="dialog-footer">
          <el-button @click="showScoreDialog = false">关闭</el-button>
          <el-button type="primary" @click="handleRecharge">去充值</el-button>
        </div>
      </template>
    </el-dialog>

    <!-- 联系客服弹窗 -->
    <el-dialog
      v-model="showSupportDialog"
      title="联系客服"
      width="360px"
      :close-on-click-modal="true"
      class="support-dialog"
    >
      <div class="support-dialog-body">
        <p class="support-tip">扫码添加微信客服，获取使用帮助与问题反馈</p>
        <el-image
          src="/static/s_v.png"
          fit="contain"
          class="support-qrcode"
        />
        <p class="support-caption">请使用微信扫描上方二维码联系客服</p>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, onBeforeUnmount } from 'vue'
import { useUserStore } from '../stores/user'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { useAppStore } from '../stores/app'
import MainNavigation from '../components/MainNavigation.vue'
import ThemeSwitcher from '../components/ThemeSwitcher.vue'
import api from '../api'
import { SCORE_UPDATED_EVENT } from '../utils/scoreSync'
import {
  Coin,
  Plus,
  Wallet,
  Collection,
  Star,
  Money,
  Setting,
  SwitchButton,
  User,
  UserFilled,
  ArrowDown,
  Search,
  ChatDotRound,
  Bell
} from '@element-plus/icons-vue'

const userStore = useUserStore()
const router = useRouter()
const appStore = useAppStore()

const handleGlobalScoreUpdate = () => {
  if (!userStore.isAuthenticated || typeof window === 'undefined') {
    return
  }
  userStore.refreshScore?.()
}

onMounted(() => {
  if (typeof window === 'undefined') return
  window.addEventListener(SCORE_UPDATED_EVENT, handleGlobalScoreUpdate)
})

onBeforeUnmount(() => {
  if (typeof window === 'undefined') return
  window.removeEventListener(SCORE_UPDATED_EVENT, handleGlobalScoreUpdate)
})

// 积分详情弹窗相关
const showScoreDialog = ref(false)
const scoreLoading = ref(false)
const historyLoading = ref(false)

const scoreSummary = reactive({
  current_score: 0,
  total_added: 0,
  total_deducted: 0,
  today_added: 0,
  today_deducted: 0
})

const scoreRecords = ref([])
const scoreTotal = ref(0)
const scorePage = ref(1)
const scorePageSize = ref(20)
const scoreFilters = reactive({
  feature: ''
})
const scoreDateRange = ref([])

const featureOptions = [
  { value: 'RECHARGE', label: '账户充值' },
  { value: 'EXTRACT', label: '普通版提取' },
  { value: 'PREMIUM_EXTRACT', label: '进阶版提取' },
  { value: 'WORKFLOW_EXTRACT', label: '增强版提取' },
  { value: 'ADVANCED_EXTRACT', label: '进阶版Pro提取' },
  { value: 'MULTI_MODAL_EXTRACT', label: '多模态提取' },
  { value: 'WORKFLOW_SEAMLESS', label: 'AI接回位' },
  { value: 'VECTORIZE', label: 'AI矢量化' },
  { value: 'REPAINT', label: 'AI重绘' },
  { value: 'REFUND', label: '积分退款' },
  { value: 'BONUS', label: '积分奖励' },
  { value: 'MANUAL_ADD', label: '手动添加' },
  { value: 'DB_EDIT', label: '数据库调整' },
  { value: 'PURCHASE', label: '作品购买' },
  { value: 'EARNINGS', label: '作品收益' }
]

// 联系客服弹窗
const showSupportDialog = ref(false)

// 系统通知下拉
const showNoticePanel = ref(false)
const noticeLoading = ref(false)
const noticeList = ref([])

const toggleNoticePanel = () => {
  showNoticePanel.value = !showNoticePanel.value
  if (showNoticePanel.value && noticeList.value.length === 0 && !noticeLoading.value) {
    fetchNotices()
  }
}

const getNoticeLevelLabel = (level) => {
  switch (level) {
    case 'warning':
      return '活动通知'
    case 'important':
      return '功能更新'
    default:
      return '系统通知'
  }
}

const formatNoticeTime = (value) => {
  if (!value) return ''
  try {
    const date = new Date(value)
    if (isNaN(date.getTime())) return value
    const month = String(date.getMonth() + 1).padStart(2, '0')
    const day = String(date.getDate()).padStart(2, '0')
    const hour = String(date.getHours()).padStart(2, '0')
    const minute = String(date.getMinutes()).padStart(2, '0')
    return `${month}/${day} ${hour}:${minute}`
  } catch {
    return value
  }
}

const fetchNotices = async () => {
  noticeLoading.value = true
  try {
    const res = await api.get('/notifications/list/', { params: { limit: 20 } })
    const data = res.data?.data || res.data || []
    noticeList.value = Array.isArray(data) ? data : []
  } catch (error) {
    console.error('获取系统通知失败:', error)
  } finally {
    noticeLoading.value = false
  }
}

// 显示积分详情弹窗
function handleShowScoreDialog() {
  if (!userStore.isAuthenticated) {
    ElMessage.warning('请先登录')
    router.push('/login')
    return
  }
  showScoreDialog.value = true
}

// 获取积分数据
async function fetchScoreData() {
  if (!userStore.isAuthenticated) {
    ElMessage.warning('请先登录')
    showScoreDialog.value = false
    return
  }

  scoreLoading.value = true
  try {
    await Promise.all([fetchScoreSummary(), fetchScoreHistory()])
  } catch (error) {
    console.error('获取积分数据失败', error)
  } finally {
    scoreLoading.value = false
  }
}

// 获取积分概览
async function fetchScoreSummary() {
  try {
    const res = await api.get('/scores/summary/')
    if (res.data?.success) {
      Object.assign(scoreSummary, res.data.data || {})
    }
  } catch (error) {
    console.error('获取积分摘要失败', error)
    ElMessage.error('获取积分概览失败')
  }
}

// 获取积分历史
async function fetchScoreHistory() {
  historyLoading.value = true
  try {
    const params = {
      page: scorePage.value,
      page_size: scorePageSize.value
    }
    if (scoreFilters.feature) params.feature = scoreFilters.feature
    if (scoreDateRange.value?.length === 2) {
      params.start_date = scoreDateRange.value[0]
      params.end_date = scoreDateRange.value[1]
    }
    const res = await api.get('/scores/history/', { params })
    if (res.data?.success) {
      scoreRecords.value = res.data.data.records || []
      scoreTotal.value = res.data.data.total || 0
    }
  } catch (error) {
    console.error('获取积分历史失败', error)
    ElMessage.error('获取积分历史失败')
  } finally {
    historyLoading.value = false
  }
}

// 分页处理
function handleScorePageChange(newPage) {
  scorePage.value = newPage
  fetchScoreHistory()
}

function handleScoreSizeChange(newSize) {
  scorePageSize.value = newSize
  scorePage.value = 1
  fetchScoreHistory()
}

// 辅助函数
function formatDate(date) {
  if (!date) return ''
  try {
    const dateObj = date instanceof Date ? date : new Date(date)
    if (isNaN(dateObj.getTime())) return date || ''
    return dateObj.toLocaleString('zh-CN', {
      year: 'numeric',
      month: '2-digit',
      day: '2-digit',
      hour: '2-digit',
      minute: '2-digit',
      second: '2-digit'
    })
  } catch {
    return date || ''
  }
}

function formatExtra(extra) {
  if (!extra) return ''
  try {
    if (typeof extra === 'string') return extra
    return JSON.stringify(extra)
  } catch {
    return ''
  }
}

function getFeatureLabel(feature) {
  if (feature === 'COMPREHENSIVE_EXTRACT') {
    // 兼容旧综合版编码
    return '多模态提取'
  }
  const option = featureOptions.find(opt => opt.value === feature)
  return option ? option.label : feature
}

function getFeatureTagType(feature) {
  const typeMap = {
    RECHARGE: 'success',
    EARNINGS: 'success',
    BONUS: 'success',
    REFUND: 'success',
    EXTRACT: 'info',
    PREMIUM_EXTRACT: 'info',
    WORKFLOW_EXTRACT: 'warning',
    WORKFLOW_SEAMLESS: 'warning',
    VECTORIZE: 'warning',
    REPAINT: 'warning',
    MULTI_MODAL_EXTRACT: 'warning',
    COMPREHENSIVE_EXTRACT: 'warning',
    PURCHASE: 'danger',
    MANUAL_ADD: '',
    DB_EDIT: ''
  }
  return typeMap[feature] || ''
}

const handleRecharge = () => {
  router.push('/scores')
}

const goScores = () => {
  router.push('/scores')
}

const goMyWorks = () => {
  router.push('/works?tab=mine')
}

const goFavorites = () => {
  router.push('/account/favorites')
}

const goEarnings = () => {
  router.push('/account/earnings')
}

const handleLogout = async () => {
  try {
    await userStore.logout()
    ElMessage.success('退出登录成功')
    router.push('/login')
  } catch (error) {
    ElMessage.error('退出登录失败，请重试')
  }
}
</script>

<style scoped>
.main-layout {
  height: 100vh;
  overflow: hidden;
  display: flex;
  flex-direction: column;
}
.glass-effect {
  background: var(--bg-card);
  backdrop-filter: blur(20px);
  -webkit-backdrop-filter: blur(20px);
  border: 1px solid var(--border-color) !important;
  box-shadow: 0 8px 32px var(--shadow-color);
  position: relative;
  z-index: 1;
}

/* 全屏背景图片样式 */
.fullscreen-bg {
  position: fixed;
  top: 0;
  left: 0;
  width: 100vw;
  height: 100vh;
  object-fit: cover;
  z-index: -1;
  animation: breathe-bg 6s ease-in-out infinite;
}

.nav-link {
  padding: 8px 16px;
  border-radius: 12px;
  font-size: 14px;
  font-weight: 500;
  color: var(--text-primary);
  transition: all 0.3s ease;
  position: relative;
  overflow: hidden;
}

.nav-link:hover {
  background: var(--btn-secondary-bg);
  transform: translateY(-2px);
  box-shadow: 0 4px 12px var(--shadow-color);
}

.nav-link.router-link-active {
  background: var(--btn-primary-bg);
  color: white;
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.4);
}

.nav-link.router-link-active::after {
  content: '';
  position: absolute;
  bottom: 0;
  left: 0;
  width: 100%;
  height: 3px;
  background: white;
  transform: scaleX(0.7);
  opacity: 0.7;
  border-radius: 3px;
}

/* 积分显示 */
.hidden.sm\:flex {
  /* background: var(--btn-secondary-bg) !important; */
  color: var(--text-primary) !important;
  border-color: var(--border-color) !important;
  transition: all 0.3s ease;
}

.hidden.sm\:flex:hover {
  transform: translateY(-1px);
  box-shadow: 0 4px 12px var(--shadow-color);
}

/* 顶部右侧按钮/文字统一字号和高度 */
.top-nav-btn {
  padding: 6px 20px !important;
  border-radius: 999px !important;
  height: 34px;
  display: inline-flex;
  align-items: center;
}

.top-nav-btn :deep(span) {
  font-size: 18px;
}

.top-nav-btn :deep(.el-icon) {
  font-size: 18px;
}

.top-nav-score {
  font-size: 18px;
  height: 34px;
  display: inline-flex;
  align-items: center;
}

.top-nav-user {
  font-size: 18px;
  height: 34px;
  display: inline-flex;
  align-items: center;
}

/* Logo 图片样式 */
.logo-link {
  display: flex;
  align-items: center;
  text-decoration: none;
}

.logo-image {
  height: 52px;
  width: auto;
  object-fit: contain;
}

/* 用户下拉菜单 */
:deep(.user-dropdown) {
  min-width: 160px;
  padding: 8px;
  border-radius: 12px;
}

:deep(.user-dropdown .el-dropdown-menu__item) {
  padding: 10px 16px;
  border-radius: 8px;
  margin-bottom: 2px;
  transition: all 0.2s ease;
}

:deep(.user-dropdown .el-dropdown-menu__item:hover) {
  background: var(--btn-secondary-bg);
  transform: translateX(2px);
}

/* 页面过渡动画 */
.page-transition {
  height: 100%;
  overflow: hidden;
}

.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.3s ease, transform 0.3s ease;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
  transform: translateY(10px);
}

/* 按钮脉冲效果 */
.pulse-on-hover {
  position: relative;
  overflow: hidden;
}

.pulse-on-hover::after {
  content: '';
  position: absolute;
  top: 50%;
  left: 50%;
  width: 120%;
  height: 120%;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.3);
  transform: translate(-50%, -50%) scale(0);
  opacity: 0;
  z-index: -1;
  transition: transform 0.5s, opacity 0.5s;
}

.pulse-on-hover:hover::after {
  transform: translate(-50%, -50%) scale(1);
  opacity: 0;
  animation: pulse-animation 1.5s infinite;
}

@keyframes pulse-animation {
  0% {
    transform: translate(-50%, -50%) scale(0.8);
    opacity: 0.8;
  }
  100% {
    transform: translate(-50%, -50%) scale(1.5);
    opacity: 0;
  }
}

/* 积分详情弹窗样式 */
:deep(.score-detail-dialog) {
  border-radius: 16px;
}

:deep(.score-detail-dialog .el-dialog__header) {
  padding: 20px 24px;
  border-bottom: 1px solid var(--border-color, rgba(0, 0, 0, 0.1));
}

:deep(.score-detail-dialog .el-dialog__body) {
  padding: 24px;
}

/* 积分详情弹窗关闭按钮 - 移除背景色 */
:deep(.score-detail-dialog .el-dialog__headerbtn) {
  background: transparent !important;
  border: none !important;
}

:deep(.score-detail-dialog .el-dialog__headerbtn:hover) {
  background: transparent !important;
}

:deep(.score-detail-dialog .el-dialog__close) {
  color: var(--text-primary);
}

:deep(.score-detail-dialog .el-dialog__headerbtn:hover .el-dialog__close) {
  color: var(--text-primary);
}

/* 积分概览卡片 */
.summary-card {
  border-radius: 12px;
  padding: 16px;
  display: flex;
  align-items: center;
  gap: 12px;
  transition: all 0.3s ease;
  border-left: 4px solid;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
  position: relative;
  overflow: hidden;
}

.summary-card::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  opacity: 0.1;
  background: radial-gradient(circle at top right, rgba(255, 255, 255, 0.3), transparent 70%);
  pointer-events: none;
}

.summary-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.15);
}

.summary-primary {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-left-color: #5a67d8;
  color: #ffffff;
}

.summary-primary .summary-label {
  color: rgba(255, 255, 255, 0.9);
}

.summary-primary .summary-value {
  color: #ffffff;
}

.summary-success {
  background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
  border-left-color: #10b981;
  color: #ffffff;
}

.summary-success .summary-label {
  color: rgba(255, 255, 255, 0.9);
}

.summary-success .summary-value {
  color: #ffffff;
}

.summary-warning {
  background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
  border-left-color: #f56565;
  color: #ffffff;
}

.summary-warning .summary-label {
  color: rgba(255, 255, 255, 0.9);
}

.summary-warning .summary-value {
  color: #ffffff;
}

.summary-info {
  background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
  border-left-color: #3b82f6;
  color: #ffffff;
}

.summary-info .summary-label {
  color: rgba(255, 255, 255, 0.9);
}

.summary-info .summary-value {
  color: #ffffff;
}

.summary-info .summary-value.positive {
  color: #10b981;
}

.summary-info .summary-value.negative {
  color: #fbbf24;
}

.summary-icon {
  font-size: 2rem;
  line-height: 1;
  position: relative;
  z-index: 1;
}

.summary-content {
  flex: 1;
  position: relative;
  z-index: 1;
}

.summary-label {
  font-size: 0.75rem;
  color: rgba(255, 255, 255, 0.9);
  margin-bottom: 4px;
}

.summary-value {
  font-size: 1.25rem;
  font-weight: 700;
  color: #ffffff;
}

/* 顶部系统通知下拉 */
.notice-icon-btn {
  padding: 4px;
}

.notice-badge-wrapper {
  display: inline-flex;
  align-items: center;
  justify-content: center;
}

.notice-icon-btn :deep(.el-icon) {
  font-size: 22px;
}

.notice-panel {
  position: absolute;
  top: calc(100% + 8px);
  left: 50%;
  transform: translateX(-50%);
  width: 320px;
  max-height: 360px;
  background: rgba(255, 255, 255, 0.96);
  border-radius: 16px;
  box-shadow: 0 18px 40px rgba(15, 23, 42, 0.35);
  border: 1px solid rgba(148, 163, 184, 0.4);
  z-index: 60;
  overflow: hidden;
}

.notice-panel-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 10px 14px;
  border-bottom: 1px solid rgba(226, 232, 240, 0.9);
}

.notice-panel-title {
  font-size: 14px;
  font-weight: 600;
  color: #111827;
}

.notice-panel-body {
  max-height: 310px;
  overflow-y: auto;
  padding: 8px 6px 10px 10px;
}

.notice-empty {
  padding: 24px 0;
  text-align: center;
  font-size: 13px;
  color: #9ca3af;
}

.notice-item-row {
  padding: 8px 10px;
  border-radius: 10px;
  margin-bottom: 6px;
  transition: background 0.2s ease;
}

.notice-item-row:hover {
  background: rgba(243, 244, 246, 0.9);
}

.notice-row-header {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 11px;
  margin-bottom: 2px;
}

.notice-level {
  padding: 2px 8px;
  border-radius: 6px;
  font-size: 12px;
  font-weight: 500;
  max-width: 200px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  display: inline-block;
}

.notice-level-info {
  background: rgba(59, 130, 246, 0.12);
  color: #1d4ed8;
}

.notice-level-warning {
  background: rgba(234, 179, 8, 0.12);
  color: #a16207;
}

.notice-level-important {
  background: rgba(239, 68, 68, 0.12);
  color: #b91c1c;
}

.notice-tag-top {
  padding: 1px 6px;
  border-radius: 999px;
  background: rgba(147, 51, 234, 0.15);
  color: #6d28d9;
}

.notice-time {
  margin-left: auto;
  color: #9ca3af;
}

.notice-row-title {
  font-size: 13px;
  font-weight: 600;
  color: #111827;
  margin-top: 4px;
  margin-bottom: 2px;
  line-height: 1.4;
}

.notice-row-content {
  font-size: 12px;
  color: #6b7280;
  line-height: 1.5;
  margin-top: 2px;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
  text-overflow: ellipsis;
}

/* 联系客服弹窗样式 */
.support-dialog-body {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 12px;
  padding-top: 8px;
}

.support-tip {
  font-size: 14px;
  color: #4b5563;
  text-align: center;
}

.support-qrcode {
  width: 220px;
  height: 220px;
  border-radius: 12px;
  box-shadow: 0 8px 24px rgba(15, 23, 42, 0.25);
}

.support-caption {
  font-size: 13px;
  color: #6b7280;
  text-align: center;
}

/* 历史记录表格 */
.history-table-wrapper {
  margin-top: 16px;
  border-radius: 8px;
  overflow: hidden;
}

:deep(.history-table) {
  border-radius: 8px;
  overflow: visible;
}

:deep(.history-table .el-table__header-wrapper) {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%) !important;
  display: block !important;
  visibility: visible !important;
  opacity: 1 !important;
  position: relative !important;
  z-index: 10 !important;
  height: auto !important;
  min-height: 48px !important;
  overflow: visible !important;
}

:deep(.history-table .el-table__header) {
  display: table !important;
  visibility: visible !important;
  opacity: 1 !important;
  width: 100% !important;
  table-layout: fixed !important;
  border-collapse: separate !important;
}

:deep(.history-table .el-table__header tr) {
  display: table-row !important;
  visibility: visible !important;
}

:deep(.history-table .el-table__header th) {
  background: transparent !important;
  color: white !important;
  font-weight: 600;
  border-bottom: 2px solid rgba(255, 255, 255, 0.2);
  padding: 14px 0;
  height: auto;
  min-height: 48px;
  display: table-cell !important;
  visibility: visible !important;
  opacity: 1 !important;
  position: relative !important;
}

:deep(.history-table .el-table__header th .cell) {
  color: var(--text-primary, #333) !important;
  font-weight: 600;
  font-size: 0.95rem;
  line-height: 1.5;
  visibility: visible !important;
  opacity: 1 !important;
  display: block !important;
  padding: 0 10px;
}

:deep(.history-table .el-table__body td) {
  padding: 14px 0;
  vertical-align: middle;
}

:deep(.history-table .el-table__body td .cell) {
  line-height: 1.6;
}

:deep(.history-table .el-table__body tr) {
  transition: all 0.3s ease;
}

:deep(.history-table .el-table__body tr:hover) {
  background: linear-gradient(90deg, rgba(102, 126, 234, 0.1) 0%, rgba(118, 75, 162, 0.05) 100%) !important;
  transform: scale(1.01);
  box-shadow: 0 2px 8px rgba(102, 126, 234, 0.15);
}

:deep(.history-table .el-table__body tr.el-table__row--striped) {
  background: linear-gradient(90deg, rgba(102, 126, 234, 0.05) 0%, rgba(118, 75, 162, 0.02) 100%);
}

:deep(.history-table .el-table__body tr.el-table__row--striped:hover) {
  background: linear-gradient(90deg, rgba(102, 126, 234, 0.15) 0%, rgba(118, 75, 162, 0.08) 100%) !important;
}

.delta-value {
  font-weight: 700;
  font-size: 1rem;
  padding: 4px 12px;
  border-radius: 6px;
  display: inline-block;
  transition: all 0.3s ease;
}

.delta-value.positive {
  color: #11998e;
  background: linear-gradient(135deg, rgba(17, 153, 142, 0.1) 0%, rgba(56, 239, 125, 0.1) 100%);
  border: 1px solid rgba(17, 153, 142, 0.3);
}

.delta-value.positive:hover {
  background: linear-gradient(135deg, rgba(17, 153, 142, 0.2) 0%, rgba(56, 239, 125, 0.2) 100%);
  transform: scale(1.05);
}

.delta-value.negative {
  color: #f5576c;
  background: linear-gradient(135deg, rgba(245, 87, 108, 0.1) 0%, rgba(240, 147, 251, 0.1) 100%);
  border: 1px solid rgba(245, 87, 108, 0.3);
}

.delta-value.negative:hover {
  background: linear-gradient(135deg, rgba(245, 87, 108, 0.2) 0%, rgba(240, 147, 251, 0.2) 100%);
  transform: scale(1.05);
}

.extra-text {
  color: #666;
  font-size: 0.9rem;
}

.time-cell {
  color: #4a5568;
  font-size: 0.9rem;
  font-weight: 500;
  white-space: nowrap;
}

.score-cell {
  color: #2d3748;
  font-size: 0.95rem;
  font-weight: 600;
  padding: 4px 8px;
  display: inline-block;
  min-width: 80px;
}

.score-cell.score-after {
  color: #667eea;
  font-weight: 700;
}

.feature-tag {
  border-radius: 6px;
  font-weight: 500;
}

:deep(.history-table .el-tag) {
  border-radius: 6px;
  font-weight: 500;
  padding: 4px 12px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
  transition: all 0.3s ease;
}

:deep(.history-table .el-tag:hover) {
  transform: translateY(-2px);
  box-shadow: 0 4px 8px rgba(0, 0, 0, 0.15);
}

:deep(.history-table .el-tag.el-tag--success) {
  background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
  border-color: transparent;
  color: white;
}

:deep(.history-table .el-tag.el-tag--info) {
  background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
  border-color: transparent;
  color: white;
}

:deep(.history-table .el-tag.el-tag--warning) {
  background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
  border-color: transparent;
  color: white;
}

:deep(.history-table .el-tag.el-tag--danger) {
  background: linear-gradient(135deg, #fa709a 0%, #fee140 100%);
  border-color: transparent;
  color: white;
}

/* 响应式设计 */
@media (max-width: 768px) {
  :deep(.score-detail-dialog) {
    width: 95% !important;
  }
  
  .summary-card {
    padding: 12px;
  }
  
  .summary-icon {
    font-size: 1.5rem;
  }
  
  .summary-value {
    font-size: 1rem;
  }
}
</style>
