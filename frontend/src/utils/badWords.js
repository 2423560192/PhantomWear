// 简单的违禁词过滤工具
// 注意：这里只是在前端做基础过滤，真正的风控仍建议在后端实现

// 可以根据需要扩展/从后端拉取
const defaultBadWords = [
  // 示例：请根据实际需要补充
  '傻逼',
  'sb',
  'fuck',
  'shit'
]

/**
 * 将文本中的违禁词替换为等长的 *
 * @param {string} text
 * @param {string[]} extraWords 运行时动态追加的违禁词
 * @returns {string}
 */
export function filterBadWords (text, extraWords = []) {
  if (!text || typeof text !== 'string') return text

  const words = Array.from(new Set([...defaultBadWords, ...extraWords].filter(Boolean)))
  if (!words.length) return text

  let result = text
  for (const word of words) {
    try {
      const escaped = word.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')
      const reg = new RegExp(escaped, 'gi')
      result = result.replace(reg, (match) => '*'.repeat(match.length))
    } catch (e) {
      // 单个词配置异常时不影响整体
      // eslint-disable-next-line no-console
      console.warn('Bad word pattern error:', word, e)
    }
  }
  return result
}



