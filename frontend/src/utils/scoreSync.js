export const SCORE_UPDATED_EVENT = 'score:updated'

/**
 * 触发全局积分更新事件，通知需要同步积分的组件刷新数据
 * @param {object} detail - 可选的事件附加信息，方便调试或统计
 */
export function emitScoreChanged(detail = {}) {
  if (typeof window === 'undefined' || typeof window.dispatchEvent !== 'function') {
    return
  }
  window.dispatchEvent(new CustomEvent(SCORE_UPDATED_EVENT, { detail }))
}

