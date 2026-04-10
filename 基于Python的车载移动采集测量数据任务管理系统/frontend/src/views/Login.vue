<template>
  <div class="login-container">
    <div class="login-box">
      <div class="login-header">
        <h2>用户登录 <span class="en-title">/ LOGIN</span></h2>
        <div class="header-line"></div>
      </div>
      
      <el-form :model="form" :rules="rules" ref="loginForm" class="custom-login-form">
        <el-form-item prop="username">
          <div class="input-group">
            <div class="input-label">
              <el-icon class="label-icon"><User /></el-icon>
              <span>用户名:</span>
            </div>
            <el-input v-model="form.username" class="custom-input"></el-input>
          </div>
        </el-form-item>
        
        <el-form-item prop="password">
          <div class="input-group">
            <div class="input-label">
              <el-icon class="label-icon"><Lock /></el-icon>
              <span>密&nbsp;&nbsp;&nbsp;码:</span>
            </div>
            <el-input type="password" v-model="form.password" class="custom-input"></el-input>
          </div>
        </el-form-item>

        <el-form-item prop="role">
          <div class="role-group">
            <el-radio-group v-model="form.role">
              <el-radio label="admin">系统管理员</el-radio>
              <el-radio label="manager">项目经理</el-radio>
              <el-radio label="operator">外业采集人员</el-radio>
            </el-radio-group>
          </div>
        </el-form-item>

        <div class="action-group">
          <el-button type="primary" @click="handleLogin" :loading="loading" class="action-btn login-btn">登 录</el-button>
          <el-button @click="resetForm" class="action-btn reset-btn">重 置</el-button>
        </div>
      </el-form>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '../store'
import request from '../utils/request'
import { ElMessage } from 'element-plus'
import { User, Lock } from '@element-plus/icons-vue'

const router = useRouter()
const userStore = useUserStore()
const loginForm = ref(null)
const loading = ref(false)

const form = reactive({
  username: '',
  password: '',
  role: 'admin' // 默认选中系统管理员
})

const rules = {
  username: [{ required: true, message: '请输入用户名', trigger: 'blur' }],
  password: [{ required: true, message: '请输入密码', trigger: 'blur' }],
  role: [{ required: true, message: '请选择角色', trigger: 'change' }]
}

const resetForm = () => {
  if (loginForm.value) {
    loginForm.value.resetFields()
  }
}

const handleLogin = async () => {
  if (!loginForm.value) return
  await loginForm.value.validate(async (valid) => {
    if (valid) {
      loading.value = true
      try {
        const res = await request.post('/token/', {
          username: form.username,
          password: form.password
        })
        userStore.setToken(res.access)
        // For simplicity, we just save a basic info. Real app would fetch user details here.
        const tokenParts = res.access.split('.')
        const payload = JSON.parse(atob(tokenParts[1]))
        
        // Fetch real user info to get the role
        const userInfoRes = await request.get(`/users/${payload.user_id}/`)
        
        // 校验选择的角色与实际角色是否一致
        if (userInfoRes.role !== form.role) {
          ElMessage.error('选择的登录角色与账号实际角色不符，请重新选择')
          // 清除可能缓存的token
          localStorage.removeItem('token')
          userStore.token = ''
          return
        }

        userStore.setUserInfo({ 
          id: userInfoRes.id,
          username: userInfoRes.username,
          role: userInfoRes.role
        })
        ElMessage.success('登录成功')
        router.push('/')
      } catch (error) {
        console.error(error)
      } finally {
        loading.value = false
      }
    }
  })
}
</script>

<style scoped>
.login-container {
  display: flex;
  justify-content: center;
  align-items: center;
  height: 100vh;
  background-color: #e6f0fa; /* 类似图中的淡蓝色背景 */
}

.login-box {
  width: 450px;
  background: transparent;
  padding: 20px;
}

.login-header {
  margin-bottom: 30px;
}

.login-header h2 {
  color: #1f5b9c; /* 深蓝色标题 */
  font-size: 24px;
  font-weight: bold;
  margin: 0 0 10px 0;
  display: flex;
  align-items: baseline;
}

.en-title {
  color: #999;
  font-size: 18px;
  font-weight: normal;
  margin-left: 10px;
  font-style: italic;
}

.header-line {
  height: 2px;
  background: linear-gradient(to right, #1f5b9c 30%, transparent 100%);
  width: 100%;
}

.custom-login-form {
  padding: 10px;
}

.input-group {
  display: flex;
  align-items: center;
  width: 100%;
}

.input-label {
  display: flex;
  align-items: center;
  width: 80px;
  color: #1f5b9c;
  font-weight: bold;
  font-size: 14px;
}

.label-icon {
  margin-right: 5px;
  font-size: 16px;
}

.custom-input {
  flex: 1;
}

.role-group {
  margin-left: 80px; /* 对齐输入框 */
  margin-top: 10px;
}

:deep(.el-radio-group) {
  display: flex;
  flex-direction: row;
  flex-wrap: nowrap;
  gap: 15px; /* 调整间距以确保能在一行显示 */
}

:deep(.el-radio) {
  color: #1f5b9c;
  margin-right: 0; /* 移除默认的右边距，使用 gap 控制 */
}

.action-group {
  margin-left: 80px;
  margin-top: 20px;
  display: flex;
  gap: 20px;
}

.action-btn {
  width: 80px;
  border-radius: 4px;
  font-weight: bold;
  letter-spacing: 2px;
}

.login-btn {
  background-color: #4080c0;
  border-color: #4080c0;
}

.reset-btn {
  background-color: #4080c0;
  border-color: #4080c0;
  color: white;
}

.reset-btn:hover {
  background-color: #5c9ce6;
  border-color: #5c9ce6;
  color: white;
}
</style>
