<template>
  <div class="article-list">
    <div v-if="loading" class="loading">
      <div class="spinner"></div>
      <p>加载中...</p>
    </div>

    <div v-else-if="error" class="error">
      <p>加载失败: {{ error }}</p>
      <button @click="$emit('retry')" class="btn-retry">重试</button>
    </div>

    <div v-else-if="articles.length === 0" class="empty">
      <p>暂无文章</p>
      <p class="empty-hint">尝试调整筛选条件或日期范围</p>
    </div>

    <template v-else>
      <div class="date-group" v-for="group in groupedArticles" :key="group.date">
        <div class="date-header">
          <span class="date-label">{{ group.label }}</span>
          <span class="date-weekday">{{ group.weekday }}</span>
          <span class="date-count">{{ group.items.length }} 篇</span>
        </div>
        <ArticleCard
          v-for="article in group.items"
          :key="article.id"
          :article="article"
        />
      </div>
    </template>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import ArticleCard from './ArticleCard.vue'
import { formatDate, formatDateCN, formatWeekday } from '../utils/format.js'

const props = defineProps({
  articles: { type: Array, default: () => [] },
  loading: { type: Boolean, default: false },
  error: { type: String, default: '' },
})

defineEmits(['retry'])

const groupedArticles = computed(() => {
  const groups = {}
  for (const article of props.articles) {
    const date = formatDate(article.published_at) || 'unknown'
    if (!groups[date]) groups[date] = []
    groups[date].push(article)
  }
  return Object.entries(groups).map(([date, items]) => ({
    date,
    label: formatDateCN(items[0].published_at),
    weekday: formatWeekday(items[0].published_at),
    items,
  }))
})
</script>

<style scoped>
.article-list { display: flex; flex-direction: column; gap: 24px; }
.loading, .error, .empty { text-align: center; padding: 60px 20px; color: #6b7280; }
.spinner {
  width: 32px;
  height: 32px;
  border: 3px solid #e5e7eb;
  border-top-color: #6366f1;
  border-radius: 50%;
  animation: spin .6s linear infinite;
  margin: 0 auto 12px;
}
@keyframes spin { to { transform: rotate(360deg); } }
.empty-hint { font-size: 13px; color: #9ca3af; margin-top: 4px; }
.btn-retry {
  margin-top: 12px;
  padding: 6px 20px;
  background: #6366f1;
  color: #fff;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  font-size: 14px;
}
.btn-retry:hover { background: #4f46e5; }
.date-group { display: flex; flex-direction: column; gap: 12px; }
.date-header { display: flex; align-items: baseline; gap: 10px; padding-bottom: 8px; border-bottom: 1px solid #f3f4f6; }
.date-label { font-size: 18px; font-weight: 700; color: #1f2937; }
.date-weekday { font-size: 13px; color: #9ca3af; }
.date-count { font-size: 13px; color: #6b7280; margin-left: auto; }
</style>
