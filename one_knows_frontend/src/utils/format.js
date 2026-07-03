export function formatDate(isoString) {
  if (!isoString) return ''
  const d = new Date(isoString)
  const pad = (n) => String(n).padStart(2, '0')
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`
}

export function formatDateCN(isoString) {
  if (!isoString) return '未知日期'
  const d = new Date(isoString)
  const today = new Date()
  const yesterday = new Date(today)
  yesterday.setDate(yesterday.getDate() - 1)

  const dateStr = formatDate(isoString)
  if (dateStr === formatDate(today.toISOString())) return '今天'
  if (dateStr === formatDate(yesterday.toISOString())) return '昨天'
  return `${d.getMonth() + 1}月${d.getDate()}日`
}

export function formatWeekday(isoString) {
  if (!isoString) return ''
  const days = ['周日', '周一', '周二', '周三', '周四', '周五', '周六']
  return days[new Date(isoString).getDay()]
}

export function truncate(text, maxLen = 120) {
  if (!text) return ''
  if (text.length <= maxLen) return text
  return `${text.slice(0, maxLen)}...`
}

export function qualityColor(score) {
  if (score == null) return '#999'
  if (score >= 30) return '#22c55e'
  if (score >= 20) return '#3b82f6'
  if (score >= 10) return '#f59e0b'
  return '#ef4444'
}

export function qualityLabel(score) {
  if (score == null) return '未评分'
  if (score >= 30) return '精选'
  if (score >= 20) return '优质'
  if (score >= 10) return '普通'
  return '低质'
}

export function markdownToHtml(md) {
  if (!md) return ''

  const html = md
    .replace(/\[([^\]]+)\]\((https?:\/\/[^\s)]+)\)/g, '<a href="$2" target="_blank" rel="noopener">$1</a>')
    .replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>')
    .replace(/\*(.+?)\*/g, '<em>$1</em>')

  return html
    .split('\n\n')
    .map(p => `<p>${p.replace(/\n/g, '<br>')}</p>`)
    .join('')
}
