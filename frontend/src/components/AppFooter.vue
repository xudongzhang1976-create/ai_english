<template>
  <footer class="app-footer">
    <div class="container">
      <div class="footer-content">
        <div class="footer-section">
          <h3>AI English</h3>
          <p>智能英语学习系统</p>
          <p class="footer-description">
            基于先进的人工智能技术，为您提供个性化的英语学习体验
          </p>
        </div>
        
        <div class="footer-section">
          <h4>产品功能</h4>
          <ul>
            <li>AI生成阅读材料</li>
            <li>智能问答系统</li>
            <li>语音朗读功能</li>
            <li>学习进度跟踪</li>
          </ul>
        </div>
        
        <div class="footer-section">
          <h4>技术支持</h4>
          <ul>
            <li>DeepSeek AI</li>
            <li>Vue 3 + Flask</li>
            <li>响应式设计</li>
            <li>等保三级认证</li>
          </ul>
        </div>
        
        <div class="footer-section">
          <h4>联系我们</h4>
          <ul>
            <li>邮箱: support@ai-english.com</li>
            <li>电话: 400-123-4567</li>
            <li>工作时间: 9:00-18:00</li>
          </ul>
        </div>
      </div>
      
      <div class="footer-bottom">
        <p>&copy; 2024 AI English. 保留所有权利。</p>
        <p class="security-info">
          🔒 本系统符合等保三级安全标准 | 严格保护用户隐私数据
        </p>
      </div>
    </div>
  </footer>
</template>

<script setup>
// 底部组件逻辑
</script>

<style scoped>
.app-footer {
  background: #333;
  color: white;
  padding: 40px 0 20px;
}

.container {
  max-width: 1400px;
  margin: 0 auto;
  padding: 0 20px;
}

.footer-content {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 40px;
  margin-bottom: 40px;
}

.footer-section h3,
.footer-section h4 {
  margin-bottom: 15px;
  color: white;
}

.footer-section h3 {
  font-size: 1.5rem;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.footer-section h4 {
  font-size: 1.1rem;
  opacity: 0.9;
}

.footer-description {
  color: #aaa;
  line-height: 1.6;
  margin-top: 10px;
}

.footer-section ul {
  list-style: none;
  padding: 0;
}

.footer-section li {
  margin-bottom: 8px;
  color: #aaa;
  font-size: 0.9rem;
}

.footer-bottom {
  border-top: 1px solid #444;
  padding-top: 20px;
  text-align: center;
  color: #aaa;
  font-size: 0.9rem;
}

.security-info {
  margin-top: 10px;
  color: #4CAF50;
  font-size: 0.85rem;
}

@media (max-width: 768px) {
  .footer-content {
    grid-template-columns: 1fr;
    gap: 30px;
  }
}
</style>