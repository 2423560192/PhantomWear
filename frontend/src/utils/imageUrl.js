/**
 * 图片URL处理工具
 * 用于处理压缩图和高清原图之间的转换
 */

/**
 * 从原图URL获取压缩图URL
 * 压缩图的命名规则：在原文件名中添加 _compressed_v2 后缀
 * @param {string} originalUrl - 原图URL
 * @returns {string} 压缩图URL
 */
export function getCompressedImageUrl(originalUrl) {
  if (!originalUrl) {
    return originalUrl
  }

  // 检查是否已经是压缩图
  if (originalUrl.includes('_compressed')) {
    return originalUrl
  }

  // 尝试生成压缩图URL
  // 支持多种URL格式：
  // 1. /media/path/to/image.png
  // 2. /api/ai/files/extract/path/to/image.png
  // 3. http://domain.com/path/to/image.png
  
  try {
    // 解析URL
    const urlObj = new URL(originalUrl, window.location.origin)
    const pathname = urlObj.pathname
    
    // 提取文件扩展名
    const lastDotIndex = pathname.lastIndexOf('.')
    if (lastDotIndex === -1) {
      return originalUrl // 没有扩展名，直接返回
    }
    
    const extension = pathname.substring(lastDotIndex)
    const pathWithoutExt = pathname.substring(0, lastDotIndex)
    
    // 检查是否已经有压缩后缀
    if (pathWithoutExt.includes('_compressed_v')) {
      return originalUrl
    }
    
    // 生成压缩图URL：在原文件名后添加 _compressed_v2
    const compressedPathname = `${pathWithoutExt}_compressed_v2${extension}`
    urlObj.pathname = compressedPathname
    
    // 返回完整URL（如果是相对路径，返回相对路径）
    if (originalUrl.startsWith('/')) {
      return compressedPathname
    }
    
    return urlObj.toString()
  } catch (error) {
    // URL解析失败，尝试简单的字符串替换
    const lastDotIndex = originalUrl.lastIndexOf('.')
    if (lastDotIndex === -1) {
      return originalUrl
    }
    
    const extension = originalUrl.substring(lastDotIndex)
    const pathWithoutExt = originalUrl.substring(0, lastDotIndex)
    
    if (pathWithoutExt.includes('_compressed_v')) {
      return originalUrl
    }
    
    return `${pathWithoutExt}_compressed_v2${extension}`
  }
}

/**
 * 从压缩图URL获取原图URL
 * @param {string} compressedUrl - 压缩图URL
 * @returns {string} 原图URL
 */
export function getOriginalImageUrl(compressedUrl) {
  if (!compressedUrl) {
    return compressedUrl
  }

  // 检查是否包含压缩后缀
  if (!compressedUrl.includes('_compressed')) {
    return compressedUrl // 已经是原图
  }

  // 移除压缩后缀（支持多种压缩后缀格式）
  // _compressed_v2.png -> .png
  // _compressed_v1.png -> .png
  // _compressed.png -> .png
  return compressedUrl.replace(/_(?:compressed|compressed_v\d+)/, '')
}

