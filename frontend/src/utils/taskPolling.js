/**
 * AI任务轮询工具
 * 用于实时查询任务状态并更新UI
 */
import api from '../api'
import { ElMessage } from 'element-plus'

/**
 * 任务状态枚举
 */
export const TaskStatus = {
  QUEUED: 'queued',
  PENDING: 'pending',
  PROCESSING: 'processing',
  COMPLETED: 'completed',
  FAILED: 'failed',
  CANCELLED: 'cancelled'
}

/**
 * 轮询任务状态
 * @param {number} taskId - 任务ID
 * @param {Object} options - 配置选项
 * @param {Function} options.onUpdate - 状态更新回调函数 (taskData) => void
 * @param {Function} options.onComplete - 完成回调函数 (taskData) => void
 * @param {Function} options.onError - 错误回调函数 (error) => void
 * @param {number} options.interval - 轮询间隔（毫秒），默认2000ms
 * @param {number} options.maxAttempts - 最大轮询次数，默认300次（10分钟）
 * @returns {Function} 取消轮询的函数
 */
export function pollTaskStatus(taskId, options = {}) {
  const {
    onUpdate = () => {},
    onComplete = () => {},
    onError = () => {},
    interval = 2000, // 2秒轮询一次
    maxAttempts = 300 // 最多轮询300次（10分钟）
  } = options

  let attempts = 0
  let pollTimer = null
  let cancelled = false

  const poll = async () => {
    if (cancelled) {
      return
    }

    try {
      attempts++
      
      // 检查最大尝试次数
      if (attempts > maxAttempts) {
        onError(new Error('任务轮询超时，请刷新页面查看状态'))
        return
      }

      // 查询任务状态
      const response = await api.get(`/ai/tasks/${taskId}/`)
      
      if (!response.data.success) {
        onError(new Error(response.data.message || '查询任务状态失败'))
        return
      }

      const taskData = response.data.data
      
      // 调用更新回调
      onUpdate(taskData)

      // 根据任务状态决定下一步操作
      if (taskData.status === TaskStatus.COMPLETED) {
        // 任务完成
        onComplete(taskData)
        return
      } else if (taskData.status === TaskStatus.FAILED) {
        // 任务失败
        onError(new Error(taskData.error_message || '任务处理失败'))
        return
      } else if (taskData.status === TaskStatus.CANCELLED) {
        // 任务已取消
        onError(new Error('任务已取消'))
        return
      } else {
        // 任务还在处理中，继续轮询
        pollTimer = setTimeout(poll, interval)
      }
    } catch (error) {
      if (cancelled) {
        return
      }
      
      console.error('轮询任务状态失败:', error)
      
      // 如果是网络错误，可以继续重试
      if (error.response && error.response.status >= 500) {
        // 服务器错误，延迟后重试
        if (!cancelled) {
          pollTimer = setTimeout(poll, interval * 2)
        }
      } else {
        // 其他错误（如404），直接调用错误回调
        onError(error)
      }
    }
  }

  // 立即开始第一次轮询
  poll()

  // 返回取消函数
  return () => {
    cancelled = true
    if (pollTimer) {
      clearTimeout(pollTimer)
      pollTimer = null
    }
  }
}

/**
 * 检查并轮询历史记录中的处理中任务
 * @param {Array} historyItems - 历史记录列表
 * @param {Object} options - 配置选项，同 pollTaskStatus
 * @returns {Object} { cancelAll: Function } - 取消所有轮询的函数
 */
export function pollPendingTasksInHistory(historyItems, options = {}) {
  const cancellers = []
  
  // 找出所有处理中的任务
  const pendingTasks = historyItems.filter(
    item => [TaskStatus.QUEUED, TaskStatus.PENDING, TaskStatus.PROCESSING].includes(item.status)
  )

  // 为每个处理中的任务启动轮询
  pendingTasks.forEach(item => {
    if (item.task_id) {
      const cancel = pollTaskStatus(item.task_id, {
        ...options,
        onComplete: (taskData) => {
          // 任务完成，刷新历史记录
          if (options.onHistoryUpdate) {
            options.onHistoryUpdate()
          }
          if (options.onComplete) {
            options.onComplete(taskData, item)
          }
        },
        onUpdate: (taskData) => {
          // 更新历史记录中对应项的状态
          const historyItem = historyItems.find(h => h.task_id === item.task_id)
          if (historyItem) {
            historyItem.status = taskData.status
            historyItem.status_display = taskData.status_display
            if (taskData.output_path) {
              historyItem.url = taskData.output_path
            }
          }
          if (options.onUpdate) {
            options.onUpdate(taskData, item)
          }
        }
      })
      cancellers.push(cancel)
    }
  })

  // 返回取消所有轮询的函数
  return {
    cancelAll: () => {
      cancellers.forEach(cancel => cancel())
      cancellers.length = 0
    }
  }
}
