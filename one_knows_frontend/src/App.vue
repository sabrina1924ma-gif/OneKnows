<template>
  <div class="app">
    <header class="header">
      <div class="header-inner">
        <div class="brand">
          <span class="brand-icon">OK</span>
          <h1 class="brand-name">OneKnows</h1>
          <span class="brand-sub">高质量 AI 资讯与个人知识库</span>
        </div>
      </div>
    </header>

    <div class="layout">
      <Sidebar
        :view="currentView"
        :reports="reports"
        :loading="reportsLoading"
        @navigate="onNavigate"
        @open-report="onOpenReport"
      />

      <main class="content">
        <template v-if="currentView === 'feed'">
          <FilterBar
            :filters="filters"
            :sources="sources"
            :categories="categories"
            @update:filters="onFiltersChange"
          />
          <ArticleList
            :articles="articles"
            :loading="loading"
            :error="error"
            @retry="loadArticles"
          />
          <Pagination
            :page="pagination.page"
            :pages="pagination.pages"
            :total="pagination.total"
            @change="onPageChange"
          />
        </template>

        <template v-if="currentView === 'reports'">
          <ReportView
            ref="reportViewRef"
            :reports="reports"
            :loading="reportsLoading"
          />
        </template>
      </main>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, nextTick } from 'vue'
import FilterBar from './components/FilterBar.vue'
import ArticleList from './components/ArticleList.vue'
import Pagination from './components/Pagination.vue'
import Sidebar from './components/Sidebar.vue'
import ReportView from './components/ReportView.vue'
import {
  fetchArticles, fetchSources, fetchCategories, fetchReports,
} from './api/index.js'

const currentView = ref('feed')
const reportViewRef = ref(null)

function onNavigate(view) {
  currentView.value = view
}

async function onOpenReport(dateStr) {
  currentView.value = 'reports'
  await nextTick()
  reportViewRef.value?.selectReport(dateStr)
}

const filters = reactive({
  date_from: null,
  date_to: null,
  source: null,
  category: null,
  keyword: null,
  quality_only: true,
})

const articles = ref([])
const loading = ref(false)
const error = ref('')
const sources = ref([])
const categories = ref([])
const pagination = reactive({
  page: 1, size: 20, total: 0, pages: 1,
})

async function loadArticles() {
  loading.value = true
  error.value = ''
  try {
    const params = {
      page: pagination.page,
      size: pagination.size,
      quality_only: filters.quality_only,
    }
    if (filters.date_from) params.date_from = filters.date_from
    if (filters.date_to) params.date_to = filters.date_to
    if (filters.source) params.source = filters.source
    if (filters.category) params.category = filters.category
    if (filters.keyword) params.keyword = filters.keyword

    const data = await fetchArticles(params)
    articles.value = data.items
    pagination.total = data.total
    pagination.pages = data.pages
    pagination.page = data.page
  } catch (e) {
    error.value = e.response?.data?.detail || e.message || '加载失败'
  } finally {
    loading.value = false
  }
}

function onFiltersChange(newFilters) {
  Object.assign(filters, newFilters)
  pagination.page = 1
  loadArticles()
}

function onPageChange(page) {
  pagination.page = page
  loadArticles()
  window.scrollTo({ top: 0, behavior: 'smooth' })
}

const reports = ref([])
const reportsLoading = ref(false)

async function loadReports() {
  reportsLoading.value = true
  try {
    reports.value = await fetchReports(30)
  } finally {
    reportsLoading.value = false
  }
}

onMounted(() => {
  loadArticles()
  loadReports()
  fetchSources().then(d => { sources.value = d.items || d }).catch(() => {})
  fetchCategories().then(d => { categories.value = d.items || d }).catch(() => {})
})
</script>

<style scoped>
.app { min-height: 100vh; background: #f8fafc; }
.header {
  background: #fff;
  border-bottom: 1px solid #e5e7eb;
  position: sticky;
  top: 0;
  z-index: 100;
}
.header-inner {
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 24px;
  height: 56px;
  display: flex;
  align-items: center;
}
.brand { display: flex; align-items: baseline; gap: 8px; }
.brand-icon { font-size: 12px; font-weight: 800; color: #4f46e5; }
.brand-name { font-size: 20px; font-weight: 800; color: #1f2937; margin: 0; }
.brand-sub { font-size: 12px; color: #9ca3af; }
.layout { display: flex; max-width: 1200px; margin: 0 auto; }
.content { flex: 1; padding: 24px; min-width: 0; }
</style>
