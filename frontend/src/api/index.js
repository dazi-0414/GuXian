import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  timeout: 30000,
})

export function getQuote(code) {
  return api.get('/quote/', { params: { code } })
}

export function getKline(code, period = 'daily') {
  return api.get('/kline/', { params: { code, period } })
}

export function searchStocks(q) {
  return api.get('/search/', { params: { q } })
}

export function getAllStocks() {
  return api.get('/stocks/')
}

export function aiAnalyze(code) {
  return api.post('/analyze/', { code })
}

export function getFavorites() {
  return api.get('/favorites/')
}

export function addFavorite(stockId) {
  return api.post('/favorites/', { stock: stockId })
}

export function removeFavorite(stockId) {
  return api.delete('/favorites/remove/', { data: { stock_id: stockId } })
}

export function getAnalysisHistory() {
  return api.get('/analysis-history/')
}
