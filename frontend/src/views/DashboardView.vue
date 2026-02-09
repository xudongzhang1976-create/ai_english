<template>
  <div class="dashboard">
    <AppHeader />
    
    <main class="dashboard-main">
      <div class="container">
        <div class="dashboard-content">
          <aside class="sidebar">
            <div class="user-info">
              <div class="avatar">{{ userInitials }}</div>
              <div class="user-details">
                <h3>{{ authStore.username }}</h3>
                <p>{{ authStore.user?.email }}</p>
              </div>
            </div>
            
            <nav class="dashboard-nav">
              <button 
                @click="activeTab = 'new-session'" 
                :class="{ active: activeTab === 'new-session' }"
                class="nav-btn"
              >
                🆕 新建练习
              </button>
              <button 
                @click="activeTab = 'history'" 
                :class="{ active: activeTab === 'history' }"
                class="nav-btn"
              >
                📚 历史记录
              </button>
              <button 
                @click="activeTab = 'stats'" 
                :class="{ active: activeTab === 'stats' }"
                class="nav-btn"
              >
                📊 学习统计
              </button>
            </nav>
          </aside>
          
          <div class="main-content">
            <div v-if="activeTab === 'new-session'" class="new-session">
              <h2>开始新的阅读理解练习</h2>
              <div class="difficulty-selector">
                <h3>选择难度</h3>
                <div class="difficulty-options">
                  <button 
                    v-for="level in difficultyLevels" 
                    :key="level.value"
                    @click="selectedDifficulty = level.value"
                    :class="{ active: selectedDifficulty === level.value }"
                    class="difficulty-btn"
                  >
                    {{ level.label }}
                  </button>
                </div>
              </div>
              
              <div class="topic-selector">
                <h3>选择主题 (可选)</h3>
                <input 
                  type="text" 
                  v-model="topic"
                  placeholder="输入感兴趣的主题，如：科技、旅游、历史..."
                  class="topic-input"
                />
              </div>
              
              <button 
                @click="startNewSession" 
                :disabled="isGenerating"
                class="generate-btn"
              >
                <span v-if="isGenerating">生成中...</span>
                <span v-else>🚀 开始学习</span>
              </button>
            </div>
            
            <div v-else-if="activeTab === 'history'" class="history">
              <h2>历史记录</h2>
              <div v-if="isLoadingHistory" class="loading">加载中...</div>
              <div v-else-if="history.length === 0" class="empty-state">
                <p>暂无历史记录，开始您的第一次练习吧！</p>
              </div>
              <div v-else class="history-list">
                <div 
                  v-for="session in history" 
                  :key="session.id"
                  class="history-item"
                  @click="continueSession(session.id)"
                >
                  <div class="session-info">
                    <h3>{{ session.title || '未命名练习' }}</h3>
                    <p>{{ formatDate(session.created_at) }}</p>
                  </div>
                  <div class="session-score">
                    <span v-if="session.score !== null" class="score">
                      {{ session.score.toFixed(1) }}分
                    </span>
                    <span v-else class="incomplete">未完成</span>
                  </div>
                </div>
              </div>
            </div>
            
            <div v-else-if="activeTab === 'stats'" class="stats">
              <h2>学习统计</h2>
              <div class="stats-grid">
                <div class="stat-card">
                  <div class="stat-value">{{ totalSessions }}</div>
                  <div class="stat-label">总练习次数</div>
                </div>
                <div class="stat-card">
                  <div class="stat-value">{{ averageScore }}</div>
                  <div class="stat-label">平均分数</div>
                </div>
                <div class="stat-card">
                  <div class="stat-value">{{ completedSessions }}</div>
                  <div class="stat-label">完成练习</div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </main>
    
    <AppFooter />
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../store/auth'
import AppHeader from '../components/AppHeader.vue'
import AppFooter from '../components/AppFooter.vue'

const router = useRouter()
const authStore = useAuthStore()

const activeTab = ref('new-session')
const selectedDifficulty = ref('intermediate')
const topic = ref('')
const isGenerating = ref(false)
const history = ref([])
const isLoadingHistory = ref(false)

const difficultyLevels = [
  { value: 'beginner', label: '初级' },
  { value: 'intermediate', label: '中级' },
  { value: 'advanced', label: '高级' }
]

const userInitials = computed(() => {
  if (!authStore.user?.username) return '?'
  return authStore.user.username.charAt(0).toUpperCase()
})

const totalSessions = computed(() => history.value.length)
const completedSessions = computed(() => 
  history.value.filter(s => s.score !== null).length
)
const averageScore = computed(() => {
  const completed = history.value.filter(s => s.score !== null)
  if (completed.length === 0) return 0
  const total = completed.reduce((sum, s) => sum + s.score, 0)
  return (total / completed.length).toFixed(1)
})

const loadHistory = async () => {
  isLoadingHistory.value = true
  try {
    const response = await authStore.api.get('/ai/history')
    history.value = response.data.history
  } catch (error) {
    console.error('加载历史记录失败:', error)
  } finally {
    isLoadingHistory.value = false
  }
}

const startNewSession = async () => {
  isGenerating.value = true
  try {
    const response = await authStore.api.post('/ai/generate-article', {
      difficulty: selectedDifficulty.value,
      topic: topic.value || null
    })
    
    router.push({
      name: 'Reading',
      params: { id: response.data.session_id }
    })
  } catch (error) {
    console.error('生成文章失败:', error)
    alert('生成文章失败，请稍后重试')
  } finally {
    isGenerating.value = false
  }
}

const continueSession = (sessionId) => {
  router.push({
    name: 'Reading',
    params: { id: sessionId }
  })
}

const formatDate = (dateString) => {
  const date = new Date(dateString)
  return date.toLocaleDateString('zh-CN', {
    year: 'numeric',
    month: 'short',
    day: 'numeric'
  })
}

onMounted(() => {
  loadHistory()
})
</script>

<style scoped>
.dashboard {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}

.container {
  max-width: 1400px;
  margin: 0 auto;
  padding: 0 20px;
}

.dashboard-main {
  flex: 1;
  padding: 40px 0;
  background: #f5f7fa;
}

.dashboard-content {
  display: grid;
  grid-template-columns: 250px 1fr;
  gap: 40px;
  min-height: 600px;
}

.sidebar {
  background: white;
  border-radius: 15px;
  padding: 30px;
  box-shadow: 0 5px 15px rgba(0, 0, 0, 0.05);
}

.user-info {
  display: flex;
  align-items: center;
  margin-bottom: 40px;
}

.avatar {
  width: 60px;
  height: 60px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  font-size: 1.5rem;
  font-weight: bold;
  margin-right: 15px;
}

.user-details h3 {
  margin: 0 0 5px 0;
  font-size: 1.2rem;
}

.user-details p {
  margin: 0;
  color: #666;
  font-size: 0.9rem;
}

.dashboard-nav {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.nav-btn {
  padding: 12px 20px;
  border: none;
  background: none;
  border-radius: 8px;
  font-size: 1rem;
  text-align: left;
  cursor: pointer;
  transition: all 0.3s ease;
  color: #666;
}

.nav-btn:hover {
  background: #f0f2f5;
  color: #333;
}

.nav-btn.active {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
}

.main-content {
  background: white;
  border-radius: 15px;
  padding: 40px;
  box-shadow: 0 5px 15px rgba(0, 0, 0, 0.05);
}

.new-session h2 {
  margin-bottom: 30px;
  color: #333;
}

.difficulty-selector {
  margin-bottom: 30px;
}

.difficulty-selector h3 {
  margin-bottom: 15px;
  color: #555;
}

.difficulty-options {
  display: flex;
  gap: 15px;
  flex-wrap: wrap;
}

.difficulty-btn {
  padding: 10px 25px;
  border: 2px solid #e1e5e9;
  background: white;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.3s ease;
  font-size: 1rem;
  color: #666;
}

.difficulty-btn:hover {
  border-color: #667eea;
  color: #667eea;
}

.difficulty-btn.active {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border-color: transparent;
}

.topic-selector {
  margin-bottom: 40px;
}

.topic-selector h3 {
  margin-bottom: 15px;
  color: #555;
}

.topic-input {
  width: 100%;
  padding: 12px 16px;
  border: 2px solid #e1e5e9;
  border-radius: 8px;
  font-size: 1rem;
  transition: border-color 0.3s ease;
}

.topic-input:focus {
  outline: none;
  border-color: #667eea;
}

.generate-btn {
  padding: 15px 40px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border: none;
  border-radius: 8px;
  font-size: 1.1rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
}

.generate-btn:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 10px 20px rgba(102, 126, 234, 0.3);
}

.generate-btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.history h2 {
  margin-bottom: 30px;
  color: #333;
}

.loading, .empty-state {
  text-align: center;
  padding: 60px 0;
  color: #666;
}

.history-list {
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.history-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px;
  border: 1px solid #e1e5e9;
  border-radius: 10px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.history-item:hover {
  border-color: #667eea;
  background: #f9f9f9;
}

.session-info h3 {
  margin: 0 0 5px 0;
  font-size: 1.1rem;
}

.session-info p {
  margin: 0;
  color: #666;
  font-size: 0.9rem;
}

.session-score .score {
  background: linear-gradient(135deg, #4CAF50 0%, #45a049 100%);
  color: white;
  padding: 5px 15px;
  border-radius: 20px;
  font-weight: 600;
}

.session-score .incomplete {
  background: #ff9800;
  color: white;
  padding: 5px 15px;
  border-radius: 20px;
  font-size: 0.9rem;
}

.stats h2 {
  margin-bottom: 30px;
  color: #333;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 20px;
}

.stat-card {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  padding: 30px;
  border-radius: 10px;
  text-align: center;
}

.stat-value {
  font-size: 2.5rem;
  font-weight: bold;
  margin-bottom: 10px;
}

.stat-label {
  font-size: 1rem;
  opacity: 0.9;
}

@media (max-width: 992px) {
  .dashboard-content {
    grid-template-columns: 1fr;
  }
  
  .sidebar {
    display: flex;
    flex-direction: row;
    overflow-x: auto;
    gap: 20px;
  }
  
  .user-info {
    flex-shrink: 0;
    margin-bottom: 0;
  }
  
  .dashboard-nav {
    flex-direction: row;
  }
}

@media (max-width: 768px) {
  .difficulty-options {
    flex-direction: column;
  }
  
  .difficulty-btn {
    width: 100%;
  }
}
</style>