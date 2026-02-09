<template>
  <header class="app-header">
    <div class="container">
      <div class="header-content">
        <div class="logo">
          <router-link to="/" class="logo-link">
            <span class="logo-text">AI English</span>
            <span class="logo-sub">智能英语学习</span>
          </router-link>
        </div>
        
        <nav class="main-nav">
          <router-link to="/dashboard" class="nav-link">🏠 首页</router-link>
          <router-link to="/reading" class="nav-link">📖 开始学习</router-link>
          <router-link to="/dashboard?tab=history" class="nav-link">📚 历史记录</router-link>
          <router-link to="/dashboard?tab=stats" class="nav-link">📊 学习统计</router-link>
        </nav>
        
        <div class="user-section">
          <div v-if="authStore.isAuthenticated" class="user-menu">
            <span class="username">{{ authStore.username }}</span>
            <div class="dropdown">
              <button @click="toggleDropdown" class="dropdown-btn">
                ▼
              </button>
              <div v-if="dropdownOpen" class="dropdown-content">
                <button @click="goToProfile" class="dropdown-item">👤 个人资料</button>
                <button @click="logout" class="dropdown-item">🚪 退出登录</button>
              </div>
            </div>
          </div>
          <div v-else>
            <router-link to="/login" class="auth-link">登录</router-link>
            <router-link to="/register" class="auth-link auth-btn">注册</router-link>
          </div>
        </div>
      </div>
    </div>
  </header>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../store/auth'

const router = useRouter()
const authStore = useAuthStore()
const dropdownOpen = ref(false)

const toggleDropdown = () => {
  dropdownOpen.value = !dropdownOpen.value
}

const goToProfile = () => {
  dropdownOpen.value = false
  router.push('/dashboard')
}

const logout = async () => {
  dropdownOpen.value = false
  await authStore.logout()
}

// 点击其他地方关闭下拉菜单
document.addEventListener('click', (e) => {
  if (!e.target.closest('.dropdown')) {
    dropdownOpen.value = false
  }
})
</script>

<style scoped>
.app-header {
  background: white;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
  position: sticky;
  top: 0;
  z-index: 1000;
}

.container {
  max-width: 1400px;
  margin: 0 auto;
  padding: 0 20px;
}

.header-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 15px 0;
}

.logo-link {
  display: flex;
  flex-direction: column;
  text-decoration: none;
}

.logo-text {
  font-size: 1.5rem;
  font-weight: bold;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.logo-sub {
  font-size: 0.8rem;
  color: #666;
}

.main-nav {
  display: flex;
  gap: 30px;
}

.nav-link {
  text-decoration: none;
  color: #555;
  font-weight: 500;
  transition: color 0.3s ease;
  padding: 8px 0;
  position: relative;
}

.nav-link:hover {
  color: #667eea;
}

.nav-link.router-link-active {
  color: #667eea;
}

.nav-link.router-link-active::after {
  content: '';
  position: absolute;
  bottom: 0;
  left: 0;
  right: 0;
  height: 2px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.user-section {
  display: flex;
  align-items: center;
}

.auth-link {
  text-decoration: none;
  color: #555;
  margin-left: 20px;
  transition: color 0.3s ease;
}

.auth-link:hover {
  color: #667eea;
}

.auth-btn {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  padding: 8px 20px;
  border-radius: 20px;
  font-weight: 500;
}

.auth-btn:hover {
  color: white;
  box-shadow: 0 5px 15px rgba(102, 126, 234, 0.3);
}

.user-menu {
  display: flex;
  align-items: center;
  gap: 10px;
}

.username {
  font-weight: 500;
  color: #333;
}

.dropdown {
  position: relative;
}

.dropdown-btn {
  background: none;
  border: none;
  cursor: pointer;
  color: #666;
  font-size: 0.8rem;
  padding: 5px;
  transition: color 0.3s ease;
}

.dropdown-btn:hover {
  color: #333;
}

.dropdown-content {
  position: absolute;
  top: 100%;
  right: 0;
  background: white;
  border-radius: 8px;
  box-shadow: 0 10px 30px rgba(0, 0, 0, 0.1);
  min-width: 150px;
  z-index: 1000;
  overflow: hidden;
}

.dropdown-item {
  width: 100%;
  padding: 12px 15px;
  border: none;
  background: none;
  text-align: left;
  cursor: pointer;
  transition: background-color 0.3s ease;
  color: #333;
  font-size: 0.9rem;
}

.dropdown-item:hover {
  background-color: #f5f5f5;
}

@media (max-width: 992px) {
  .main-nav {
    gap: 15px;
  }
  
  .nav-link {
    font-size: 0.9rem;
  }
}

@media (max-width: 768px) {
  .header-content {
    flex-wrap: wrap;
    gap: 15px;
  }
  
  .main-nav {
    order: 3;
    width: 100%;
    justify-content: center;
    margin-top: 10px;
  }
}
</style>