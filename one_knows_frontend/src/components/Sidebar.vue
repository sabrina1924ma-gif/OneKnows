<template>
  <aside class="sidebar" :class="{ collapsed: collapsed }">
    <button class="sidebar-toggle" @click="collapsed = !collapsed" :title="collapsed ? '展开' : '收起'">
      {{ collapsed ? '>' : '<' }}
    </button>

    <div class="sidebar-section" v-if="!collapsed">
      <h3 class="sidebar-title">导航</h3>
      <nav class="sidebar-nav">
        <a
          href="#"
          :class="{ active: view === 'feed' }"
          @click.prevent="$emit('navigate', 'feed')"
          class="nav-item"
        >
          <span>信息流</span>
        </a>
        <a
          href="#"
          :class="{ active: view === 'reports' }"
          @click.prevent="$emit('navigate', 'reports')"
          class="nav-item"
        >
          <span>日报</span>
        </a>
      </nav>
    </div>

    <div class="sidebar-section" v-if="!collapsed && view === 'feed'">
      <h3 class="sidebar-title">
        日报
        <a href="#" class="view-all" @click.prevent="$emit('navigate', 'reports')">全部</a>
      </h3>
      <div v-if="loading" class="sidebar-loading">加载中...</div>
      <div v-else class="report-list">
        <a
          v-for="r in reports.slice(0, 7)"
          :key="r.id"
          href="#"
          class="report-item"
          @click.prevent="$emit('open-report', r.report_date)"
        >
          <span class="report-date">{{ formatReportDate(r.report_date) }}</span>
          <span class="report-count">{{ r.article_count }} 篇</span>
        </a>
        <div v-if="reports.length === 0" class="sidebar-empty">暂无日报</div>
      </div>
    </div>
  </aside>
</template>

<script setup>
import { ref } from 'vue'

defineProps({
  view: { type: String, default: 'feed' },
  reports: { type: Array, default: () => [] },
  loading: { type: Boolean, default: false },
})

defineEmits(['navigate', 'open-report'])

const collapsed = ref(false)

function formatReportDate(dateStr) {
  if (!dateStr) return ''
  const parts = dateStr.split('-')
  return `${parts[1]}/${parts[2]}`
}
</script>

<style scoped>
.sidebar {
  width: 220px;
  background: #fff;
  border-right: 1px solid #e5e7eb;
  padding: 16px 0;
  position: sticky;
  top: 56px;
  height: calc(100vh - 56px);
  overflow-y: auto;
  transition: width .2s;
  flex-shrink: 0;
}
.sidebar.collapsed { width: 40px; }
.sidebar-toggle {
  display: block;
  margin: 0 8px 8px auto;
  background: transparent;
  border: 0;
  color: #9ca3af;
  cursor: pointer;
  font-size: 13px;
}
.sidebar-toggle:hover { color: #6b7280; }
.sidebar-section { padding: 0 16px; margin-bottom: 20px; }
.sidebar-title {
  font-size: 11px;
  font-weight: 700;
  color: #9ca3af;
  text-transform: uppercase;
  letter-spacing: .5px;
  margin-bottom: 8px;
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.sidebar-nav { display: flex; flex-direction: column; gap: 2px; }
.nav-item {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px 12px;
  border-radius: 6px;
  font-size: 14px;
  color: #374151;
  text-decoration: none;
  transition: background .1s;
}
.nav-item:hover { background: #f3f4f6; }
.nav-item.active { background: #eef2ff; color: #4f46e5; font-weight: 600; }
.view-all { font-size: 11px; color: #6366f1; text-decoration: none; font-weight: 500; }
.view-all:hover { text-decoration: underline; }
.sidebar-loading, .sidebar-empty { font-size: 13px; color: #9ca3af; padding: 8px 0; }
.report-list { display: flex; flex-direction: column; gap: 2px; }
.report-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 6px 8px;
  border-radius: 4px;
  font-size: 13px;
  color: #374151;
  text-decoration: none;
  transition: background .1s;
}
.report-item:hover { background: #f3f4f6; }
.report-date { font-weight: 500; }
.report-count { font-size: 11px; color: #9ca3af; }
</style>
