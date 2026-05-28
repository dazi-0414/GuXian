import { createRouter, createWebHistory } from 'vue-router'
import HomeView from './views/HomeView.vue'
import SearchView from './views/SearchView.vue'
import StockDetailView from './views/StockDetailView.vue'
import FavoritesView from './views/FavoritesView.vue'

const routes = [
  { path: '/', name: 'home', component: HomeView },
  { path: '/search', name: 'search', component: SearchView },
  { path: '/stock/:code', name: 'stock-detail', component: StockDetailView, props: true },
  { path: '/favorites', name: 'favorites', component: FavoritesView },
]

export default createRouter({
  history: createWebHistory(),
  routes,
})
