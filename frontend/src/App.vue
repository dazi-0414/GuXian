<script setup>
import { RouterView, RouterLink, useRoute } from 'vue-router'
const route = useRoute()
</script>

<template>
  <div class="app-container">
    <header class="app-header">
      <div class="header-inner">
        <RouterLink to="/" class="logo">
          <span class="logo-icon">🐉</span>
          <span class="logo-text">股仙 GuXian</span>
        </RouterLink>
        <nav class="nav-links">
          <RouterLink to="/" :class="{ active: route.path === '/' }">首页</RouterLink>
          <RouterLink to="/search" :class="{ active: route.path === '/search' }">搜索</RouterLink>
          <RouterLink to="/favorites" :class="{ active: route.path === '/favorites' }">自选</RouterLink>
        </nav>
      </div>
    </header>
    <main class="app-main">
      <RouterView />
    </main>
  </div>
</template>

<style>
* { margin: 0; padding: 0; box-sizing: border-box; }
body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; background: #f5f6fa; color: #2c3e50; }
.app-container { min-height: 100vh; }
.app-header { background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%); color: white; padding: 0 24px; position: sticky; top: 0; z-index: 100; box-shadow: 0 2px 8px rgba(0,0,0,0.15); }
.header-inner { max-width: 1200px; margin: 0 auto; display: flex; align-items: center; height: 60px; gap: 40px; }
.logo { display: flex; align-items: center; gap: 8px; text-decoration: none; color: white; font-size: 20px; font-weight: 700; }
.logo-icon { font-size: 24px; }
.nav-links { display: flex; gap: 24px; }
.nav-links a { color: rgba(255,255,255,0.7); text-decoration: none; font-size: 15px; padding: 4px 0; border-bottom: 2px solid transparent; transition: all 0.2s; }
.nav-links a:hover, .nav-links a.active { color: white; border-bottom-color: #4fc3f7; }
.app-main { max-width: 1200px; margin: 0 auto; padding: 24px; }
</style>
