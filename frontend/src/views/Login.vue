<template>
  <div class="login-page">
    <div class="login-container">
      <el-card class="login-card">
        <template #header>
          <div class="login-header">
            <h2>Excel自动评分系统</h2>
          </div>
        </template>
        
        <el-form 
          :model="loginForm" 
          :rules="loginRules" 
          ref="loginFormRef"
          @submit.prevent="handleLogin"
        >
          <el-form-item prop="username">
            <el-input 
              v-model="loginForm.username" 
              placeholder="请输入账号"
              prefix-icon="User"
              clearable
            />
          </el-form-item>
          
          <el-form-item prop="password">
            <el-input 
              v-model="loginForm.password" 
              type="password" 
              placeholder="请输入密码"
              prefix-icon="Lock"
              show-password
            />
          </el-form-item>
          
          <el-form-item>
            <el-button 
              type="primary" 
              native-type="submit" 
              :loading="loading"
              style="width: 100%"
            >
              登录
            </el-button>
          </el-form-item>
        </el-form>
      </el-card>
    </div>
  </div>
</template>

<script>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import api from '../utils/api'

export default {
  name: 'Login',
  setup() {
    const router = useRouter()
    const loading = ref(false)
    
    const loginForm = ref({
      username: '',
      password: ''
    })
    
    const loginFormRef = ref(null)
    
    const loginRules = {
      username: [
        { required: true, message: '请输入账号', trigger: 'blur' }
      ],
      password: [
        { required: true, message: '请输入密码', trigger: 'blur' }
      ]
    }
    
    const handleLogin = async () => {
      if (!loginFormRef.value) return
      
      loginFormRef.value.validate(async (valid) => {
        if (valid) {
          loading.value = true
          try {
            console.log('开始登录请求')
            const response = await api.post('/auth/login', loginForm.value)
            console.log('登录响应:', response)
            
            // 检查响应数据
            if (!response.data || !response.data.access_token) {
              throw new Error('登录响应中没有令牌')
            }
            
            // 保存token和用户信息
            console.log('保存令牌到localStorage')
            localStorage.setItem('token', response.data.access_token)
            localStorage.setItem('user', JSON.stringify(response.data.user))
            
            // 验证令牌是否保存成功
            const savedToken = localStorage.getItem('token')
            console.log('保存的令牌:', savedToken)
            
            // 跳转到相应角色的首页
            console.log('用户角色:', response.data.user.role)
            if (response.data.user.role === 'admin') {
              console.log('跳转到管理员页面')
              router.push('/admin')
            } else {
              console.log('跳转到学生页面')
              router.push('/student')
            }
            
            ElMessage.success('登录成功')
          } catch (error) {
            console.error('登录失败:', error)
            ElMessage.error('登录失败：' + (error.response?.data?.message || error.message || '未知错误'))
          } finally {
            loading.value = false
          }
        }
      })
    }
    
    return {
      loginForm,
      loginFormRef,
      loginRules,
      loading,
      handleLogin
    }
  }
}
</script>

<style scoped>
.login-page {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 100vh;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.login-container {
  width: 100%;
  max-width: 400px;
  padding: 20px;
}

.login-card {
  border-radius: 10px;
  box-shadow: 0 10px 30px rgba(0, 0, 0, 0.2);
}

.login-header {
  text-align: center;
}

.login-header h2 {
  margin: 0;
  color: #333;
}

.el-form-item {
  margin-bottom: 20px;
}
</style>