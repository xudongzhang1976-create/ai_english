<template>
  <div class="home">
    <header class="home-header">
      <div class="container">
        <h1>AI English</h1>
        <p class="subtitle">智能英语学习系统</p>
        <p class="description">为您开启个性化英语学习之旅</p>
        
        <div class="auth-buttons" v-if="!authStore.isAuthenticated">
          <button @click="goToLogin" class="btn btn-primary">登录</button>
          <button @click="goToRegister" class="btn btn-secondary">注册</button>
        </div>
        <div v-else>
          <button @click="goToDashboard" class="btn btn-primary">进入学习中心</button>
        </div>
      </div>
    </header>

    <main class="home-main">
      <section class="features">
        <div class="container">
          <h2>核心功能</h2>
          <div class="features-grid">
            <div class="feature-card">
              <div class="feature-icon">🤖</div>
              <h3>AI生成文章</h3>
              <p>根据您的英语水平和兴趣，自动生成适合的阅读材料</p>
            </div>
            <div class="feature-card">
              <div class="feature-icon">❓</div>
              <h3>智能问答</h3>
              <p>自动生成阅读理解题目，检验您的理解程度</p>
            </div>
            <div class="feature-card">
              <div class="feature-icon">🔊</div>
              <h3>语音朗读</h3>
              <p>支持文章语音朗读，提升听力和发音能力</p>
            </div>
            <div class="feature-card">
              <div class="feature-icon">📊</div>
              <h3>学习分析</h3>
              <p>记录学习进度，提供个性化的学习建议</p>
            </div>
          </div>
        </div>
      </section>
    </main>

    <footer class="home-footer">
      <div class="container">
        <p>&copy; 2026 AI English. All rights reserved. 北京为世优研教育科技有限公司</p>
        <p>遵循等保三级安全标准 | 保护用户隐私数据</p>
      </div>
    </footer>
  </div>
</template>

<script setup>
import { useRouter } from 'vue-router'
import { useAuthStore } from '../store/auth'

const router = useRouter()
const authStore = useAuthStore()

const goToLogin = () => router.push('/login')
const goToRegister = () => router.push('/register')
const goToDashboard = () => router.push('/dashboard')
</script>

<style scoped>
.home {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}

.container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 20px;
}

.home-header {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  padding: 80px 0;
  text-align: center;
  flex: 1;
  display: flex;
  flex-direction: column;
  justify-content: center;
}

.home-header h1 {
  font-size: 3.5rem;
  margin-bottom: 1rem;
}

.subtitle {
  font-size: 1.5rem;
  margin-bottom: 1rem;
  opacity: 0.9;
}

.description {
  font-size: 1.2rem;
  margin-bottom: 2rem;
  max-width: 600px;
  margin-left: auto;
  margin-right: auto;
}

.auth-buttons {
  display: flex;
  gap: 1rem;
  justify-content: center;
  margin-top: 2rem;
}

.btn {
  padding: 12px 32px;
  border: none;
  border-radius: 50px;
  font-size: 1.1rem;
  cursor: pointer;
  transition: all 0.3s ease;
  font-weight: 600;
}

.btn-primary {
  background: white;
  color: #667eea;
}

.btn-primary:hover {
  transform: translateY(-2px);
  box-shadow: 0 10px 20px rgba(0, 0, 0, 0.2);
}

.btn-secondary {
  background: transparent;
  color: white;
  border: 2px solid white;
}

.btn-secondary:hover {
  background: white;
  color: #667eea;
}

.home-main {
  padding: 80px 0;
}

.features h2 {
  text-align: center;
  font-size: 2.5rem;
  margin-bottom: 3rem;
  color: #333;
}

.features-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 2rem;
  max-width: 1200px;
  margin: 0 auto;
}

.feature-card {
  background: white;
  padding: 2rem;
  border-radius: 10px;
  text-align: center;
  box-shadow: 0 5px 15px rgba(0, 0, 0, 0.1);
  transition: transform 0.3s ease;
}

.feature-card:hover {
  transform: translateY(-10px);
}

.feature-icon {
  font-size: 3rem;
  margin-bottom: 1rem;
}

.feature-card h3 {
  font-size: 1.5rem;
  margin-bottom: 1rem;
  color: #333;
}

.feature-card p {
  color: #666;
  line-height: 1.6;
}

.home-footer {
  background: #333;
  color: white;
  padding: 2rem 0;
  text-align: center;
}

.home-footer p {
  margin: 0.5rem 0;
}

@media (max-width: 768px) {
  .home-header h1 {
    font-size: 2.5rem;
  }
  
  .subtitle {
    font-size: 1.2rem;
  }
  
  .auth-buttons {
    flex-direction: column;
    align-items: center;
  }
  
  .btn {
    width: 200px;
  }
}
</style>