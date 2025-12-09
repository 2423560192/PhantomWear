/**
 * AI 功能默认配置
 * 注意：所有提示词模板都从后端API获取，不再使用前端硬编码的默认提示词
 */

// 提示词模板名称占位符（具体提示词从后端API获取）
export const BUILTIN_PROMPTS_ENHANCED = {}
export const BUILTIN_PROMPTS_SEAMLESS = {}
export const BUILTIN_PROMPTS_PREMIUM = {}
export const BUILTIN_PROMPTS_ADVANCED = {}
export const EXTRACT_STYLE_PROMPTS = {}

// 输出比例选项
export const OUTPUT_RATIO_OPTIONS = [
  '自动比例',
  '正方图【1:1】',
  '竖着图【2:3】',
  '横着图【3:2】'
]

// 根据图片尺寸自动检测比例标签
export function detectAspectRatioTag(imageFile) {
  return new Promise((resolve) => {
    if (!imageFile) {
      resolve('横着图【3:2】') // 默认返回横图
      return
    }
    
    const img = new Image()
    const url = URL.createObjectURL(imageFile)
    
    img.onload = () => {
      URL.revokeObjectURL(url)
      const width = img.width
      const height = img.height
      const ratio = width / height
      
      // 判断比例
      if (Math.abs(ratio - 1) < 0.1) {
        // 接近 1:1
        resolve('正方图【1:1】')
      } else if (ratio < 1) {
        // 竖向图
        resolve('竖着图【2:3】')
      } else {
        // 横向图
        resolve('横着图【3:2】')
      }
    }
    
    img.onerror = () => {
      URL.revokeObjectURL(url)
      resolve('横着图【3:2】') // 出错时默认返回横图
    }
    
    img.src = url
  })
}

// 在提示词末尾添加比例标签
export function appendRatioTag(prompt, ratioOption) {
  // 如果比例选项中没有【】格式，直接返回原提示词
  const match = ratioOption.match(/【(.+?)】/)
  if (!match) {
    return prompt
  }
  
  const ratioTag = match[0] // 例如：【1:1】
  
  // 移除提示词末尾可能已存在的比例标签
  const cleanPrompt = prompt.replace(/\s*【.+?】\s*$/, '').trim()
  
  // 如果提示词末尾没有该标签，则添加
  if (!cleanPrompt.endsWith(ratioTag)) {
    return `${cleanPrompt} ${ratioTag}`
  }
  
  return cleanPrompt
}


