// 反爬虫工具 - 禁用右键、文本选择、开发者工具等

/**
 * 禁用右键菜单
 */
function disableContextMenu() {
  // 在捕获阶段拦截，确保优先处理
  document.addEventListener('contextmenu', (e) => {
    e.preventDefault()
    e.stopPropagation()
    return false
  }, true)
  
  // 在 window 上也绑定
  window.addEventListener('contextmenu', (e) => {
    e.preventDefault()
    e.stopPropagation()
    return false
  }, true)
  
  // 也禁用鼠标右键按下事件（捕获阶段）
  document.addEventListener('mousedown', (e) => {
    if (e.button === 2) { // 右键
      e.preventDefault()
      e.stopPropagation()
      return false
    }
  }, true)
  
  window.addEventListener('mousedown', (e) => {
    if (e.button === 2) { // 右键
      e.preventDefault()
      e.stopPropagation()
      return false
    }
  }, true)
  
  // 禁用右键抬起事件
  document.addEventListener('mouseup', (e) => {
    if (e.button === 2) { // 右键
      e.preventDefault()
      e.stopPropagation()
      return false
    }
  }, true)
  
  window.addEventListener('mouseup', (e) => {
    if (e.button === 2) { // 右键
      e.preventDefault()
      e.stopPropagation()
      return false
    }
  }, true)
}

/**
 * 检查目标元素是否为可编辑元素
 */
function isEditableElement(target) {
  if (!target) return false
  return (
    target.tagName === 'INPUT' ||
    target.tagName === 'TEXTAREA' ||
    target.isContentEditable ||
    target.closest('input, textarea, [contenteditable="true"]')
  )
}

/**
 * 禁用文本选择和复制
 */
function disableTextSelection() {
  // 禁用选择（但允许输入框）
  document.addEventListener('selectstart', (e) => {
    if (!isEditableElement(e.target)) {
      e.preventDefault()
      return false
    }
  })
  
  // 禁用拖拽
  document.addEventListener('dragstart', (e) => {
    if (!isEditableElement(e.target)) {
      e.preventDefault()
      return false
    }
  })
  
  // 禁用复制（但允许输入框）
  document.addEventListener('copy', (e) => {
    if (!isEditableElement(e.target)) {
      e.preventDefault()
      return false
    }
  })
  
  // 禁用剪切（但允许输入框）
  document.addEventListener('cut', (e) => {
    if (!isEditableElement(e.target)) {
      e.preventDefault()
      return false
    }
  })
  
  // 禁用粘贴（但允许输入框）
  document.addEventListener('paste', (e) => {
    if (!isEditableElement(e.target)) {
      e.preventDefault()
      return false
    }
  })
  
  // 通过CSS禁用文本选择（但允许输入框和文本域选择）
  const style = document.createElement('style')
  style.textContent = `
    * {
      -webkit-user-select: none !important;
      -moz-user-select: none !important;
      -ms-user-select: none !important;
      user-select: none !important;
      -webkit-touch-callout: none !important;
      -webkit-tap-highlight-color: transparent !important;
    }
    input, textarea, [contenteditable="true"] {
      -webkit-user-select: text !important;
      -moz-user-select: text !important;
      -ms-user-select: text !important;
      user-select: text !important;
    }
  `
  document.head.appendChild(style)
}

/**
 * 禁用开发者工具快捷键
 */
function disableDevTools() {
  document.addEventListener('keydown', (e) => {
    // F12 - 开发者工具
    if (e.key === 'F12' || e.keyCode === 123) {
      e.preventDefault()
      return false
    }
    
    // Ctrl+Shift+I (Windows/Linux) - 开发者工具
    // Cmd+Option+I (Mac)
    if ((e.ctrlKey || e.metaKey) && e.shiftKey && (e.key === 'I' || e.keyCode === 73)) {
      e.preventDefault()
      return false
    }
    
    // Ctrl+Shift+C (Windows/Linux) - 检查元素
    // Cmd+Option+C (Mac)
    if ((e.ctrlKey || e.metaKey) && e.shiftKey && (e.key === 'C' || e.keyCode === 67)) {
      e.preventDefault()
      return false
    }
    
    // Ctrl+Shift+J (Chrome控制台)
    if ((e.ctrlKey || e.metaKey) && e.shiftKey && (e.key === 'J' || e.keyCode === 74)) {
      e.preventDefault()
      return false
    }
    
    // Ctrl+U (查看源代码)
    if ((e.ctrlKey || e.metaKey) && (e.key === 'u' || e.keyCode === 85)) {
      e.preventDefault()
      return false
    }
    
    // Ctrl+S (保存页面)
    if ((e.ctrlKey || e.metaKey) && (e.key === 's' || e.keyCode === 83)) {
      e.preventDefault()
      return false
    }
    
    // Ctrl+P (打印)
    if ((e.ctrlKey || e.metaKey) && (e.key === 'p' || e.keyCode === 80)) {
      e.preventDefault()
      return false
    }
    
    // Ctrl+Shift+P (命令面板)
    if ((e.ctrlKey || e.metaKey) && e.shiftKey && (e.key === 'P' || e.keyCode === 80)) {
      e.preventDefault()
      return false
    }
  }, true) // 使用捕获阶段，确保优先拦截
}

/**
 * 检测并阻止开发者工具打开
 */
function detectDevTools() {
  let devtools = false
  const element = new Image()
  
  Object.defineProperty(element, 'id', {
    get: function() {
      devtools = true
    }
  })
  
  setInterval(() => {
    devtools = false
    if (devtools) {
      // 可以在这里添加更多阻止逻辑，比如跳转或清空页面
      document.body.innerHTML = '<h1 style="text-align: center; margin-top: 50vh;">禁止使用开发者工具！</h1>'
    }
  }, 1000)
}

/**
 * 禁用图片拖拽
 */
function disableImageDrag() {
  document.addEventListener('dragstart', (e) => {
    if (e.target.tagName === 'IMG') {
      e.preventDefault()
      return false
    }
  }, true)
  
  // 禁用图片保存
  document.addEventListener('contextmenu', (e) => {
    if (e.target.tagName === 'IMG') {
      e.preventDefault()
      return false
    }
  }, true)
}

/**
 * 禁用截图工具（尽可能增加难度）
 */
function disableScreenshot() {
  // 禁用 PrintScreen 键
  document.addEventListener('keydown', (e) => {
    // PrintScreen 键
    if (e.key === 'PrintScreen' || e.keyCode === 44) {
      e.preventDefault()
      e.stopPropagation()
      return false
    }
    
    // Alt + PrintScreen
    if (e.altKey && (e.key === 'PrintScreen' || e.keyCode === 44)) {
      e.preventDefault()
      e.stopPropagation()
      return false
    }
    
    // Windows + Shift + S (Windows截图工具)
    if (e.key === 's' && e.shiftKey && (e.metaKey || e.ctrlKey)) {
      // 注意：无法完全阻止系统级快捷键，但可以增加提示
      console.warn('截图功能已被禁用')
    }
  }, true)
  
  // 检测剪贴板操作（防止截图后粘贴）
  document.addEventListener('paste', (e) => {
    // 可以在这里添加检测逻辑，但可能影响正常的粘贴功能
    // 暂时不阻止，避免影响用户体验
  }, true)
  
  // 添加水印层（视觉防护）
  addWatermark()
}

/**
 * 添加水印层（视觉防护，增加截图难度）
 * 注意：水印非常轻微，不会明显影响用户体验，但会在截图中留下痕迹
 */
function addWatermark() {
  // 等待DOM加载完成
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', () => {
      createWatermark()
    })
  } else {
    createWatermark()
  }
}

function createWatermark() {
  // 创建水印容器（非常轻微，几乎不可见但会在截图中留下痕迹）
  const watermark = document.createElement('div')
  watermark.id = 'anti-screenshot-watermark'
  watermark.style.cssText = `
    position: fixed;
    top: 0;
    left: 0;
    width: 100%;
    height: 100%;
    pointer-events: none;
    z-index: 999999;
    background: repeating-linear-gradient(
      45deg,
      transparent,
      transparent 200px,
      rgba(0, 0, 0, 0.01) 200px,
      rgba(0, 0, 0, 0.01) 400px
    );
    user-select: none;
    opacity: 0.3;
  `
  
  document.body.appendChild(watermark)
  
  // 定期轻微移动水印位置（增加去除难度，但移动幅度很小）
  setInterval(() => {
    if (watermark.parentNode) {
      const random = (Math.random() * 2 - 1) * 0.5 // 非常小的移动
      watermark.style.transform = `translate(${random}px, ${random}px)`
    }
  }, 2000)
}

/**
 * 禁用图片复制
 */
function disableImageCopy() {
  // 禁用图片的复制操作
  document.addEventListener('copy', (e) => {
    const selection = window.getSelection()
    if (selection && selection.toString().length > 0) {
      // 允许文本复制，但阻止图片复制
      const range = selection.getRangeAt(0)
      const container = range.commonAncestorContainer
      if (container.nodeType === Node.ELEMENT_NODE) {
        const img = container.querySelector('img') || (container.tagName === 'IMG' ? container : null)
        if (img) {
          e.preventDefault()
          e.stopPropagation()
          return false
        }
      }
    }
  }, true)
  
  // 禁用图片选择
  document.addEventListener('selectstart', (e) => {
    if (e.target.tagName === 'IMG') {
      e.preventDefault()
      return false
    }
  }, true)
}

/**
 * 禁用控制台输出（部分）
 */
function disableConsole() {
  // 重写console方法（可选，可能影响调试）
  // 注意：这可能会影响正常的功能调试，建议在开发环境禁用
  if (import.meta.env.PROD) {
    const noop = () => {}
    const methods = ['log', 'debug', 'info', 'warn', 'error', 'table', 'trace']
    methods.forEach(method => {
      console[method] = noop
    })
  }
}

/**
 * 初始化所有反爬措施
 */
export function initAntiCrawl() {
  // 默认启用（可以在需要时通过环境变量禁用）
  // 如果需要在开发环境禁用，可以设置 VITE_DISABLE_ANTI_CRAWL=true
  const disableAntiCrawl = import.meta.env.VITE_DISABLE_ANTI_CRAWL === 'true'
  
  if (!disableAntiCrawl) {
    // 立即执行，不等待 DOM 加载
    disableContextMenu()
    disableTextSelection()
    disableDevTools()
    disableImageDrag()
    disableScreenshot()
    disableImageCopy()
    // detectDevTools() // 可选：检测开发者工具（可能影响性能）
    // disableConsole() // 可选：禁用控制台（可能影响调试）
  }
}

export default {
  initAntiCrawl
}

