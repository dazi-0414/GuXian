<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { getFavorites } from '../api/index.js'

const router = useRouter()
const favorites = ref([])
const loading = ref(true)

onMounted(async () => {
  try {
    const res = await getFavorites()
    favorites.value = res.data || []
  } catch (e) {
    console.error(e)
  } finally {
    loading.value = false
  }
})

function goStock(code) {
  router.push(`/stock/${code}`)
}
</script>

<template>
  <div class="favorites">
    <h2>⭐ 我的自选股</h2>
    <div v-if="loading" class="loading">加载中...</div>
    <div v-else-if="favorites.length === 0" class="empty">
      <p>还没有添加自选股</p>
      <RouterLink to="/search" class="link">去搜索股票</RouterLink>
    </div>
    <div v-else class="list">
      <div
        v-for="f in favorites"
        :key="f.id"
        class="fav-item"
        @click="goStock(f.stock_code)"
      >
        <div class="fav-left">
          <div class="fav-name">{{ f.stock_name }}</div>
          <div class="fav-code">{{ f.stock_code }}</div>
        </div>
        <div class="fav-arrow">→</div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.favorites { max-width: 640px; margin: 0 auto; }
h2 { font-size: 24px; margin-bottom: 20px; }
.loading, .empty { text-align: center; color: #999; padding: 40px; }
.link { display: inline-block; margin-top: 12px; color: #4fc3f7; text-decoration: none; }
.list { background: white; border-radius: 10px; box-shadow: 0 1px 4px rgba(0,0,0,0.06); }
.fav-item { display: flex; justify-content: space-between; align-items: center; padding: 16px 20px; cursor: pointer; border-bottom: 1px solid #f0f0f0; transition: background 0.15s; }
.fav-item:last-child { border-bottom: none; }
.fav-item:hover { background: #f8f9fa; }
.fav-name { font-size: 16px; font-weight: 600; }
.fav-code { font-size: 12px; color: #999; margin-top: 2px; font-family: monospace; }
.fav-arrow { color: #ccc; font-size: 18px; }
</style>
