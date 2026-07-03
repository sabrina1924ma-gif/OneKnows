<template>
  <div class="pagination" v-if="pages > 1">
    <button
      class="page-btn"
      :disabled="page <= 1"
      @click="$emit('change', page - 1)"
    >
      上一页
    </button>

    <template v-for="p in visiblePages" :key="p">
      <span v-if="p === '...'" class="page-ellipsis">...</span>
      <button
        v-else
        class="page-btn"
        :class="{ active: p === page }"
        @click="$emit('change', p)"
      >
        {{ p }}
      </button>
    </template>

    <button
      class="page-btn"
      :disabled="page >= pages"
      @click="$emit('change', page + 1)"
    >
      下一页
    </button>

    <span class="page-info">共 {{ total }} 条，{{ pages }} 页</span>
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  page: { type: Number, required: true },
  pages: { type: Number, required: true },
  total: { type: Number, required: true },
})

defineEmits(['change'])

const visiblePages = computed(() => {
  const p = props.page
  const total = props.pages
  const pages = []

  if (total <= 7) {
    for (let i = 1; i <= total; i++) pages.push(i)
    return pages
  }

  pages.push(1)
  if (p > 3) pages.push('...')

  const start = Math.max(2, p - 1)
  const end = Math.min(total - 1, p + 1)
  for (let i = start; i <= end; i++) pages.push(i)

  if (p < total - 2) pages.push('...')
  pages.push(total)

  return pages
})
</script>

<style scoped>
.pagination { display: flex; align-items: center; justify-content: center; gap: 6px; padding: 24px 0; }
.page-btn {
  padding: 6px 14px;
  border: 1px solid #d1d5db;
  background: #fff;
  color: #374151;
  border-radius: 6px;
  font-size: 13px;
  cursor: pointer;
  transition: all .15s;
}
.page-btn:hover:not(:disabled) { border-color: #6366f1; color: #6366f1; }
.page-btn.active { background: #6366f1; border-color: #6366f1; color: #fff; }
.page-btn:disabled { opacity: .4; cursor: default; }
.page-ellipsis { padding: 0 4px; color: #9ca3af; }
.page-info { margin-left: 12px; font-size: 13px; color: #9ca3af; }
</style>
