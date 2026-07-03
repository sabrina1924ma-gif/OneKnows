import axios from 'axios'

const api = axios.create({
  baseURL: '/api/v1',
  timeout: 15000,
})

// ===== 囩珷 =====
export async function fetchArticles(params = {}) {
  const { data } = await api.get('/articles', { params })
  return data
}

export async function searchArticles(q, page = 1, size = 20) {
  const { data } = await api.get('/articles/search', { params: { q, page, size } })
  return data
}

// ===== 淇℃伅婧?=====
export async function fetchSources() {
  const { data } = await api.get('/sources')
  return data
}

// ===== 鍒嗙被 =====
export async function fetchCategories() {
  const { data } = await api.get('/stats/categories')
  return data
}

// ===== 缁熻 =====
export async function fetchStats() {
  const { data } = await api.get('/stats')
  return data
}

// ===== 鏃ユ姤 =====
export async function fetchReports(limit = 30) {
  const { data } = await api.get('/daily-reports', { params: { limit } })
  return data
}

export async function fetchLatestReport() {
  const { data } = await api.get('/daily-reports/latest')
  return data
}

export async function fetchReportByDate(dateStr) {
  const { data } = await api.get(`/daily-reports/${dateStr}`)
  return data
}

export default api
