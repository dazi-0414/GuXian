<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { getAllStocks } from '../api/index.js'

const router = useRouter()
const query = ref('')
const results = ref([])
const allStocks = ref([])
const loaded = ref(false)

onMounted(async () => {
  try {
    const res = await getAllStocks()
    allStocks.value = res.data || []
  } catch (e) {
    console.error(e)
  } finally {
    loaded.value = true
  }
})

function doSearch() {
  const q = query.value.trim().toUpperCase()
  if (!q) { results.value = []; return }
  results.value = allStocks.value.filter(s =>
    s.code.includes(q) || s.name.includes(q)
  ).slice(0, 30)
}

function goStock(code) {
  router.push(`/stock/${code}`)
}
</script>

<template>
  <div class="search-page">
    <h2>🔍 搜索股票</h2>
    <div class="search-box">
      <input
        v-model="query"
        placeholder="输入股票代码或名称，如 000001 或 平安"
        @input="doSearch"
        class="search-input"
      />
    </div>
    <div v-if="!loaded" class="loading">加载中...</div>
    <div v-else-if="results.length === 0 && query" class="empty">
      没有找到匹配的股票
    </div>
    <div v-else class="results">
      <div
        v-for="s in results"
        :key="s.code"
        class="result-item"
        @click="goStock(s.code)"
      >
        <div class="ri-left">
          <div class="ri-name">{{ s.name }}</div>
          <div class="ri-code">{{ s.code }}</div>
        </div>
        <div class="ri-right">
          <div class="ri-price">{{ s.price?.toFixed(2) }}</div>
          <div :class="['ri-change', (s.change_pct || 0) >= 0 ? 'up' : 'down']">
            {{ (s.change_pct || 0) >= 0 ? '+' : '' }}{{ s.change_pct?.toFixed(2) }}%
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.search-page { max-width: 640px; margin: 0 auto; }
h2 { font-size: 24px; margin-bottom: 20px; }
.search-box { margin-bottom: 20px; }
.search-input { width: 100%; padding: 14px 18px; font-size: 16px; border: 2px solid #e0e0e0; border-radius: 10px; outline: none; transition: border-color 0.2s; }
.search-input:focus { border-color: #4fc3f7; }
.loading, .empty { text-align: center; color: #999; padding: 40px; }
.results { background: white; border-radius: 10px; box-shadow: 0 1px 4px rgba(0,0,0,0.06); }
.result-item { display: flex; justify-content: space-between; align-items: center; padding: 14px 18px; cursor: pointer; border-bottom: 1px solid #f0f0f0; transition: background 0.15s; }
.result-item:last-child { border-bottom: none; }
.result-item:hover { background: #f8f9fa; }
.ri-name { font-size: 16px; font-weight: 600; }
.ri-code { font-size: 12px; color: #999; margin-top: 2px; }
.ri-right { text-align: right; }
.ri-price { font-size: 18px; font-weight: 700; }
.ri-change { font-size: 13px; font-weight: 600; }
.up { color: #e74c3c; }
.down { color: #27ae60; }
</style>
