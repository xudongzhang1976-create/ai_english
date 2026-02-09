<template>
  <div class="reading-container">
    <AppHeader />
    
    <main class="reading-main">
      <div class="container">
        <div class="reading-content">
          <!-- 左侧文章区域 -->
          <div class="article-panel">
            <div class="article-header">
              <h2>{{ articleTitle }}</h2>
              <div class="article-controls">
                <button @click="toggleHighlight" class="control-btn" :class="{ active: isHighlighting }">
                  <span v-if="isHighlighting">🖍️ 高亮中</span>
                  <span v-else>🖍️ 高亮</span>
                </button>
                <button @click="toggleSpeech" class="control-btn">
                  <span v-if="isSpeaking">⏸️ 暂停</span>
                  <span v-else>🔊 朗读</span>
                </button>
                <button @click="clearHighlights" class="control-btn">🧹 清除高亮</button>
              </div>
            </div>
            
            <div 
              ref="articleContent" 
              class="article-content"
              :class="{ 'highlight-mode': isHighlighting }"
              @mouseup="handleTextSelection"
              v-html="formattedArticle"
            >
            </div>
          </div>
          
          <!-- 右侧交互区域 -->
          <div class="interaction-panel">
            <div class="panel-content" ref="panelContent">
              <!-- 问题区域 -->
              <section class="questions-section">
                <h3>📝 阅读理解问题</h3>
                <div v-if="questions.length === 0" class="loading-questions">
                  <p>正在生成问题...</p>
                </div>
                <div v-else>
                  <div 
                    v-for="question in questions" 
                    :key="question.id"
                    class="question-item"
                  >
                    <p class="question-text">{{ question.id }}. {{ question.question }}</p>
                    <div class="options">
                      <label 
                        v-for="option in question.options" 
                        :key="option"
                        class="option-label"
                      >
                        <input
                          type="radio"
                          :name="'question-' + question.id"
                          :value="getOptionLetter(option)"
                          :disabled="submitted"
                          v-model="userAnswers[question.id]"
                          @change="saveAnswers"
                        />
                        <span class="option-text">{{ option }}</span>
                      </label>
                    </div>
                  </div>
                  
                  <button 
                    v-if="!submitted && hasAnsweredAll"
                    @click="submitAnswers"
                    :disabled="isSubmitting"
                    class="submit-btn"
                  >
                    <span v-if="isSubmitting">提交中...</span>
                    <span v-else>✅ 提交答案</span>
                  </button>
                </div>
              </section>
              
              <!-- 答案及解析区域 -->
              <section v-if="submitted" class="answers-section">
                <h3>✅ 答案及解析</h3>
                <div class="score-display">
                  <div class="score-circle">
                    <span class="score-value">{{ score }}%</span>
                  </div>
                  <p class="score-text">
                    答对了 {{ correctCount }} / {{ questions.length }} 题
                  </p>
                </div>
                
                <div class="answers-details">
                  <div 
                    v-for="question in questions" 
                    :key="question.id"
                    class="answer-item"
                    :class="{ correct: isAnswerCorrect(question.id) }"
                  >
                    <div class="answer-header">
                      <span class="question-num">{{ question.id }}.</span>
                      <span class="user-answer">
                        您的答案: {{ userAnswers[question.id] || '未作答' }}
                      </span>
                      <span class="correct-answer">
                        正确答案: {{ question.correct_answer }}
                      </span>
                    </div>
                    <div class="explanation">
                      <strong>解析:</strong> {{ question.explanation }}
                    </div>
                  </div>
                </div>
              </section>
              
              <!-- 中文翻译区域 -->
              <section v-if="submitted && translation" class="translation-section">
                <h3>🇨🇳 中文翻译</h3>
                <div class="translation-content">
                  {{ translation }}
                </div>
              </section>
            </div>
          </div>
        </div>
      </div>
    </main>
    
    <AppFooter />
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted, onUnmounted, nextTick } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '../store/auth'
import AppHeader from '../components/AppHeader.vue'
import AppFooter from '../components/AppFooter.vue'

const route = useRoute()
const router = useRouter()
const authStore = useAuthStore()

// 响应式数据
const articleContent = ref(null)
const panelContent = ref(null)
const articleText = ref('')
const articleTitle = ref('')
const questions = ref([])
const translation = ref('')
const isHighlighting = ref(false)
const isSpeaking = ref(false)
const isSubmitting = ref(false)
const submitted = ref(false)
const score = ref(0)
const correctCount = ref(0)

const userAnswers = reactive({})

// 语音合成
let speechSynthesis = null
let speechUtterance = null

// 高亮相关
const highlights = ref([])

// 计算属性
const formattedArticle = computed(() => {
  let text = articleText.value
  // 保留换行
  text = text.replace(/\n/g, '<br>')
  // 应用高亮
  highlights.value.forEach(highlight => {
    const regex = new RegExp(`(${highlight.text})`, 'gi')
    text = text.replace(regex, '<mark class="user-highlight">$1</mark>')
  })
  return text
})

const hasAnsweredAll = computed(() => {
  return questions.value.every(q => userAnswers[q.id])
})

// 方法
const getOptionLetter = (option) => {
  return option.charAt(0)
}

const isAnswerCorrect = (questionId) => {
  const question = questions.value.find(q => q.id === questionId)
  return question && userAnswers[questionId] === question.correct_answer
}

const handleTextSelection = () => {
  if (!isHighlighting.value) return
  
  const selection = window.getSelection()
  const selectedText = selection.toString().trim()
  
  if (selectedText.length > 0 && selectedText.length < 100) {
    highlights.value.push({
      text: selectedText,
      timestamp: new Date()
    })
    saveHighlights()
  }
  
  selection.removeAllRanges()
}

const toggleHighlight = () => {
  isHighlighting.value = !isHighlighting.value
}

const clearHighlights = () => {
  highlights.value = []
  saveHighlights()
}

const toggleSpeech = () => {
  if (!speechSynthesis) {
    speechSynthesis = window.speechSynthesis
  }
  
  if (isSpeaking.value) {
    speechSynthesis.pause()
  } else {
    if (speechSynthesis.speaking) {
      speechSynthesis.resume()
    } else {
      speechUtterance = new SpeechSynthesisUtterance(articleText.value)
      speechUtterance.lang = 'en-US'
      speechUtterance.rate = 0.9
      speechUtterance.onend = () => {
        isSpeaking.value = false
      }
      speechSynthesis.speak(speechUtterance)
    }
  }
  
  isSpeaking.value = !isSpeaking.value
}

const saveHighlights = () => {
  localStorage.setItem(`highlights_${route.params.id}`, JSON.stringify(highlights.value))
}

const loadHighlights = () => {
  const saved = localStorage.getItem(`highlights_${route.params.id}`)
  if (saved) {
    highlights.value = JSON.parse(saved)
  }
}

const saveAnswers = () => {
  localStorage.setItem(`answers_${route.params.id}`, JSON.stringify(userAnswers))
}

const loadAnswers = () => {
  const saved = localStorage.getItem(`answers_${route.params.id}`)
  if (saved) {
    Object.assign(userAnswers, JSON.parse(saved))
  }
}

const loadReadingSession = async () => {
  try {
    // 如果是现有会话
    if (route.params.id) {
      // 这里应该调用API获取会话详情
      // 暂时使用生成新文章的方式
      await generateNewArticle()
    } else {
      await generateNewArticle()
    }
  } catch (error) {
    console.error('加载阅读会话失败:', error)
    router.push('/dashboard')
  }
}

const generateNewArticle = async () => {
  try {
    const response = await authStore.api.post('/ai/generate-article')
    
    articleText.value = response.data.article
    questions.value = response.data.questions
    
    // 提取文章标题（第一行）
    const lines = articleText.value.split('\n')
    articleTitle.value = lines[0].replace(/^#+\s*/, '') || '英语阅读文章'
    
    // 初始化用户答案
    questions.value.forEach(q => {
      userAnswers[q.id] = ''
    })
    
    loadHighlights()
    loadAnswers()
    
  } catch (error) {
    console.error('生成文章失败:', error)
    alert('生成文章失败，请稍后重试')
  }
}

const submitAnswers = async () => {
  isSubmitting.value = true
  
  try {
    const response = await authStore.api.post('/ai/submit-answers', {
      session_id: route.params.id,
      answers: userAnswers
    })
    
    score.value = response.data.score
    correctCount.value = response.data.correct_count
    translation.value = response.data.translation
    submitted.value = true
    
    // 更新问题数据（包含答案和解析）
    if (response.data.questions) {
      questions.value = response.data.questions
    }
    
    // 清理本地存储
    localStorage.removeItem(`answers_${route.params.id}`)
    
    // 滚动到答案区域
    nextTick(() => {
      if (panelContent.value) {
        const answersSection = panelContent.value.querySelector('.answers-section')
        if (answersSection) {
          answersSection.scrollIntoView({ behavior: 'smooth' })
        }
      }
    })
    
  } catch (error) {
    console.error('提交答案失败:', error)
    alert('提交答案失败，请稍后重试')
  } finally {
    isSubmitting.value = false
  }
}

// 生命周期钩子
onMounted(() => {
  loadReadingSession()
})

onUnmounted(() => {
  if (speechSynthesis && speechSynthesis.speaking) {
    speechSynthesis.cancel()
  }
})
</script>

<style scoped>
.reading-container {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}

.container {
  max-width: 1600px;
  margin: 0 auto;
  padding: 0 20px;
}

.reading-main {
  flex: 1;
  padding: 20px 0;
  background: #f5f7fa;
}

.reading-content {
  display: grid;
  grid-template-columns: 1fr 400px;
  gap: 30px;
  min-height: calc(100vh - 200px);
}

/* 左侧文章区域 */
.article-panel {
  background: white;
  border-radius: 15px;
  overflow: hidden;
  display: flex;
  flex-direction: column;
  height: calc(100vh - 140px);
  box-shadow: 0 5px 15px rgba(0, 0, 0, 0.05);
}

.article-header {
  padding: 20px;
  border-bottom: 1px solid #e1e5e9;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
}

.article-header h2 {
  margin: 0 0 15px 0;
  font-size: 1.5rem;
}

.article-controls {
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
}

.control-btn {
  padding: 8px 16px;
  background: rgba(255, 255, 255, 0.2);
  border: 1px solid rgba(255, 255, 255, 0.3);
  color: white;
  border-radius: 6px;
  cursor: pointer;
  transition: all 0.3s ease;
  font-size: 0.9rem;
}

.control-btn:hover {
  background: rgba(255, 255, 255, 0.3);
}

.control-btn.active {
  background: white;
  color: #667eea;
}

.article-content {
  flex: 1;
  padding: 30px;
  overflow-y: auto;
  font-size: 1.1rem;
  line-height: 1.8;
  color: #333;
}

.article-content.highlight-mode {
  cursor: crosshair;
}

.article-content h3 {
  margin: 25px 0 15px 0;
  color: #444;
}

.article-content p {
  margin-bottom: 20px;
}

/* 高亮样式 */
.user-highlight {
  background-color: #ffeb3b;
  padding: 2px 0;
  border-radius: 3px;
  cursor: pointer;
}

.user-highlight:hover::after {
  content: ' ✕';
  color: #f44336;
  font-weight: bold;
}

/* 右侧交互区域 */
.interaction-panel {
  background: white;
  border-radius: 15px;
  overflow: hidden;
  box-shadow: 0 5px 15px rgba(0, 0, 0, 0.05);
  height: calc(100vh - 140px);
  display: flex;
  flex-direction: column;
}

.panel-content {
  flex: 1;
  overflow-y: auto;
  padding: 0;
}

.questions-section,
.answers-section,
.translation-section {
  padding: 25px;
  border-bottom: 1px solid #e1e5e9;
}

.questions-section h3,
.answers-section h3,
.translation-section h3 {
  margin: 0 0 20px 0;
  color: #333;
  font-size: 1.3rem;
}

.loading-questions {
  text-align: center;
  padding: 40px 0;
  color: #666;
}

.question-item {
  margin-bottom: 25px;
}

.question-text {
  font-weight: 600;
  margin-bottom: 15px;
  color: #333;
  line-height: 1.5;
}

.options {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.option-label {
  display: flex;
  align-items: center;
  padding: 10px 15px;
  border: 1px solid #e1e5e9;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.option-label:hover {
  border-color: #667eea;
  background: #f8f9fa;
}

.option-label input[type="radio"] {
  margin-right: 10px;
}

.option-text {
  flex: 1;
}

.submit-btn {
  width: 100%;
  padding: 15px;
  background: linear-gradient(135deg, #4CAF50 0%, #45a049 100%);
  color: white;
  border: none;
  border-radius: 8px;
  font-size: 1.1rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
  margin-top: 20px;
}

.submit-btn:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 10px 20px rgba(76, 175, 80, 0.3);
}

.submit-btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

/* 答案区域 */
.score-display {
  text-align: center;
  margin-bottom: 25px;
}

.score-circle {
  width: 100px;
  height: 100px;
  margin: 0 auto 15px;
  border-radius: 50%;
  background: linear-gradient(135deg, #4CAF50 0%, #45a049 100%);
  display: flex;
  align-items: center;
  justify-content: center;
}

.score-value {
  color: white;
  font-size: 1.8rem;
  font-weight: bold;
}

.score-text {
  color: #666;
  font-size: 1.1rem;
}

.answers-details {
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.answer-item {
  padding: 15px;
  border-radius: 8px;
  background: #f8f9fa;
  border-left: 4px solid #ddd;
}

.answer-item.correct {
  border-left-color: #4CAF50;
  background: #e8f5e9;
}

.answer-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 10px;
  flex-wrap: wrap;
  gap: 10px;
}

.question-num {
  font-weight: bold;
  color: #333;
}

.user-answer {
  color: #666;
  font-size: 0.9rem;
}

.correct-answer {
  color: #4CAF50;
  font-weight: 600;
  font-size: 0.9rem;
}

.explanation {
  color: #555;
  font-size: 0.95rem;
  line-height: 1.5;
}

/* 翻译区域 */
.translation-content {
  font-size: 1rem;
  line-height: 1.7;
  color: #444;
  background: #f8f9fa;
  padding: 20px;
  border-radius: 8px;
  white-space: pre-line;
}

/* 响应式设计 */
@media (max-width: 1200px) {
  .reading-content {
    grid-template-columns: 1fr;
  }
  
  .article-panel,
  .interaction-panel {
    height: auto;
    max-height: 50vh;
  }
}

@media (max-width: 768px) {
  .article-header {
    flex-direction: column;
    align-items: flex-start;
  }
  
  .article-controls {
    width: 100%;
    justify-content: center;
  }
  
  .answer-header {
    flex-direction: column;
    align-items: flex-start;
    gap: 5px;
  }
}
</style>