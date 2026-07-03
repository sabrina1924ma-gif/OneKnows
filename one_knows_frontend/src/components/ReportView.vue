<template>
  <div class="report-view">
    <div v-if="!selectedReport" class="report-list-view">
      <h2 class="page-title">日报</h2>
      <p class="page-subtitle">AI 技术动态每日汇总</p>

      <div v-if="loading" class="loading">加载中...</div>
      <div v-else-if="reports.length === 0" class="empty">暂无日报，请先运行采集任务</div>

      <div v-else class="report-grid">
        <div
          v-for="r in reports"
          :key="r.id"
          class="report-card"
          @click="openReport(r)"
        >
          <div class="report-card-header">
            <span class="report-card-date">{{ r.report_date }}</span>
            <span class="report-card-count">{{ r.article_count }} 篇文章</span>
          </div>
          <h3 class="report-card-title">{{ r.title }}</h3>
          <p class="report-card-preview">{{ truncate(r.content, 100) }}</p>
        </div>
      </div>
    </div>

    <div v-else class="report-detail">
      <button class="back-btn" @click="selectedReport = null">
        返回日报列表
      </button>

      <div class="report-header">
        <span class="report-badge">日报</span>
        <span class="report-date-full">{{ selectedReport.report_date }}</span>
        <span class="report-meta">{{ selectedReport.article_count }} 篇文章</span>
      </div>

      <div class="view-toggle">
        <button
          :class="{ active: viewMode === 'report' }"
          @click="viewMode = 'report'"
        >日报原文</button>
        <button
          :class="{ active: viewMode === 'score-sort' }"
          @click="switchToScoreSort"
        >按分数排序</button>
      </div>

      <template v-if="viewMode === 'report'">
        <h2 class="report-title">{{ selectedReport.title }}</h2>
        <div class="report-content" v-html="renderedContent"></div>
        <div class="report-footer" v-if="selectedReport.generated_at">
          生成时间: {{ formatDateTime(selectedReport.generated_at) }}
        </div>
      </template>

      <template v-else>
        <div v-if="scoreSortLoading" class="loading">加载文章中...</div>
        <div v-else class="score-sort-list">
          <div
            v-for="a in scoreSortedArticles"
            :key="a.id"
            class="score-article"
          >
            <span class="score-badge" :style="{ background: qualityColor(a.quality_score) }">
              {{ a.quality_score ?? '-' }}
            </span>
            <div class="score-article-body">
              <a :href="a.url" target="_blank" rel="noopener" class="score-article-title">
                {{ a.title }}
              </a>
              <div class="score-article-meta">
                <span v-if="a.source_name" class="score-source">{{ a.source_name }}</span>
                <span v-if="a.categories?.length" class="score-cats">
                  {{ a.categories.join(' / ') }}
                </span>
              </div>
            </div>
          </div>
          <div v-if="scoreSortedArticles.length === 0 && !scoreSortLoading" class="empty">
            该日期暂无文章
          </div>
        </div>
      </template>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { truncate, markdownToHtml, qualityColor } from '../utils/format.js'
import { fetchArticles } from '../api/index.js'

const props = defineProps({
  reports: { type: Array, default: () => [] },
  loading: { type: Boolean, default: false },
})

const selectedReport = ref(null)
const viewMode = ref('report')
const scoreSortedArticles = ref([])
const scoreSortLoading = ref(false)

defineExpose({
  selectReport(dateStr) {
    const found = props.reports.find(r => r.report_date === dateStr)
    if (found) openReport(found)
  },
})

function openReport(report) {
  selectedReport.value = report
  viewMode.value = 'report'
  scoreSortedArticles.value = []
}

const renderedContent = computed(() => {
  if (!selectedReport.value?.content) return '<p>暂无内容</p>'
  return markdownToHtml(selectedReport.value.content)
})

function formatDateTime(isoString) {
  if (!isoString) return ''
  return new Date(isoString).toLocaleString('zh-CN')
}

async function switchToScoreSort() {
  viewMode.value = 'score-sort'
  if (scoreSortedArticles.value.length > 0) return

  scoreSortLoading.value = true
  try {
    const date = selectedReport.value.report_date
    const data = await fetchArticles({
      date_from: date,
      date_to: date,
      quality_only: false,
      size: 100,
    })
    scoreSortedArticles.value = [...data.items].sort(
      (a, b) => (b.quality_score ?? 0) - (a.quality_score ?? 0)
    )
  } catch {
    scoreSortedArticles.value = []
  } finally {
    scoreSortLoading.value = false
  }
}
</script>

<style scoped>
.report-view { padding: 0; }
.page-title { font-size: 24px; font-weight: 800; color: #1f2937; margin: 0 0 4px; }
.page-subtitle { font-size: 14px; color: #9ca3af; margin: 0 0 24px; }
.loading, .empty { text-align: center; padding: 60px 20px; color: #6b7280; }
.report-grid { display: flex; flex-direction: column; gap: 12px; }
.report-card {
  background: #fff; border: 1px solid #e5e7eb; border-radius: 8px;
  padding: 16px 20px; cursor: pointer; transition: box-shadow .15s;
}
.report-card:hover { box-shadow: 0 2px 12px rgba(0,0,0,.08); }
.report-card-header { display: flex; justify-content: space-between; margin-bottom: 6px; }
.report-card-date { font-size: 14px; font-weight: 600; color: #6366f1; }
.report-card-count { font-size: 12px; color: #9ca3af; }
.report-card-title { font-size: 16px; font-weight: 700; color: #1f2937; margin: 0 0 4px; }
.report-card-preview { font-size: 13px; color: #6b7280; margin: 0; line-height: 1.6; }
.back-btn { background: none; border: none; color: #6366f1; cursor: pointer; font-size: 14px; padding: 0; margin-bottom: 12px; }
.back-btn:hover { text-decoration: underline; }
.report-header { display: flex; align-items: center; gap: 10px; margin-bottom: 8px; }
.report-badge { font-size: 12px; background: #eef2ff; color: #4f46e5; padding: 2px 10px; border-radius: 4px; }
.report-date-full { font-size: 14px; font-weight: 600; color: #374151; }
.report-meta { font-size: 13px; color: #9ca3af; }
.view-toggle { display: flex; gap: 4px; margin-bottom: 20px; background: #f3f4f6; border-radius: 6px; padding: 3px; width: fit-content; }
.view-toggle button { padding: 5px 14px; border: none; background: transparent; border-radius: 4px; font-size: 13px; color: #6b7280; cursor: pointer; transition: all .15s; }
.view-toggle button.active { background: #fff; color: #1f2937; font-weight: 600; box-shadow: 0 1px 2px rgba(0,0,0,.06); }
.view-toggle button:hover:not(.active) { color: #374151; }
.report-title { font-size: 22px; font-weight: 800; color: #1f2937; margin: 0 0 20px; }
.report-content { font-size: 15px; line-height: 1.8; color: #374151; }
.report-content :deep(p) { margin-bottom: 14px; }
.report-content :deep(a) { color: #4f46e5; }
.report-footer { margin-top: 32px; padding-top: 16px; border-top: 1px solid #e5e7eb; font-size: 13px; color: #9ca3af; }
.score-sort-list { display: flex; flex-direction: column; gap: 8px; }
.score-article { display: flex; align-items: flex-start; gap: 12px; background: #fff; border: 1px solid #e5e7eb; border-radius: 8px; padding: 12px 16px; transition: box-shadow .1s; }
.score-article:hover { box-shadow: 0 1px 6px rgba(0,0,0,.06); }
.score-badge { flex-shrink: 0; width: 36px; height: 24px; line-height: 24px; text-align: center; border-radius: 4px; font-size: 12px; color: #fff; font-weight: 700; }
.score-article-body { min-width: 0; }
.score-article-title { font-size: 14px; font-weight: 600; color: #1f2937; text-decoration: none; display: block; line-height: 1.5; }
.score-article-title:hover { color: #4f46e5; }
.score-article-meta { display: flex; gap: 12px; margin-top: 4px; font-size: 12px; color: #9ca3af; }
</style>
