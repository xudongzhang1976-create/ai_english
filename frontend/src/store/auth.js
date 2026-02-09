import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import axios from 'axios'
import router from '../router'

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:5000/api'

export const useAuthStore = defineStore('auth', () => {
  const user = ref(null)
  const token = ref(localStorage.getItem('token'))
  const isLoading = ref(false)
  const error = ref(null)

  const isAuthenticated = computed(() => !!token.value)
  const username = computed(() => user.value?.username)

  // 配置axios
  const api = axios.create({
    baseURL: API_BASE_URL,
    headers: {
      'Content-Type': 'application/json'
    }
  })

  // 请求拦截器
  api.interceptors.request.use(
    config => {
      if (token.value) {
        config.headers.Authorization = `Bearer ${token.value}`
      }
      return config
    },
    error => Promise.reject(error)
  )

  // 响应拦截器
  api.interceptors.response.use(
    response => response,
    async error => {
      if (error.response?.status === 401) {
        // token过期或无效
        logout()
        router.push('/login')
      }
      return Promise.reject(error)
    }
  )

  async function register(userData) {
    try {
      isLoading.value = true
      error.value = null
      
      const response = await api.post('/auth/register', userData)
      
      if (response.data.user) {
        user.value = response.data.user
        await login({
          username: userData.username,
          password: userData.password
        })
      }
      
      return { success: true, data: response.data }
    } catch (err) {
      error.value = err.response?.data?.error || '注册失败'
      return { success: false, error: error.value }
    } finally {
      isLoading.value = false
    }
  }

  async function login(credentials) {
    try {
      isLoading.value = true
      error.value = null
      
      const response = await api.post('/auth/login', credentials)
      
      if (response.data.access_token) {
        token.value = response.data.access_token
        user.value = response.data.user
        
        localStorage.setItem('token', token.value)
        localStorage.setItem('user', JSON.stringify(user.value))
        
        // 设置默认请求头
        api.defaults.headers.common['Authorization'] = `Bearer ${token.value}`
        
        router.push('/dashboard')
      }
      
      return { success: true, data: response.data }
    } catch (err) {
      error.value = err.response?.data?.error || '登录失败'
      return { success: false, error: error.value }
    } finally {
      isLoading.value = false
    }
  }

  async function logout() {
    try {
      await api.post('/auth/logout')
    } catch (err) {
      console.error('登出失败:', err)
    } finally {
      token.value = null
      user.value = null
      localStorage.removeItem('token')
      localStorage.removeItem('user')
      delete api.defaults.headers.common['Authorization']
      
      router.push('/login')
    }
  }

  async function loadUser() {
    if (!token.value) return
    
    try {
      const response = await api.get('/auth/profile')
      user.value = response.data.user
    } catch (err) {
      console.error('加载用户信息失败:', err)
      logout()
    }
  }

  // 初始化时加载用户信息
  if (token.value) {
    loadUser()
  }

  return {
    user,
    token,
    isLoading,
    error,
    isAuthenticated,
    username,
    register,
    login,
    logout,
    loadUser,
    api
  }
})