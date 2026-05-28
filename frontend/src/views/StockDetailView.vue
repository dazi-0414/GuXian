<script setup>
import { ref, onMounted, onUnmounted, nextTick, computed } from 'vue'
import { getKline, getQuote, aiAnalyze } from '../api/index.js'
import * as echarts from 'echarts'

const props = defineProps({ code: String })

const klineData = ref([])
const quote = ref(null)
const analysis = ref('')
const analyzing = ref(false)
const loading = ref(true)
const period = ref('daily')
let chart = null

const currentPrice = computed(() => {
  if (klineData.value.length > 0) {
    return klineData.value[klineData.value.length - 1].close
  }
  return quote.value?.price || 0
})

const changePct = computed(() => {
  return quote.value?.change_pct || 0
})

async function loadData() {
  loading.value = true
  try {
    const [klineRes, quoteRes] = await Promise.allSettled([
      getKline(props.code, period.value),
      getQuote(props.code),
    ])
    if (klineRes.status === 'fulfilled') {
      klineData.value = klineRes.value.data?.data || []
    }
    if (quoteRes.status === 'fulfilled') {
      quote.value = quoteRes.value.data
    }
    await nextTick()
    renderChart()
  } catch (e) {
    console.error('加载数据失败:', e)
  } finally {
    loading.value = false
  }
}

function renderChart() {
  const el = document.getElementById('kline-chart')
  if (!el || klineData.value.length === 0) return

  if (!chart) {
    chart = echarts.init(el)
  }

  const dates = klineData.value.map(d => d.date)
  const ohlc = klineData.value.map(d => [d.open, d.close, d.low, d.high])
  const volumes = klineData.value.map(d => d.volume)
  const ma5 = klineData.value.map(d => d.ma5)
  const ma10 = klineData.value.map(d => d.ma10)
  const ma20 = klineData.value.map(d => d.ma20)

  const option = {
    tooltip: {
      trigger: 'axis',
      axisPointer: { type: 'cross' },
    },
    grid: [
      { left: '8%', right: '8%', top: '8%', height: '55%' },
      { left: '8%', right: '8%', top: '72%', height: '15%' },
    ],
    xAxis: [
      {
        type: 'category',
        data: dates,
        gridIndex: 0,
        axisLine: { onZero: false },
        axisLabel: { show: false },
        splitLine: { show: false },
      },
      {
        type: 'category',
        data: dates,
        gridIndex: 1,
        axisLabel: { rotate: 45, fontSize: 10 },
        splitLine: { show: false },
      },
    ],
    yAxis: [
      { type: 'value', gridIndex: 0, scale: true, splitLine: { lineStyle: { type: 'dashed' } } },
      { type: 'value', gridIndex: 1, splitLine: { show: false } },
    ],
    series: [
      {
        name: 'K线',
        type: 'candlestick',
        data: ohlc,
        xAxisIndex: 0,
        yAxisIndex: 0,
        itemStyle: {
          color: '#e74c3c',
          color0: '#27ae60',
          borderColor: '#e74c3c',
          borderColor0: '#27ae60',
        },
      },
      { name: 'MA5', type: 'line', data: ma5, xAxisIndex: 0, yAxisIndex: 0, smooth: true, symbol: 'none', lineStyle: { color: '#2196f3', width: 1 } },
      { name: 'MA10', type: 'line', data: ma10, xAxisIndex: 0, yAxisIndex: 0, smooth: true, symbol: 'none', lineStyle: { color: '#ff9800', width: 1 } },
      { name: 'MA20', type: 'line', data: ma20, xAxisIndex: 0, yAxisIndex: 0, smooth: true, symbol: 'none', lineStyle: { color: '#9c27b0', width: 1 } },
      {
        name: '成交量',
        type: 'bar',
        data: volumes,
        xAxisIndex: 1,
        yAxisIndex: 1,
        itemStyle: {
          color: function (params) {
            const idx = params.dataIndex
            const d = klineData.value[idx]
            return d && d.close >= d.open ? '#e74c3c' : '#27ae60'
          },
        },
      },
    ],
  }

  chart.setOption(option, true)
}

async function doAnalyze() {
  analyzing.value = true
  analysis.value = ''
  try {
    const res = await aiAnalyze(props.code)
    analysis.value = res.data.result || '分析结果为空'
  } catch (e) {
    analysis.value = 'AI分析请求失败，请检查 API 配置'
  } finally {
    analyzing.value = false
  }
}

function changePeriod(p) {
  period.value = p
  loadData()
}

onMounted(loadData)

onUnmounted(() => {
  if (chart) { chart.dispose(); chart = null }
})
</script>

<template>
  <div class="detail">
    <div v-if="loading" class="loading">加载数据中...</div>
    <template v-else>
      <!-- 头部信息 -->
      <div class="stock-header">
        <div>
          <h1>
            {{ quote?.name || code }}
            <span class="stock-code-badge">{{ code }}</span>
          </h1>
          <div class="price-area">
            <span class="current-price">{{ currentPrice.toFixed(2) }}</span>
            <span :class="['change-badge', changePct >= 0 ? 'up' : 'down']">
              {{ changePct >= 0 ? '+' : '' }}{{ changePct.toFixed(2) }}%
            </span>
          </div>
        </div>
        <div class="period-switch">
          <button :class="{ active: period === 'daily' }" @click="changePeriod('daily')">日K</button>
          <button :class="{ active: period === 'weekly' }" @click="changePeriod('weekly')">周K</button>
          <button :class="{ active: period === 'monthly' }" @click="changePeriod('monthly')">月K</button>
        </div>
      </div>

      <!-- K线图 -->
      <div class="chart-container">
        <div id="kline-chart" class="kline-chart"></div>
      </div>

      <!-- AI 分析 -->
      <div class="ai-section">
        <div class="ai-header">
          <h2>🤖 AI 智能分析</h2>
          <button
            :class="['analyze-btn', { loading: analyzing }]"
            @click="doAnalyze"
            :disabled="analyzing"
          >
            {{ analyzing ? '分析中...' : '开始分析' }}
          </button>
        </div>
        <div v-if="analysis" class="analysis-result">{{ analysis }}</div>
        <div v-else class="analysis-empty">
          点击"开始分析"，AI 将基于技术指标和行情数据进行综合分析
        </div>
      </div>
    </template>
  </div>
</template>

<style scoped>
.detail { }
.loading { text-align: center; padding: 60px; color: #999; font-size: 16px; }
.stock-header { display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 20px; }
.stock-header h1 { font-size: 24px; display: flex; align-items: center; gap: 10px; }
.stock-code-badge { font-size: 13px; background: #e0e0e0; padding: 2px 8px; border-radius: 4px; color: #666; font-family: monospace; }
.price-area { margin-top: 8px; display: flex; align-items: baseline; gap: 12px; }
.current-price { font-size: 32px; font-weight: 700; }
.change-badge { font-size: 18px; font-weight: 600; padding: 4px 12px; border-radius: 6px; }
.change-badge.up { background: #fce4e4; color: #e74c3c; }
.change-badge.down { background: #e4f4e4; color: #27ae60; }
.period-switch { display: flex; gap: 6px; }
.period-switch button { padding: 8px 16px; border: 1px solid #ddd; background: white; border-radius: 6px; cursor: pointer; font-size: 14px; transition: all 0.2s; }
.period-switch button.active { background: #1a1a2e; color: white; border-color: #1a1a2e; }
.period-switch button:hover:not(.active) { background: #f5f5f5; }
.chart-container { background: white; border-radius: 10px; padding: 16px; box-shadow: 0 1px 4px rgba(0,0,0,0.06); margin-bottom: 24px; }
.kline-chart { width: 100%; height: 520px; }
.ai-section { background: white; border-radius: 10px; padding: 24px; box-shadow: 0 1px 4px rgba(0,0,0,0.06); }
.ai-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px; }
.ai-header h2 { font-size: 18px; }
.analyze-btn { padding: 10px 24px; background: linear-gradient(135deg, #667eea, #764ba2); color: white; border: none; border-radius: 8px; cursor: pointer; font-size: 15px; font-weight: 600; transition: opacity 0.2s; }
.analyze-btn:hover { opacity: 0.9; }
.analyze-btn.loading { opacity: 0.7; cursor: not-allowed; }
.analysis-result { white-space: pre-wrap; line-height: 1.7; font-size: 14px; color: #333; }
.analysis-empty { text-align: center; color: #999; padding: 32px; font-size: 14px; }
</style>
