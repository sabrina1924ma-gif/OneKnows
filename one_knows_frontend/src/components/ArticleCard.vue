<template>
  <div class="article-card" :class="{ 'is-quality': article.is_quality }">
    <div class="card-header">
      <span class="source-badge" v-if="article.source_name">
        {{ article.source_name }}
      </span>
      <span class="quality-badge" :style="{ background: qualityColor(article.quality_score) }">
        {{ qualityLabel(article.quality_score) }}
        <strong v-if="article.quality_score != null">{{ article.quality_score }}</strong>
      </span>
    </div>

    <h3 class="card-title">
      <a :href="article.url" target="_blank" rel="noopener">
        {{ article.title }}
      </a>
    </h3>

    <p class="card-summary" v-if="article.summary">
      {{ truncate(article.summary, 150) }}
    </p>

    <div class="card-footer">
      <div class="keywords" v-if="article.keywords && article.keywords.length">
        <span class="keyword-tag" v-for="kw in article.keywords.slice(0, 6)" :key="kw">
          {{ kw }}
        </span>
      </div>
      <span class="card-time" v-if="article.published_at">
        {{ formatTime(article.published_at) }}
      </span>
    </div>
  </div>
</template>

<script setup>
import { truncate, qualityColor, qualityLabel } from '../utils/format.js'

defineProps({
  article: { type: Object, required: true },
})

function formatTime(isoString) {
  if (!isoString) return ''
  const d = new Date(isoString)
  return d.toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' })
}
</script>

<style scoped>
.article-card {
  background: #fff;
  border: 1px solid #e5e7eb;
  border-radius: 8px;
  padding: 16px 20px;
  transition: box-shadow .15s;
}
.article-card:hover {
  box-shadow: 0 2px 12px rgba(0,0,0,.08);
}
.article-card.is-quality {
  border-left: 3px solid #6366f1;
}
.card-header {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 8px;
}
.source-badge {
  font-size: 12px;
  background: #f3f4f6;
  color: #6b7280;
  padding: 2px 8px;
  border-radius: 4px;
}
.quality-badge {
  font-size: 12px;
  color: #fff;
  padding: 2px 8px;
  border-radius: 4px;
}
.quality-badge strong {
  margin-left: 2px;
}
.card-title {
  font-size: 16px;
  font-weight: 600;
  margin: 0 0 6px;
  line-height: 1.5;
}
.card-title a {
  color: #1f2937;
  text-decoration: none;
}
.card-title a:hover {
  color: #6366f1;
}
.card-summary {
  font-size: 13px;
  color: #6b7280;
  line-height: 1.6;
  margin: 0 0 10px;
}
.card-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
}
.keywords {
  display: flex;
  flex-wrap: wrap;
  gap: 4px;
  flex: 1;
  min-width: 0;
}
.keyword-tag {
  font-size: 11px;
  background: #eef2ff;
  color: #4f46e5;
  padding: 1px 6px;
  border-radius: 3px;
  white-space: nowrap;
}
.card-time {
  font-size: 12px;
  color: #9ca3af;
  white-space: nowrap;
}
</style>
