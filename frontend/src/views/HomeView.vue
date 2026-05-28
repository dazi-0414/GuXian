<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { getAllStocks, getQuote } from '../api/index.js'

const router = useRouter()
const stocks = ref([])
const loading = ref(true)
const hotStocks = ref([])

onMounted(async () => {
  try {
    const res = await getAllStocks()
    stocks.value = (res.data || []).slice(0, 50)
    hotStocks.value = [...stocks.value]
      .sort((a, b) => Math.abs(b.change_pct || 0) - Math.abs(a.change_pct || 0))
      .slice(0, 8)
  } catch (e) {
    console.error('加载失败:', e)
  } finally {
    loading.value = false
  }
})

function goStock(code) {
  router.push(`/stock/${code}`)
}
</script>

<template>
  <div class="home">
    <section class="hero">
      <h1>🐉 股仙 GuXian</h1>
      <p class="subtitle">AI 赋能的股票数据分析平台</p>
      <div class="search-bar" @click="router.push('/search')">
        <span class="search-icon">🔍</span>
        <span class="search-placeholder">输入股票代码或名称搜索...</span>
      </div>
    </section>

    <section class="section">
      <h2 class="section-title">🔥 热门异动</h2>
      <div v-if="loading" class="loading">加载中...</div>
      <div v-else class="stock-grid">
        <div
          v-for="s in hotStocks"
          :key="s.code"
          class="stock-card"
          @click="goStock(s.code)"
        >
          <div class="stock-name">{{ s.name }}</div>
          <div class="stock-code">{{ s.code }}</div>
          <div class="stock-price">{{ s.price?.toFixed(2) }}</div>
          <div :class="['stock-change', (s.change_pct || 0) >= 0 ? 'up' : 'down']">
            {{ (s.change_pct || 0) >= 0 ? '▲' : '▼' }} {{ Math.abs(s.change_pct || 0).toFixed(2) }}%
          </div>
        </div>
      </div>
    </section>

    <section class="section">
      <h2 class="section-title">📋 全部股票</h2>
      <div v-if="loading" class="loading">加载中...</div>
      <div v-else class="stock-table">
        <div class="table-header">
          <span>代码</span><span>名称</span><span>最新价</span><span>涨跌幅</span>
        </div>
        <div
          v-for="s in stocks"
          :key="s.code"
          class="table-row"
          @click="goStock(s.code)"
        >
          <span class="code">{{ s.code }}</span>
          <span class="name">{{ s.name }}</span>
          <span class="price">{{ s.price?.toFixed(2) }}</span>
          <span :class="['change', (s.change_pct || 0) >= 0 ? 'up' : 'down']">
            {{ (s.change_pct || 0) >= 0 ? '+' : '' }}{{ s.change_pct?.toFixed(2) }}%
          </span>
        </div>
      </div>
    </section>
  </div>
</template>

<style scoped>
.hero { text-align: center; padding: 48px 0 32px; }
.hero h1 { font-size: 36px; margin-bottom: 8px; }
.subtitle { color: #666; font-size: 16px; margin-bottom: 24px; }
.search-bar { display: inline-flex; align-items: center; gap: 8px; background: white; border: 2px solid #e0e0e0; border-radius: 12px; padding: 12px 24px; width: 480px; max-width: 100%; cursor: pointer; transition: border-color 0.2s; font-size: 15px; }
.search-bar:hover { border-color: #4fc3f7; }
.search-icon { font-size: 18px; }
.search-placeholder { color: #999; }
.section { margin-bottom: 32px; }
.section-title { font-size: 20px; margin-bottom: 16px; color: #333; }
.loading { text-align: center; color: #999; padding: 32px; }
.stock-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(200px, 1fr)); gap: 12px; }
.stock-card { background: white; border-radius: 10px; padding: 16px; cursor: pointer; box-shadow: 0 1px 4px rgba(0,0,0,0.06); transition: transform 0.15s, box-shadow 0.15s; }
.stock-card:hover { transform: translateY(-2px); box-shadow: 0 4px 12px rgba(0,0,0,0.1); }
.stock-name { font-size: 16px; font-weight: 600; }
.stock-code { font-size: 12px; color: #999; margin-bottom: 8px; }
.stock-price { font-size: 22px; font-weight: 700; margin-bottom: 4px; }
.stock-change { font-size: 14px; font-weight: 600; }
.up { color: #e74c3c; }
.down { color: #27ae60; }
.stock-table { background: white; border-radius: 10px; overflow: hidden; box-shadow: 0 1px 4px rgba(0,0,0,0.06); }
.table-header, .table-row { display: grid; grid-template-columns: 1fr 2fr 1fr 1fr; padding: 12px 16px; cursor: pointer; }
.table-header { background: #f8f9fa; font-weight: 600; font-size: 13px; color: #666; }
.table-row { border-top: 1px solid #f0f0f0; transition: background 0.15s; }
.table-row:hover { background: #f8f9fa; }
.code { font-family: monospace; }
.name { font-weight: 500; }
.price { font-family: monospace; font-weight: 600; }
.change { font-weight: 600; }
</style>
