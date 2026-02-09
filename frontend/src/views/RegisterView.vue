<template>
  <div class="register-container">
    <div class="register-card">
      <div class="register-header">
        <h1>创建账户</h1>
        <p>加入AI English，开启智能英语学习</p>
      </div>

      <form @submit.prevent="handleSubmit" class="register-form">
        <div class="form-group">
          <label for="username">用户名</label>
          <input
            type="text"
            id="username"
            v-model="form.username"
            required
            minlength="3"
            maxlength="20"
            :disabled="authStore.isLoading"
          />
          <div class="hint">3-20个字符，支持字母、数字、下划线</div>
        </div>

        <div class="form-group">
          <label for="email">邮箱</label>
          <input
            type="email"
            id="email"
            v-model="form.email"
            required
            :disabled="authStore.isLoading"
          />
          <div class="hint">用于找回密码和接收通知</div>
        </div>

        <div class="form-group">
          <label for="password">密码</label>
          <input
            type="password"
            id="password"
            v-model="form.password"
            required
            minlength="8"
            :disabled="authStore.isLoading"
          />
          <div class="hint">至少8位，包含大小写字母、数字和特殊字符</div>
        </div>

        <div class="form-group">
          <label for="confirmPassword">确认密码</label>
          <input
            type="password"
            id="confirmPassword"
            v-model="form.confirmPassword"
            required
            :disabled="authStore.isLoading"
          />
          <div class="hint">请再次输入密码</div>
        </div>

        <div v-if="passwordError" class="error-message">
          {{ passwordError }}
        </div>

        <div v-if="authStore.error" class="error-message">
          {{ authStore.error }}
        </div>

        <div class="terms">
          <input
            type="checkbox"
            id="terms"
            v-model="form.agreedToTerms"
            required
          />
          <label for="terms">
            我已阅读并同意
            <router-link to="/terms" class="link">服务条款</router-link>
            和
            <router-link to="/privacy" class="link">隐私政策</router-link>
          </label>
        </div>

        <button 
          type="submit" 
          class="submit-btn"
          :disabled="authStore.isLoading || !form.agreedToTerms"
        >
          <span v-if="authStore.isLoading">注册中...</span>
          <span v-else>注册</span>
        </button>

        <div class="register-footer">
          <p>
            已有账户？
            <router-link to="/login" class="link">立即登录</router-link>
          </p>
          <router-link to="/" class="link">返回首页</router-link>
        </div>
      </form>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../store/auth'

const router = useRouter()
const authStore = useAuthStore()

const form = reactive({
  username: '',
  email: '',
  password: '',
  confirmPassword: '',
  agreedToTerms: false
})

const passwordError = ref('')

const validatePassword = () => {
  if (form.password !== form.confirmPassword) {
    passwordError.value = '两次输入的密码不一致'
    return false
  }
  
  if (form.password.length < 8) {
    passwordError.value = '密码长度至少8位'
    return false
  }
  
  const hasUpperCase = /[A-Z]/.test(form.password)
  const hasLowerCase = /[a-z]/.test(form.password)
  const hasNumbers = /\d/.test(form.password)
  const hasSpecialChar = /[!@#$%^&*(),.?":{}|<>]/.test(form.password)
  
  if (!hasUpperCase || !hasLowerCase || !hasNumbers || !hasSpecialChar) {
    passwordError.value = '密码必须包含大小写字母、数字和特殊字符'
    return false
  }
  
  passwordError.value = ''
  return true
}

const handleSubmit = async () => {
  if (!validatePassword()) {
    return
  }
  
  const userData = {
    username: form.username,
    email: form.email,
    password: form.password
  }
  
  const result = await authStore.register(userData)
  if (result.success) {
    router.push('/dashboard')
  }
}

onMounted(() => {
  authStore.error = null
})
</script>

<style scoped>
.register-container {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  padding: 20px;
}

.register-card {
  background: white;
  padding: 40px;
  border-radius: 20px;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
  width: 100%;
  max-width: 450px;
}

.register-header {
  text-align: center;
  margin-bottom: 30px;
}

.register-header h1 {
  font-size: 2rem;
  color: #333;
  margin-bottom: 10px;
}

.register-header p {
  color: #666;
  font-size: 0.9rem;
}

.form-group {
  margin-bottom: 20px;
}

.form-group label {
  display: block;
  margin-bottom: 8px;
  font-weight: 600;
  color: #333;
}

.form-group input {
  width: 100%;
  padding: 12px 16px;
  border: 2px solid #e1e5e9;
  border-radius: 8px;
  font-size: 1rem;
  transition: border-color 0.3s ease;
}

.form-group input:focus {
  outline: none;
  border-color: #667eea;
}

.form-group input:disabled {
  background-color: #f5f5f5;
  cursor: not-allowed;
}

.hint {
  font-size: 0.8rem;
  color: #666;
  margin-top: 4px;
}

.error-message {
  background-color: #fee;
  color: #c33;
  padding: 10px;
  border-radius: 6px;
  margin-bottom: 20px;
  font-size: 0.9rem;
}

.terms {
  display: flex;
  align-items: center;
  margin-bottom: 25px;
}

.terms input[type="checkbox"] {
  width: auto;
  margin-right: 10px;
}

.terms label {
  font-size: 0.9rem;
  color: #666;
  margin: 0;
  cursor: pointer;
}

.link {
  color: #667eea;
  text-decoration: none;
  font-weight: 600;
}

.link:hover {
  text-decoration: underline;
}

.submit-btn {
  width: 100%;
  padding: 14px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border: none;
  border-radius: 8px;
  font-size: 1rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
}

.submit-btn:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 10px 20px rgba(102, 126, 234, 0.3);
}

.submit-btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.register-footer {
  margin-top: 25px;
  text-align: center;
  font-size: 0.9rem;
  color: #666;
}

.register-footer p {
  margin-bottom: 10px;
}

@media (max-width: 480px) {
  .register-card {
    padding: 30px 20px;
  }
}
</style>