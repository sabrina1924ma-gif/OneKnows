<template>
  <div class="filter-bar">
    <div class="filter-row">
      <div class="filter-group">
        <label class="filter-label">日期</label>
        <div class="date-range">
          <input
            type="date"
            :value="filters.date_from"
            @input="$emit('update:filters', { ...filters, date_from: $event.target.value || null })"
            class="date-input"
          />
          <span class="date-sep">至</span>
          <input
            type="date"
            :value="filters.date_to"
            @input="$emit('update:filters', { ...filters, date_to: $event.target.value || null })"
            class="date-input"
          />
        </div>
      </div>

      <div class="filter-group" v-if="sources.length">
        <label class="filter-label">来源</label>
        <select
          :value="filters.source"
          @change="$emit('update:filters', { ...filters, source: $event.target.value || null })"
          class="filter-select"
        >
          <option value="">全部来源</option>
          <option v-for="s in sources" :key="s.slug" :value="s.slug">
            {{ s.name }} ({{ s.article_count ?? 0 }})
          </option>
        </select>
      </div>

      <div class="filter-group" v-if="categories.length">
        <label class="filter-label">分类</label>
        <select
          :value="filters.category"
          @change="$emit('update:filters', { ...filters, category: $event.target.value || null })"
          class="filter-select"
        >
          <option value="">全部分类</option>
          <option v-for="c in categories" :key="c.slug" :value="c.slug">
            {{ c.name }} ({{ c.article_count ?? 0 }})
          </option>
        </select>
      </div>

      <div class="filter-group">
        <label class="filter-label">关键词</label>
        <input
          type="text"
          :value="filters.keyword"
          @input="onKeywordInput"
          placeholder="搜索关键词..."
          class="filter-input"
        />
      </div>

      <div class="filter-group filter-check">
        <label class="filter-checkbox">
          <input
            type="checkbox"
            :checked="filters.quality_only"
            @change="$emit('update:filters', { ...filters, quality_only: $event.target.checked })"
          />
          <span>仅高质量</span>
        </label>
      </div>
    </div>

    <div class="active-filters" v-if="activeCount > 0">
      <span class="active-label">筛选</span>
      <span class="filter-tag" v-if="filters.date_from">
        {{ filters.date_from }} 起
        <button @click="$emit('update:filters', { ...filters, date_from: null })">&times;</button>
      </span>
      <span class="filter-tag" v-if="filters.date_to">
        至 {{ filters.date_to }}
        <button @click="$emit('update:filters', { ...filters, date_to: null })">&times;</button>
      </span>
      <span class="filter-tag" v-if="filters.source">
        来源: {{ filters.source }}
        <button @click="$emit('update:filters', { ...filters, source: null })">&times;</button>
      </span>
      <span class="filter-tag" v-if="filters.category">
        分类: {{ filters.category }}
        <button @click="$emit('update:filters', { ...filters, category: null })">&times;</button>
      </span>
      <span class="filter-tag" v-if="filters.keyword">
        关键词: {{ filters.keyword }}
        <button @click="$emit('update:filters', { ...filters, keyword: null })">&times;</button>
      </span>
      <button class="clear-all" @click="clearAll">清除全部</button>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  filters: { type: Object, required: true },
  sources: { type: Array, default: () => [] },
  categories: { type: Array, default: () => [] },
})

const emit = defineEmits(['update:filters'])

let keywordTimer = null

function onKeywordInput(e) {
  clearTimeout(keywordTimer)
  const val = e.target.value
  keywordTimer = setTimeout(() => {
    emit('update:filters', { ...props.filters, keyword: val || null })
  }, 400)
}

const activeCount = computed(() => {
  const f = props.filters
  return [f.date_from, f.date_to, f.source, f.category, f.keyword].filter(Boolean).length
})

function clearAll() {
  emit('update:filters', {
    ...props.filters,
    date_from: null,
    date_to: null,
    source: null,
    category: null,
    keyword: null,
  })
}
</script>

<style scoped>
.filter-bar { background: #fff; border: 1px solid #e5e7eb; border-radius: 8px; padding: 16px 20px; margin-bottom: 20px; }
.filter-row { display: flex; flex-wrap: wrap; gap: 16px; align-items: flex-end; }
.filter-group { display: flex; flex-direction: column; gap: 4px; min-width: 140px; }
.filter-label { font-size: 12px; color: #6b7280; font-weight: 600; text-transform: uppercase; }
.filter-input, .filter-select, .date-input { padding: 6px 10px; border: 1px solid #d1d5db; border-radius: 6px; font-size: 13px; background: #f9fafb; outline: none; }
.filter-input:focus, .filter-select:focus, .date-input:focus { border-color: #6366f1; box-shadow: 0 0 0 2px rgba(99,102,241,.15); }
.date-range { display: flex; align-items: center; gap: 6px; }
.date-input { width: 130px; }
.date-sep { font-size: 13px; color: #9ca3af; }
.filter-check { justify-content: flex-end; }
.filter-checkbox { display: flex; align-items: center; gap: 6px; font-size: 13px; color: #374151; cursor: pointer; }
.filter-checkbox input { margin: 0; }
.active-filters { margin-top: 12px; padding-top: 12px; border-top: 1px solid #f3f4f6; display: flex; flex-wrap: wrap; align-items: center; gap: 6px; }
.active-label { font-size: 12px; color: #9ca3af; margin-right: 4px; }
.filter-tag { font-size: 12px; background: #eef2ff; color: #4f46e5; padding: 2px 8px; border-radius: 4px; display: flex; align-items: center; gap: 4px; }
.filter-tag button { background: none; border: none; color: #818cf8; cursor: pointer; font-size: 14px; padding: 0; line-height: 1; }
.filter-tag button:hover { color: #4f46e5; }
.clear-all { font-size: 12px; background: none; border: none; color: #ef4444; cursor: pointer; padding: 2px 6px; }
.clear-all:hover { text-decoration: underline; }
</style>
