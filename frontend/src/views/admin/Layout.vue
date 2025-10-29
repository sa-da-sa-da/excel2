<template>
  <el-container class="admin-layout">
    <el-aside width="200px">
      <el-menu
        :default-active="$route.path"
        class="admin-menu"
        router
        background-color="#545c64"
        text-color="#fff"
        active-text-color="#ffd04b"
      >
        <el-menu-item index="/admin">
          <el-icon><House /></el-icon>
          <span>首页</span>
        </el-menu-item>
        <el-sub-menu index="user-management">
          <template #title>
            <el-icon><User /></el-icon>
            <span>用户管理</span>
          </template>
          <el-menu-item index="/admin/users">用户列表</el-menu-item>
          <el-menu-item index="/admin/users/bulk-upload">批量上传</el-menu-item>
        </el-sub-menu>
        <el-menu-item index="/admin/templates">
          <el-icon><Document /></el-icon>
          <span>模板管理</span>
        </el-menu-item>
        <el-menu-item index="/admin/assignments">
          <el-icon><List /></el-icon>
          <span>任务管理</span>
        </el-menu-item>
        <el-menu-item index="/admin/reports">
          <el-icon><PieChart /></el-icon>
          <span>报告管理</span>
        </el-menu-item>
      </el-menu>
    </el-aside>
    
    <el-container>
      <el-header class="admin-header">
        <div class="header-title">管理员平台</div>
        <div class="header-actions">
          <el-dropdown @command="handleCommand">
            <span class="el-dropdown-link">
              {{ currentUser.username }}<el-icon class="el-icon--right"><ArrowDown /></el-icon>
            </span>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="logout">退出登录</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </el-header>
      
      <el-main>
        <router-view />
      </el-main>
    </el-container>
  </el-container>
</template>

<script>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessageBox } from 'element-plus'
import { House, User, Document, List, PieChart, ArrowDown } from '@element-plus/icons-vue'  // 添加图标导入
import api from '../../utils/api'

export default {
  name: 'AdminLayout',
  components: {
    House, User, Document, List, PieChart, ArrowDown  // 注册图标组件
  },
  setup() {
    const router = useRouter()
    const currentUser = ref({})
    
    onMounted(() => {
      // 获取当前用户信息
      const userStr = localStorage.getItem('user')
      if (userStr) {
        currentUser.value = JSON.parse(userStr)
      }
    })
    
    const handleCommand = async (command) => {
      if (command === 'logout') {
        try {
          await api.post('/auth/logout')
        } catch (error) {
          // 忽略登出错误
        }
        
        // 清除本地存储
        localStorage.removeItem('token')
        localStorage.removeItem('user')
        
        // 跳转到登录页
        router.push('/login')
      }
    }
    
    return {
      currentUser,
      handleCommand
    }
  }
}
</script>

<style scoped>
.admin-layout {
  height: 100vh;
}

.admin-menu {
  height: 100%;
}

.admin-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  background-color: #fff;
  border-bottom: 1px solid #eee;
  padding: 0 20px;
}

.header-title {
  font-size: 18px;
  font-weight: bold;
}

.header-actions {
  display: flex;
  align-items: center;
}

.el-dropdown-link {
  cursor: pointer;
  color: #333;
}
</style>