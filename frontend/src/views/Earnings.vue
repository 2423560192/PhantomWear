<!--
  创作者收益中心页面
  作用：展示创作者的作品销售表现和收益趋势
  功能：
  - 收益统计数据（累计收益、月度收益、作品数量等）
  - 收益趋势图表
  - 时间段筛选（近3/6/12个月）
  - 收益明细查看
-->
<template>
  <div class="space-y-6" v-loading="loading">
    <div class="flex flex-col md:flex-row md:items-center md:justify-between gap-4">
      <div>
        <h1 class="text-2xl font-semibold text-gray-900 dark:text-white">创作者收益中心</h1>
        <p class="text-sm text-gray-500 dark:text-gray-400">
          查看你的作品销售表现，掌握收益趋势。
        </p>
      </div>
      <div class="flex items-center gap-3">
        <el-select v-model="months" placeholder="统计月份" style="width: 140px" @change="fetchEarnings">
          <el-option label="近3个月" :value="3" />
          <el-option label="近6个月" :value="6" />
          <el-option label="近12个月" :value="12" />
        </el-select>
        <el-button type="primary" @click="fetchEarnings">
          <el-icon class="mr-1"><Refresh /></el-icon>
          刷新数据
        </el-button>
      </div>
    </div>

    <el-row :gutter="20">
      <el-col :xs="12" :md="6">
        <el-card class="summary-card summary-card-total">
          <div class="flex items-center justify-between mb-2">
            <div class="text-sm font-medium text-gray-500 dark:text-gray-400">累计收益</div>
            <div class="w-8 h-8 rounded-full bg-blue-100 dark:bg-blue-900/30 flex items-center justify-center">
              <svg class="w-5 h-5 text-blue-600 dark:text-blue-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8c-1.657 0-3 .895-3 2s1.343 2 3 2 3 .895 3 2-1.343 2-3 2m0-8c1.11 0 2.08.402 2.599 1M12 8V7m0 1v8m0 0v1m0-1c-1.11 0-2.08-.402-2.599-1M21 12a9 9 0 11-18 0 9 9 0 0118 0z"></path>
              </svg>
            </div>
          </div>
          <div class="text-3xl font-bold mt-2 text-gray-900 dark:text-white">
            {{ summary.total_earnings.toLocaleString() }}
          </div>
          <div class="text-xs text-gray-400 mt-2">累计订单：{{ summary.total_orders }} 单</div>
        </el-card>
      </el-col>
      <el-col :xs="12" :md="6">
        <el-card class="summary-card summary-card-month">
          <div class="flex items-center justify-between mb-2">
            <div class="text-sm font-medium text-gray-500 dark:text-gray-400">本月收益</div>
            <div class="w-8 h-8 rounded-full bg-green-100 dark:bg-green-900/30 flex items-center justify-center">
              <svg class="w-5 h-5 text-green-600 dark:text-green-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 7h8m0 0v8m0-8l-8 8-4-4-6 6"></path>
              </svg>
            </div>
          </div>
          <div class="text-3xl font-bold mt-2 text-gray-900 dark:text-white">
            {{ summary.month_earnings.toLocaleString() }}
          </div>
          <div class="text-xs text-gray-400 mt-2">本月订单：{{ summary.month_orders }} 单</div>
        </el-card>
      </el-col>
      <el-col :xs="12" :md="6">
        <el-card class="summary-card summary-card-today">
          <div class="flex items-center justify-between mb-2">
            <div class="text-sm font-medium text-gray-500 dark:text-gray-400">今日收益</div>
            <div class="w-8 h-8 rounded-full bg-purple-100 dark:bg-purple-900/30 flex items-center justify-center">
              <svg class="w-5 h-5 text-purple-600 dark:text-purple-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z"></path>
              </svg>
            </div>
          </div>
          <div class="text-3xl font-bold mt-2 text-gray-900 dark:text-white">
            {{ summary.today_earnings.toLocaleString() }}
          </div>
          <div class="text-xs text-gray-400 mt-2">今日订单：{{ summary.today_orders }} 单</div>
        </el-card>
      </el-col>
      <el-col :xs="12" :md="6">
        <el-card class="summary-card summary-card-works">
          <div class="flex items-center justify-between mb-2">
            <div class="text-sm font-medium text-gray-500 dark:text-gray-400">热门作品</div>
            <div class="w-8 h-8 rounded-full bg-orange-100 dark:bg-orange-900/30 flex items-center justify-center">
              <svg class="w-5 h-5 text-orange-600 dark:text-orange-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 3v4M3 5h4M6 17v4m-2-2h4m5-16l2.286 6.857L21 12l-5.714 2.143L13 21l-2.286-6.857L5 12l5.714-2.143L13 3z"></path>
              </svg>
            </div>
          </div>
          <div class="text-3xl font-bold mt-2 text-gray-900 dark:text-white">
            {{ topWorks.length }}
          </div>
          <div class="text-xs text-gray-400 mt-2">收益最高的前5个作品</div>
        </el-card>
      </el-col>
    </el-row>

    <el-card>
      <template #header>
        <div class="flex items-center justify-between">
          <div class="font-medium text-gray-800 dark:text-gray-200">收益与订单趋势分析</div>
          <div class="flex items-center gap-4 text-sm">
            <div class="flex items-center gap-2">
              <div class="w-3 h-3 rounded-full bg-blue-500"></div>
              <span class="text-gray-600 dark:text-gray-400">收益积分</span>
            </div>
            <div class="flex items-center gap-2">
              <div class="w-3 h-3 rounded-full bg-green-500"></div>
              <span class="text-gray-600 dark:text-gray-400">订单数</span>
            </div>
          </div>
        </div>
      </template>
      <v-chart
        v-if="chartData.length > 0"
        :option="combinedChartOption"
        class="h-[450px] w-full"
        autoresize
      />
      <el-empty v-else description="暂无收益数据" />
    </el-card>

    <el-row :gutter="20">
      <el-col :xs="24" :lg="12">
        <el-card>
          <template #header>
            <div class="flex items-center justify-between">
              <div class="font-medium text-gray-800 dark:text-gray-200">热卖作品 TOP5</div>
            </div>
          </template>
          <el-table :data="topWorks" size="small" v-if="topWorks.length > 0">
            <el-table-column type="index" width="50" label="#" />
            <el-table-column label="作品" min-width="160">
              <template #default="{ row }">
                <div class="flex items-center gap-3">
                  <el-image
                    v-if="row.cover_url"
                    :src="row.cover_url"
                    class="w-12 h-12 rounded object-cover"
                  >
                    <template #error>
                      <div class="w-12 h-12 bg-gray-100 flex items-center justify-center text-xs text-gray-400">
                        无封面
                      </div>
                    </template>
                  </el-image>
                  <div class="text-sm text-gray-800 dark:text-gray-200">{{ row.title }}</div>
                </div>
              </template>
            </el-table-column>
            <el-table-column prop="earnings" label="收益积分" width="120" />
            <el-table-column prop="orders" label="订单数" width="100" />
            <el-table-column label="操作" width="120">
              <template #default="{ row }">
                <el-button type="primary" link size="small" @click="viewWork(row.work_id)">
                  查看作品
                </el-button>
              </template>
            </el-table-column>
          </el-table>
          <el-empty v-else description="暂无热卖作品" />
        </el-card>
      </el-col>
      <el-col :xs="24" :lg="12">
        <el-card>
          <template #header>
            <div class="flex items-center justify-between">
              <div class="font-medium text-gray-800 dark:text-gray-200">最新收入订单</div>
            </div>
          </template>
          <el-table :data="recentOrders" size="small" v-if="recentOrders.length > 0">
            <el-table-column prop="created_at" label="时间" min-width="140">
              <template #default="{ row }">
                {{ formatDate(row.created_at) }}
              </template>
            </el-table-column>
            <el-table-column prop="work_title" label="作品" min-width="150" />
            <el-table-column prop="buyer" label="购买者" min-width="120" />
            <el-table-column prop="creator_share" label="收益积分" width="120" />
            <el-table-column label="操作" width="120">
              <template #default="{ row }">
                <el-button type="primary" link size="small" @click="viewWork(row.work_id)">
                  查看详情
                </el-button>
              </template>
            </el-table-column>
          </el-table>
          <el-empty v-else description="暂无订单记录" />
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, computed } from 'vue'
import dayjs from 'dayjs'
import { Refresh } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import { use } from 'echarts/core'
import { CanvasRenderer } from 'echarts/renderers'
import { LineChart, BarChart } from 'echarts/charts'
import {
  TitleComponent,
  TooltipComponent,
  LegendComponent,
  GridComponent,
  DataZoomComponent
} from 'echarts/components'
import VChart from 'vue-echarts'
import api from '../api'

// 注册 ECharts 组件
use([
  CanvasRenderer,
  LineChart,
  BarChart,
  TitleComponent,
  TooltipComponent,
  LegendComponent,
  GridComponent,
  DataZoomComponent
])

const loading = ref(false)
const months = ref(6)
const summary = reactive({
  total_earnings: 0,
  total_orders: 0,
  today_earnings: 0,
  today_orders: 0,
  month_earnings: 0,
  month_orders: 0
})
const chartData = ref([])
const topWorks = ref([])
const recentOrders = ref([])

// 检测暗色模式
const isDark = computed(() => {
  return document.documentElement.classList.contains('dark') ||
    window.matchMedia('(prefers-color-scheme: dark)').matches
})

// 收益趋势图配置
const earningsChartOption = computed(() => {
  const months = chartData.value.map(item => item.month)
  const earnings = chartData.value.map(item => item.earnings || 0)
  
  return {
    backgroundColor: 'transparent',
    tooltip: {
      trigger: 'axis',
      axisPointer: {
        type: 'cross',
        label: {
          backgroundColor: isDark.value ? '#2d3748' : '#e5e7eb'
        }
      },
      formatter: (params) => {
        const param = params[0]
        return `
          <div style="padding: 8px;">
            <div style="font-weight: bold; margin-bottom: 4px;">${param.axisValue}</div>
            <div style="display: flex; align-items: center; gap: 8px;">
              <span style="display: inline-block; width: 10px; height: 10px; background: ${param.color}; border-radius: 2px;"></span>
              <span>收益积分：<strong>${param.value}</strong></span>
            </div>
          </div>
        `
      }
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '3%',
      top: '10%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      boundaryGap: false,
      data: months,
      axisLine: {
        lineStyle: {
          color: isDark.value ? '#4a5568' : '#d1d5db'
        }
      },
      axisLabel: {
        color: isDark.value ? '#9ca3af' : '#6b7280',
        rotate: 45
      }
    },
    yAxis: {
      type: 'value',
      name: '积分',
      nameTextStyle: {
        color: isDark.value ? '#9ca3af' : '#6b7280'
      },
      axisLine: {
        lineStyle: {
          color: isDark.value ? '#4a5568' : '#d1d5db'
        }
      },
      axisLabel: {
        color: isDark.value ? '#9ca3af' : '#6b7280'
      },
      splitLine: {
        lineStyle: {
          color: isDark.value ? '#374151' : '#e5e7eb',
          type: 'dashed'
        }
      }
    },
    series: [
      {
        name: '收益积分',
        type: 'line',
        smooth: true,
        data: earnings,
        areaStyle: {
          color: {
            type: 'linear',
            x: 0,
            y: 0,
            x2: 0,
            y2: 1,
            colorStops: [
              {
                offset: 0,
                color: 'rgba(59, 130, 246, 0.5)'
              },
              {
                offset: 1,
                color: 'rgba(59, 130, 246, 0.05)'
              }
            ]
          }
        },
        lineStyle: {
          color: '#3b82f6',
          width: 3
        },
        itemStyle: {
          color: '#3b82f6',
          borderWidth: 2,
          borderColor: '#fff'
        },
        emphasis: {
          focus: 'series',
          itemStyle: {
            shadowBlur: 10,
            shadowColor: 'rgba(59, 130, 246, 0.8)'
          }
        }
      }
    ]
  }
})

// 组合图表配置（收益 + 订单双 Y 轴）
const combinedChartOption = computed(() => {
  const months = chartData.value.map(item => item.month)
  const earnings = chartData.value.map(item => item.earnings || 0)
  const orders = chartData.value.map(item => item.orders || 0)
  
  return {
    backgroundColor: 'transparent',
    tooltip: {
      trigger: 'axis',
      axisPointer: {
        type: 'cross',
        crossStyle: {
          color: isDark.value ? '#4a5568' : '#d1d5db'
        }
      },
      formatter: (params) => {
        let result = `<div style="padding: 8px;"><div style="font-weight: bold; margin-bottom: 8px;">${params[0].axisValue}</div>`
        params.forEach(param => {
          result += `
            <div style="display: flex; align-items: center; gap: 8px; margin-bottom: 4px;">
              <span style="display: inline-block; width: 10px; height: 10px; background: ${param.color}; border-radius: 2px;"></span>
              <span>${param.seriesName}：<strong style="color: ${param.color}">${param.value}</strong>${param.seriesName === '订单数' ? ' 单' : ''}</span>
            </div>
          `
        })
        result += '</div>'
        return result
      }
    },
    legend: {
      data: ['收益积分', '订单数'],
      top: 10,
      textStyle: {
        color: isDark.value ? '#9ca3af' : '#6b7280'
      }
    },
    grid: {
      left: '3%',
      right: '8%',
      bottom: '12%',
      top: '15%',
      containLabel: true
    },
    xAxis: [
      {
        type: 'category',
        data: months,
        axisPointer: {
          type: 'shadow'
        },
        axisLine: {
          lineStyle: {
            color: isDark.value ? '#4a5568' : '#d1d5db'
          }
        },
        axisLabel: {
          color: isDark.value ? '#9ca3af' : '#6b7280',
          rotate: 45
        }
      }
    ],
    yAxis: [
      {
        type: 'value',
        name: '收益积分',
        position: 'left',
        nameTextStyle: {
          color: '#3b82f6'
        },
        axisLine: {
          lineStyle: {
            color: '#3b82f6'
          }
        },
        axisLabel: {
          color: isDark.value ? '#9ca3af' : '#6b7280',
          formatter: '{value}'
        },
        splitLine: {
          lineStyle: {
            color: isDark.value ? '#374151' : '#e5e7eb',
            type: 'dashed'
          }
        }
      },
      {
        type: 'value',
        name: '订单数',
        position: 'right',
        nameTextStyle: {
          color: '#10b981'
        },
        axisLine: {
          lineStyle: {
            color: '#10b981'
          }
        },
        axisLabel: {
          color: isDark.value ? '#9ca3af' : '#6b7280',
          formatter: '{value}'
        },
        splitLine: {
          show: false
        }
      }
    ],
    series: [
      {
        name: '收益积分',
        type: 'line',
        yAxisIndex: 0,
        smooth: true,
        data: earnings,
        lineStyle: {
          color: '#3b82f6',
          width: 3
        },
        itemStyle: {
          color: '#3b82f6',
          borderWidth: 2,
          borderColor: '#fff'
        },
        areaStyle: {
          color: {
            type: 'linear',
            x: 0,
            y: 0,
            x2: 0,
            y2: 1,
            colorStops: [
              {
                offset: 0,
                color: 'rgba(59, 130, 246, 0.4)'
              },
              {
                offset: 1,
                color: 'rgba(59, 130, 246, 0.05)'
              }
            ]
          }
        },
        emphasis: {
          focus: 'series',
          itemStyle: {
            shadowBlur: 10,
            shadowColor: 'rgba(59, 130, 246, 0.8)'
          }
        },
        markPoint: {
          data: [
            { type: 'max', name: '最大值' }
          ],
          label: {
            color: isDark.value ? '#9ca3af' : '#6b7280'
          }
        }
      },
      {
        name: '订单数',
        type: 'bar',
        yAxisIndex: 1,
        data: orders,
        itemStyle: {
          color: {
            type: 'linear',
            x: 0,
            y: 0,
            x2: 0,
            y2: 1,
            colorStops: [
              {
                offset: 0,
                color: '#10b981'
              },
              {
                offset: 1,
                color: '#34d399'
              }
            ]
          },
          borderRadius: [4, 4, 0, 0]
        },
        emphasis: {
          itemStyle: {
            shadowBlur: 10,
            shadowColor: 'rgba(16, 185, 129, 0.5)'
          }
        },
        label: {
          show: true,
          position: 'top',
          color: isDark.value ? '#9ca3af' : '#6b7280',
          fontSize: 11
        }
      }
    ]
  }
})

// 订单趋势图配置（保留备用）
const ordersChartOption = computed(() => {
  const months = chartData.value.map(item => item.month)
  const orders = chartData.value.map(item => item.orders || 0)
  
  return {
    backgroundColor: 'transparent',
    tooltip: {
      trigger: 'axis',
      axisPointer: {
        type: 'shadow'
      },
      formatter: (params) => {
        const param = params[0]
        return `
          <div style="padding: 8px;">
            <div style="font-weight: bold; margin-bottom: 4px;">${param.axisValue}</div>
            <div style="display: flex; align-items: center; gap: 8px;">
              <span style="display: inline-block; width: 10px; height: 10px; background: ${param.color}; border-radius: 2px;"></span>
              <span>订单数：<strong>${param.value}</strong> 单</span>
            </div>
          </div>
        `
      }
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '15%',
      top: '10%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      data: months,
      axisLine: {
        lineStyle: {
          color: isDark.value ? '#4a5568' : '#d1d5db'
        }
      },
      axisLabel: {
        color: isDark.value ? '#9ca3af' : '#6b7280',
        rotate: 45
      }
    },
    yAxis: {
      type: 'value',
      name: '订单数',
      nameTextStyle: {
        color: isDark.value ? '#9ca3af' : '#6b7280'
      },
      axisLine: {
        lineStyle: {
          color: isDark.value ? '#4a5568' : '#d1d5db'
        }
      },
      axisLabel: {
        color: isDark.value ? '#9ca3af' : '#6b7280'
      },
      splitLine: {
        lineStyle: {
          color: isDark.value ? '#374151' : '#e5e7eb',
          type: 'dashed'
        }
      }
    },
    series: [
      {
        name: '订单数',
        type: 'bar',
        data: orders,
        itemStyle: {
          color: {
            type: 'linear',
            x: 0,
            y: 0,
            x2: 0,
            y2: 1,
            colorStops: [
              {
                offset: 0,
                color: '#10b981'
              },
              {
                offset: 1,
                color: '#34d399'
              }
            ]
          },
          borderRadius: [4, 4, 0, 0]
        },
        emphasis: {
          itemStyle: {
            shadowBlur: 10,
            shadowColor: 'rgba(16, 185, 129, 0.5)'
          }
        },
        label: {
          show: true,
          position: 'top',
          color: isDark.value ? '#9ca3af' : '#6b7280',
          fontSize: 12
        }
      }
    ]
  }
})

const formatDate = value => {
  if (!value) return '-'
  return dayjs(value).format('YYYY-MM-DD HH:mm')
}

const fetchEarnings = async () => {
  loading.value = true
  try {
    const res = await api.get('/transactions/earnings/', {
      params: {
        months: months.value
      }
    })
    const data = res.data?.data || {}
    summary.total_earnings = data.total_earnings || 0
    summary.total_orders = data.total_orders || 0
    summary.today_earnings = data.today_earnings || 0
    summary.today_orders = data.today_orders || 0
    summary.month_earnings = data.month_earnings || 0
    summary.month_orders = data.month_orders || 0
    chartData.value = Array.isArray(data.chart) ? data.chart : []
    topWorks.value = Array.isArray(data.top_works) ? data.top_works : []
    recentOrders.value = Array.isArray(data.recent_orders) ? data.recent_orders : []
  } catch (error) {
    ElMessage.error(error?.response?.data?.message || '获取收益数据失败')
  } finally {
    loading.value = false
  }
}

const viewWork = workId => {
  if (!workId) return
  window.open(`/works/${workId}`, '_blank')
}

onMounted(() => {
  fetchEarnings()
})
</script>

<style scoped>
.summary-card {
  height: 130px;
  display: flex;
  flex-direction: column;
  justify-content: center;
  padding: 20px;
  transition: all 0.3s ease;
  cursor: default;
}

.summary-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.1);
}

.summary-card :deep(.el-card__body) {
  padding: 0;
  height: 100%;
  display: flex;
  flex-direction: column;
  justify-content: center;
}

:deep(.v-chart) {
  min-height: 450px;
}
</style>

