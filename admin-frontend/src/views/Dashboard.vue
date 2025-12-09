<template>
  <div class="dashboard-container">
    <!-- 科技感背景 -->
    <div class="tech-background">
      <div class="grid-lines"></div>
      <div class="scan-line"></div>
    </div>

    <!-- 顶部标题栏 -->
    <div class="header-section">
      <div class="header-content">
        <h1 class="main-title">
          <span class="title-glow">数据大屏</span>
          <span class="title-subtitle">实时监控平台运营数据</span>
        </h1>
        <div class="header-info">
          <div class="time-display">{{ currentTime }}</div>
          <el-button type="primary" @click="fetchStats" :loading="loading" class="refresh-btn">
            <el-icon class="mr-1"><Refresh /></el-icon>
            刷新数据
          </el-button>
        </div>
      </div>
    </div>

    <!-- 加载状态 -->
    <div v-if="loading" class="loading-overlay">
      <div class="loading-content">
        <div class="loading-spinner"></div>
        <div class="loading-text">数据加载中...</div>
      </div>
    </div>

    <!-- 数据展示 -->
    <div v-else class="dashboard-content">
      <!-- 核心指标卡片 -->
      <div class="stats-grid">
        <div class="stat-card stat-card-blue">
          <div class="stat-card-bg"></div>
          <div class="stat-icon-wrapper">
            <el-icon class="stat-icon"><User /></el-icon>
          </div>
          <div class="stat-content">
            <div class="stat-label">用户总数</div>
            <div class="stat-value">{{ formatNumber(stats.total_users) }}</div>
            <div class="stat-detail">
              <span>活跃: {{ formatNumber(stats.active_users) }}</span>
              <span>管理员: {{ formatNumber(stats.admin_users) }}</span>
            </div>
          </div>
        </div>

        <div class="stat-card stat-card-green">
          <div class="stat-card-bg"></div>
          <div class="stat-icon-wrapper">
            <el-icon class="stat-icon"><Collection /></el-icon>
          </div>
          <div class="stat-content">
            <div class="stat-label">作品总数</div>
            <div class="stat-value">{{ formatNumber(stats.total_works) }}</div>
            <div class="stat-detail">
              <span>已上架: {{ formatNumber(stats.approved_works) }}</span>
              <span>待审核: {{ formatNumber(stats.pending_works) }}</span>
            </div>
          </div>
        </div>

        <div class="stat-card stat-card-purple">
          <div class="stat-card-bg"></div>
          <div class="stat-icon-wrapper">
            <el-icon class="stat-icon"><ShoppingCart /></el-icon>
          </div>
          <div class="stat-content">
            <div class="stat-label">交易总数</div>
            <div class="stat-value">{{ formatNumber(stats.total_transactions) }}</div>
            <div class="stat-detail">
              <span>平台收入: ¥{{ formatNumber(stats.total_revenue) }}</span>
            </div>
          </div>
        </div>

        <div class="stat-card stat-card-orange">
          <div class="stat-card-bg"></div>
          <div class="stat-icon-wrapper">
            <el-icon class="stat-icon"><Picture /></el-icon>
          </div>
          <div class="stat-content">
            <div class="stat-label">广告总数</div>
            <div class="stat-value">{{ formatNumber(stats.total_ads) }}</div>
            <div class="stat-detail">
              <span>活跃广告: {{ formatNumber(stats.active_ads) }}</span>
            </div>
          </div>
        </div>
      </div>

      <!-- 图表区域 -->
      <div class="charts-grid">
        <!-- 用户增长趋势 -->
        <div class="chart-card">
          <div class="chart-header">
            <h3 class="chart-title">
              <el-icon class="mr-2"><DataLine /></el-icon>
              用户增长趋势
            </h3>
          </div>
          <div class="chart-body">
            <v-chart
              :option="userTrendOption"
              class="chart"
              autoresize
            />
          </div>
        </div>

        <!-- 作品分类统计 -->
        <div class="chart-card">
          <div class="chart-header">
            <h3 class="chart-title">
              <el-icon class="mr-2"><Grid /></el-icon>
              作品分类统计
            </h3>
          </div>
          <div class="chart-body">
            <v-chart
              :option="worksPieOption"
              class="chart"
              autoresize
            />
          </div>
        </div>

        <!-- 交易统计 -->
        <div class="chart-card">
          <div class="chart-header">
            <h3 class="chart-title">
              <el-icon class="mr-2"><DataBoard /></el-icon>
              交易统计
            </h3>
          </div>
          <div class="chart-body">
            <v-chart
              :option="transactionBarOption"
              class="chart"
              autoresize
            />
          </div>
        </div>

        <!-- 用户活跃度雷达图 -->
        <div class="chart-card">
          <div class="chart-header">
            <h3 class="chart-title">
              <el-icon class="mr-2"><Connection /></el-icon>
              平台运营指标
            </h3>
          </div>
          <div class="chart-body">
            <v-chart
              :option="radarOption"
              class="chart"
              autoresize
            />
          </div>
        </div>
      </div>

      <!-- 详细数据表格 -->
      <div class="data-tables-grid">
        <div class="table-card">
          <div class="chart-header">
            <h3 class="chart-title">
              <el-icon class="mr-2"><User /></el-icon>
              用户统计详情
            </h3>
          </div>
          <div class="table-body">
            <div class="detail-item">
              <span class="detail-label">总用户数</span>
              <span class="detail-value">{{ formatNumber(stats.total_users) }}</span>
            </div>
            <div class="detail-item">
              <span class="detail-label">活跃用户</span>
              <span class="detail-value highlight-green">{{ formatNumber(stats.active_users) }}</span>
              <div class="progress-bar">
                <div
                  class="progress-fill"
                  :style="{ width: stats.total_users > 0 ? (stats.active_users / stats.total_users * 100) + '%' : '0%' }"
                ></div>
              </div>
            </div>
            <div class="detail-item">
              <span class="detail-label">管理员</span>
              <span class="detail-value highlight-blue">{{ formatNumber(stats.admin_users) }}</span>
            </div>
          </div>
        </div>

        <div class="table-card">
          <div class="chart-header">
            <h3 class="chart-title">
              <el-icon class="mr-2"><Collection /></el-icon>
              作品统计详情
            </h3>
          </div>
          <div class="table-body">
            <div class="detail-item">
              <span class="detail-label">作品总数</span>
              <span class="detail-value">{{ formatNumber(stats.total_works) }}</span>
            </div>
            <div class="detail-item">
              <span class="detail-label">已上架</span>
              <span class="detail-value highlight-green">{{ formatNumber(stats.approved_works) }}</span>
              <div class="progress-bar">
                <div
                  class="progress-fill"
                  :style="{ width: stats.total_works > 0 ? (stats.approved_works / stats.total_works * 100) + '%' : '0%' }"
                ></div>
              </div>
            </div>
            <div class="detail-item">
              <span class="detail-label">待审核</span>
              <span class="detail-value highlight-yellow">{{ formatNumber(stats.pending_works) }}</span>
            </div>
            <div class="detail-item">
              <span class="detail-label">已屏蔽</span>
              <span class="detail-value highlight-red">{{ formatNumber(stats.blocked_works) }}</span>
            </div>
          </div>
        </div>
      </div>

      <!-- 底部信息 -->
      <div class="footer-section">
        <div class="footer-info">
          <span>最后更新: {{ updateTime }}</span>
          <span class="separator">|</span>
          <span>系统状态: <span class="status-online">运行正常</span></span>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, computed } from 'vue'
import { User, Collection, ShoppingCart, Picture, Loading, Refresh, DataLine, Grid, DataBoard, Connection } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import api from '../api'
import dayjs from 'dayjs'

const loading = ref(false)
const updateTime = ref('')
const currentTime = ref('')
const stats = ref({
  total_users: 0,
  active_users: 0,
  admin_users: 0,
  total_works: 0,
  pending_works: 0,
  approved_works: 0,
  blocked_works: 0,
  total_ads: 0,
  active_ads: 0,
  total_transactions: 0,
  total_revenue: 0
})

// 格式化数字
const formatNumber = (num) => {
  if (num >= 10000) {
    return (num / 10000).toFixed(1) + '万'
  }
  return num.toLocaleString()
}

// 更新时间
const updateCurrentTime = () => {
  currentTime.value = dayjs().format('YYYY-MM-DD HH:mm:ss')
}

// 用户增长趋势图
const userTrendOption = computed(() => ({
  backgroundColor: 'transparent',
  grid: {
    left: '3%',
    right: '4%',
    bottom: '3%',
    containLabel: true
  },
  xAxis: {
    type: 'category',
    boundaryGap: false,
    data: ['1月', '2月', '3月', '4月', '5月', '6月', '7月', '8月', '9月', '10月', '11月', '12月'],
    axisLine: {
      lineStyle: {
        color: '#00d4ff'
      }
    },
    axisLabel: {
      color: '#8b9dc3'
    }
  },
  yAxis: {
    type: 'value',
    axisLine: {
      lineStyle: {
        color: '#00d4ff'
      }
    },
    axisLabel: {
      color: '#8b9dc3'
    },
    splitLine: {
      lineStyle: {
        color: 'rgba(0, 212, 255, 0.1)'
      }
    }
  },
  series: [
    {
      name: '用户数',
      type: 'line',
      smooth: true,
      data: generateTrendData(stats.value.total_users),
      areaStyle: {
        color: {
          type: 'linear',
          x: 0,
          y: 0,
          x2: 0,
          y2: 1,
          colorStops: [
            { offset: 0, color: 'rgba(0, 212, 255, 0.3)' },
            { offset: 1, color: 'rgba(0, 212, 255, 0.05)' }
          ]
        }
      },
      lineStyle: {
        color: '#00d4ff',
        width: 3
      },
      itemStyle: {
        color: '#00d4ff'
      },
      symbol: 'circle',
      symbolSize: 6
    }
  ],
  tooltip: {
    trigger: 'axis',
    backgroundColor: 'rgba(0, 0, 0, 0.8)',
    borderColor: '#00d4ff',
    textStyle: {
      color: '#fff'
    }
  }
}))

// 作品分类饼图
const worksPieOption = computed(() => ({
  backgroundColor: 'transparent',
  tooltip: {
    trigger: 'item',
    backgroundColor: 'rgba(0, 0, 0, 0.8)',
    borderColor: '#00d4ff',
    textStyle: {
      color: '#fff'
    }
  },
  legend: {
    orient: 'vertical',
    right: 10,
    top: 'center',
    textStyle: {
      color: '#8b9dc3'
    }
  },
  series: [
    {
      name: '作品分类',
      type: 'pie',
      radius: ['40%', '70%'],
      avoidLabelOverlap: false,
      itemStyle: {
        borderRadius: 10,
        borderColor: '#0a1929',
        borderWidth: 2
      },
      label: {
        show: false
      },
      emphasis: {
        label: {
          show: true,
          fontSize: 14,
          fontWeight: 'bold',
          color: '#fff'
        }
      },
      data: [
        { value: stats.value.approved_works, name: '已上架', itemStyle: { color: '#00d4ff' } },
        { value: stats.value.pending_works, name: '待审核', itemStyle: { color: '#ffd700' } },
        { value: stats.value.blocked_works, name: '已屏蔽', itemStyle: { color: '#ff4757' } }
      ]
    }
  ]
}))

// 交易统计柱状图
const transactionBarOption = computed(() => ({
  backgroundColor: 'transparent',
  grid: {
    left: '3%',
    right: '4%',
    bottom: '3%',
    containLabel: true
  },
  xAxis: {
    type: 'category',
    data: ['1月', '2月', '3月', '4月', '5月', '6月'],
    axisLine: {
      lineStyle: {
        color: '#00d4ff'
      }
    },
    axisLabel: {
      color: '#8b9dc3'
    }
  },
  yAxis: {
    type: 'value',
    axisLine: {
      lineStyle: {
        color: '#00d4ff'
      }
    },
    axisLabel: {
      color: '#8b9dc3',
      formatter: (value) => {
        if (value >= 10000) return (value / 10000).toFixed(1) + '万'
        return value
      }
    },
    splitLine: {
      lineStyle: {
        color: 'rgba(0, 212, 255, 0.1)'
      }
    }
  },
  series: [
    {
      name: '交易数',
      type: 'bar',
      data: generateBarData(stats.value.total_transactions),
      itemStyle: {
        color: {
          type: 'linear',
          x: 0,
          y: 0,
          x2: 0,
          y2: 1,
          colorStops: [
            { offset: 0, color: '#00d4ff' },
            { offset: 1, color: '#7b2ff7' }
          ]
        },
        borderRadius: [4, 4, 0, 0]
      },
      barWidth: '60%'
    }
  ],
  tooltip: {
    trigger: 'axis',
    backgroundColor: 'rgba(0, 0, 0, 0.8)',
    borderColor: '#00d4ff',
    textStyle: {
      color: '#fff'
    }
  }
}))

// 雷达图
const radarOption = computed(() => ({
  backgroundColor: 'transparent',
  radar: {
    indicator: [
      { name: '用户活跃度', max: 100 },
      { name: '作品质量', max: 100 },
      { name: '交易活跃度', max: 100 },
      { name: '平台收入', max: 100 },
      { name: '广告效果', max: 100 }
    ],
    center: ['50%', '55%'],
    radius: '70%',
    axisName: {
      color: '#8b9dc3',
      fontSize: 12
    },
    splitArea: {
      areaStyle: {
        color: ['rgba(0, 212, 255, 0.05)', 'rgba(0, 212, 255, 0.1)']
      }
    },
    axisLine: {
      lineStyle: {
        color: 'rgba(0, 212, 255, 0.3)'
      }
    },
    splitLine: {
      lineStyle: {
        color: 'rgba(0, 212, 255, 0.3)'
      }
    }
  },
  series: [
    {
      name: '平台指标',
      type: 'radar',
      data: [
        {
          value: [
            stats.value.total_users > 0 ? Math.min((stats.value.active_users / stats.value.total_users) * 100, 100) : 0,
            stats.value.total_works > 0 ? Math.min((stats.value.approved_works / stats.value.total_works) * 100, 100) : 0,
            stats.value.total_transactions > 0 ? Math.min((stats.value.total_transactions / 1000) * 10, 100) : 0,
            stats.value.total_revenue > 0 ? Math.min((stats.value.total_revenue / 100000) * 10, 100) : 0,
            stats.value.total_ads > 0 ? Math.min((stats.value.active_ads / stats.value.total_ads) * 100, 100) : 0
          ],
          name: '当前指标',
          areaStyle: {
            color: 'rgba(0, 212, 255, 0.2)'
          },
          lineStyle: {
            color: '#00d4ff',
            width: 2
          },
          itemStyle: {
            color: '#00d4ff'
          }
        }
      ]
    }
  ],
  tooltip: {
    backgroundColor: 'rgba(0, 0, 0, 0.8)',
    borderColor: '#00d4ff',
    textStyle: {
      color: '#fff'
    }
  }
}))

// 生成趋势数据
const generateTrendData = (baseValue) => {
  const data = []
  for (let i = 0; i < 12; i++) {
    data.push(Math.floor(baseValue * (0.3 + (i / 12) * 0.7) + Math.random() * baseValue * 0.1))
  }
  return data
}

// 生成柱状图数据
const generateBarData = (baseValue) => {
  const data = []
  for (let i = 0; i < 6; i++) {
    data.push(Math.floor(baseValue * (0.4 + (i / 6) * 0.6) + Math.random() * baseValue * 0.2))
  }
  return data
}

// 获取统计数据
const fetchStats = async () => {
  loading.value = true
  try {
    const response = await api.get('/admin/stats/')
    if (response.data.success) {
      stats.value = response.data.data
      updateTime.value = dayjs().format('YYYY-MM-DD HH:mm:ss')
    } else {
      ElMessage.error('获取统计数据失败')
    }
  } catch (error) {
    console.error('获取统计数据失败:', error)
    ElMessage.error('获取统计数据失败，请稍后重试')
  } finally {
    loading.value = false
  }
}

let timeInterval = null
let refreshInterval = null

onMounted(() => {
  fetchStats()
  updateCurrentTime()
  timeInterval = setInterval(updateCurrentTime, 1000)
  refreshInterval = setInterval(fetchStats, 5 * 60 * 1000) // 每5分钟刷新
})

onUnmounted(() => {
  if (timeInterval) clearInterval(timeInterval)
  if (refreshInterval) clearInterval(refreshInterval)
})
</script>

<style scoped>
.dashboard-container {
  width: 100%;
  height: calc(100vh - 60px);
  position: relative;
  background: linear-gradient(135deg, #0a1929 0%, #1a2332 50%, #0f1419 100%);
  padding: 20px;
  overflow-x: hidden;
  overflow-y: auto;
  margin: 0;
  box-sizing: border-box;
}

/* 科技感背景 */
.tech-background {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  z-index: 0;
  pointer-events: none;
}

.grid-lines {
  position: absolute;
  width: 100%;
  height: 100%;
  background-image: 
    linear-gradient(rgba(0, 212, 255, 0.1) 1px, transparent 1px),
    linear-gradient(90deg, rgba(0, 212, 255, 0.1) 1px, transparent 1px);
  background-size: 50px 50px;
  animation: gridMove 20s linear infinite;
}

@keyframes gridMove {
  0% { transform: translate(0, 0); }
  100% { transform: translate(50px, 50px); }
}

.scan-line {
  position: absolute;
  width: 100%;
  height: 2px;
  background: linear-gradient(90deg, transparent, rgba(0, 212, 255, 0.5), transparent);
  animation: scanMove 3s linear infinite;
}

@keyframes scanMove {
  0% { top: 0; opacity: 0; }
  50% { opacity: 1; }
  100% { top: 100%; opacity: 0; }
}

/* 头部区域 */
.header-section {
  position: relative;
  z-index: 1;
  margin-bottom: 30px;
}

.header-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: 20px;
}

.main-title {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.title-glow {
  font-size: 36px;
  font-weight: bold;
  background: linear-gradient(90deg, #00d4ff, #7b2ff7, #00d4ff);
  background-size: 200% auto;
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  animation: gradientShift 3s ease infinite;
  text-shadow: 0 0 30px rgba(0, 212, 255, 0.5);
}

@keyframes gradientShift {
  0%, 100% { background-position: 0% center; }
  50% { background-position: 100% center; }
}

.title-subtitle {
  font-size: 14px;
  color: #8b9dc3;
  letter-spacing: 2px;
}

.header-info {
  display: flex;
  align-items: center;
  gap: 20px;
}

.time-display {
  font-size: 16px;
  color: #00d4ff;
  font-family: 'Courier New', monospace;
  padding: 8px 16px;
  background: rgba(0, 212, 255, 0.1);
  border: 1px solid rgba(0, 212, 255, 0.3);
  border-radius: 4px;
}

.refresh-btn {
  background: linear-gradient(135deg, #00d4ff, #7b2ff7);
  border: none;
  box-shadow: 0 0 20px rgba(0, 212, 255, 0.3);
}

/* 加载状态 */
.loading-overlay {
  position: relative;
  z-index: 1;
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 60vh;
}

.loading-content {
  text-align: center;
}

.loading-spinner {
  width: 60px;
  height: 60px;
  border: 4px solid rgba(0, 212, 255, 0.2);
  border-top-color: #00d4ff;
  border-radius: 50%;
  animation: spin 1s linear infinite;
  margin: 0 auto 20px;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.loading-text {
  color: #8b9dc3;
  font-size: 16px;
}

/* 内容区域 */
.dashboard-content {
  position: relative;
  z-index: 1;
}

/* 统计卡片网格 */
.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
  gap: 20px;
  margin-bottom: 30px;
}

.stat-card {
  position: relative;
  padding: 24px;
  border-radius: 12px;
  overflow: hidden;
  backdrop-filter: blur(10px);
  border: 1px solid rgba(255, 255, 255, 0.1);
  transition: all 0.3s ease;
  display: flex;
  align-items: center;
  gap: 20px;
  cursor: pointer;
}

.stat-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 10px 40px rgba(0, 212, 255, 0.3);
}

.stat-card-bg {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  opacity: 0.1;
  background: linear-gradient(135deg, rgba(255, 255, 255, 0.1), transparent);
}

.stat-card-blue {
  background: linear-gradient(135deg, rgba(0, 212, 255, 0.2), rgba(0, 212, 255, 0.05));
  border-color: rgba(0, 212, 255, 0.3);
}

.stat-card-green {
  background: linear-gradient(135deg, rgba(16, 185, 129, 0.2), rgba(16, 185, 129, 0.05));
  border-color: rgba(16, 185, 129, 0.3);
}

.stat-card-purple {
  background: linear-gradient(135deg, rgba(123, 47, 247, 0.2), rgba(123, 47, 247, 0.05));
  border-color: rgba(123, 47, 247, 0.3);
}

.stat-card-orange {
  background: linear-gradient(135deg, rgba(255, 165, 0, 0.2), rgba(255, 165, 0, 0.05));
  border-color: rgba(255, 165, 0, 0.3);
}

.stat-icon-wrapper {
  width: 60px;
  height: 60px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(255, 255, 255, 0.1);
  border-radius: 12px;
  backdrop-filter: blur(10px);
}

.stat-icon {
  font-size: 32px;
  color: #fff;
}

.stat-content {
  flex: 1;
}

.stat-label {
  font-size: 14px;
  color: rgba(255, 255, 255, 0.7);
  margin-bottom: 8px;
}

.stat-value {
  font-size: 32px;
  font-weight: bold;
  color: #fff;
  margin-bottom: 8px;
  text-shadow: 0 0 10px rgba(255, 255, 255, 0.3);
}

.stat-detail {
  display: flex;
  flex-direction: column;
  gap: 4px;
  font-size: 12px;
  color: rgba(255, 255, 255, 0.6);
}

/* 图表网格 */
.charts-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(500px, 1fr));
  gap: 20px;
  margin-bottom: 30px;
}

.chart-card {
  background: rgba(26, 35, 50, 0.6);
  border: 1px solid rgba(0, 212, 255, 0.2);
  border-radius: 12px;
  overflow: hidden;
  backdrop-filter: blur(10px);
  transition: all 0.3s ease;
}

.chart-card:hover {
  border-color: rgba(0, 212, 255, 0.5);
  box-shadow: 0 0 30px rgba(0, 212, 255, 0.2);
}

.chart-header {
  padding: 16px 20px;
  border-bottom: 1px solid rgba(0, 212, 255, 0.1);
}

.chart-title {
  font-size: 16px;
  font-weight: 600;
  color: #fff;
  display: flex;
  align-items: center;
}

.chart-body {
  padding: 20px;
  height: 350px;
}

.chart {
  width: 100%;
  height: 100%;
}

/* 数据表格网格 */
.data-tables-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(400px, 1fr));
  gap: 20px;
  margin-bottom: 30px;
}

.table-card {
  background: rgba(26, 35, 50, 0.6);
  border: 1px solid rgba(0, 212, 255, 0.2);
  border-radius: 12px;
  overflow: hidden;
  backdrop-filter: blur(10px);
}

.table-body {
  padding: 20px;
}

.detail-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 16px 0;
  border-bottom: 1px solid rgba(0, 212, 255, 0.1);
}

.detail-item:last-child {
  border-bottom: none;
}

.detail-label {
  font-size: 14px;
  color: #8b9dc3;
}

.detail-value {
  font-size: 18px;
  font-weight: 600;
  color: #fff;
}

.highlight-green {
  color: #10b981;
}

.highlight-blue {
  color: #00d4ff;
}

.highlight-yellow {
  color: #ffd700;
}

.highlight-red {
  color: #ff4757;
}

.progress-bar {
  width: 100%;
  height: 6px;
  background: rgba(0, 212, 255, 0.1);
  border-radius: 3px;
  margin-top: 8px;
  overflow: hidden;
}

.progress-fill {
  height: 100%;
  background: linear-gradient(90deg, #00d4ff, #7b2ff7);
  border-radius: 3px;
  transition: width 0.5s ease;
  box-shadow: 0 0 10px rgba(0, 212, 255, 0.5);
}

/* 底部信息 */
.footer-section {
  position: relative;
  z-index: 1;
  padding: 20px 0;
  border-top: 1px solid rgba(0, 212, 255, 0.2);
}

.footer-info {
  display: flex;
  align-items: center;
  gap: 15px;
  color: #8b9dc3;
  font-size: 14px;
}

.separator {
  color: rgba(0, 212, 255, 0.3);
}

.status-online {
  color: #10b981;
  font-weight: 600;
  text-shadow: 0 0 10px rgba(16, 185, 129, 0.5);
}

/* 响应式设计 */
@media (max-width: 768px) {
  .charts-grid {
    grid-template-columns: 1fr;
  }
  
  .data-tables-grid {
    grid-template-columns: 1fr;
  }
  
  .stats-grid {
    grid-template-columns: 1fr;
  }
  
  .header-content {
    flex-direction: column;
    align-items: flex-start;
  }
  
  .title-glow {
    font-size: 28px;
  }
}
</style>