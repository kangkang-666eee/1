import axios from 'axios'
import { ElMessage } from 'element-plus'
import { useUserStore } from '../store'

const request = axios.create({
  baseURL: 'http://localhost:8000/api/',
  timeout: 60000 // 增加超时时间到 60 秒，以防 AI 接口请求时间过长
})

// Request interceptor
request.interceptors.request.use(
  config => {
    const token = localStorage.getItem('token')
    if (token) {
      config.headers['Authorization'] = `Bearer ${token}`
    }
    return config
  },
  error => {
    return Promise.reject(error)
  }
)

// Response interceptor
request.interceptors.response.use(
  response => {
    return response.data
  },
  error => {
    if (error.response) {
      if (error.response.status === 401) {
        localStorage.removeItem('token')
        ElMessage.error('登录已过期，请重新登录')
        // Redirect to login if needed
      } else {
        ElMessage.error(error.response.data.detail || '请求失败')
      }
    } else {
      ElMessage.error('网络错误')
    }
    return Promise.reject(error)
  }
)

export default request
