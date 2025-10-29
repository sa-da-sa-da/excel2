<template>
  <div class="dashboard">
    <el-row :gutter="20">
      <el-col :span="24">
        <el-card class="welcome-card">
          <h3>欢迎使用Excel自动评分系统</h3>
          <p>管理员 {{ currentUser.username }}，您可以在这里管理用户、模板和查看所有评分报告。</p>
        </el-card>
      </el-col>
    </el-row>
    
    <el-row :gutter="20" class="stats-row">
      <el-col :span="6" v-for="stat in stats" :key="stat.title">
        <el-card class="stat-card">
          <div class="stat-content">
            <div class="stat-number">{{ stat.value }}</div>
            <div class="stat-label">{{ stat.title }}</div>
          </div>
        </el-card>
      </el-col>
    </el-row>
    
    <el-row :gutter="20" class="quick-actions">
      <el-col :span="24">
        <el-card>
          <h4>快捷操作</h4>
          <div class="actions-grid">
            <el-button type="primary" @click="$router.push('/admin/users')">
              <el-icon><User /></el-icon>
              <span>用户管理</span>
            </el-button>
            <el-button type="success" @click="$router.push('/admin/templates')">
              <el-icon><Document /></el-icon>
              <span>模板管理</span>
            </el-button>
            <el-button type="warning" @click="$router.push('/admin/reports')">
              <el-icon><DocumentChecked /></el-icon>
              <span>报告管理</span>
            </el-button>
            <el-button type="info" @click="handleBatchProcess">
              <el-icon><Upload /></el-icon>
              <span>批量处理</span>
            </el-button>
          </div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import api from '../../utils/api'

export default {
  name: 'AdminDashboard',
  setup() {
    const router = useRouter()
    const currentUser = ref({})
    const stats = ref([
      { title: '用户总数', value: 0 },
      { title: '模板数量', value: 0 },
      { title: '报告总数', value: 0 },
      { title: '今日报告', value: 0 }
    ])
    
    // 获取统计数据
    const fetchStats = async () => {
      try {
        // 使用新的统计接口
        const response = await api.get('/admin/stats')
        const data = response.data
        
        // 更新统计数据
        stats.value = [
          { title: '用户总数', value: data.users },
          { title: '模板数量', value: data.templates },
          { title: '报告总数', value: data.reports },
          { title: '今日报告', value: data.today_reports }
        ]
      } catch (error) {
        ElMessage.error('获取统计数据失败：' + (error.response?.data?.message || '未知错误'))
      }
    }
    
    onMounted(() => {
      // 获取当前用户信息
      const userStr = localStorage.getItem('user')
      if (userStr) {
        currentUser.value = JSON.parse(userStr)
      }
      
      // 获取统计数据
      fetchStats()
    })
    
    const handleBatchProcess = () => {
      ElMessage.info('批量处理功能待实现')
    }
    
    return {
      currentUser,
      stats,
      handleBatchProcess
    }
  }
}
</script>

<style scoped>
.dashboard {
  padding: 20px;
}

.welcome-card {
  margin-bottom: 20px;
  background: linear-gradient(to right, #4481eb, #04befe);
  color: white;
}

.welcome-card h3 {
  font-size: 22px;
  margin-bottom: 10px;
}

.stats-row {
  margin-bottom: 20px;
}

.stat-card {
  height: 120px;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.3s ease;
}

.stat-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 10px 20px rgba(0, 0, 0, 0.1);
}

.stat-content {
  text-align: center;
}

.stat-number {
  font-size: 36px;
  font-weight: bold;
  margin-bottom: 5px;
  color: #409EFF;
}

.stat-label {
  font-size: 14px;
  color: #606266;
}

.quick-actions h4 {
  margin-bottom: 20px;
  font-size: 18px;
}

.actions-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 15px;
}

.actions-grid .el-button {
  height: 100px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
}

.actions-grid .el-button .el-icon {
  font-size: 24px;
  margin-bottom: 10px;
}

.charts-row {
  margin-bottom: 20px;
}

.chart-card {
  height: 350px;
}

.chart-header {
  margin-bottom: 15px;
}

.chart-container {
  height: 280px;
}

.recent-activities {
  margin-bottom: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 15px;
}

@media (max-width: 768px) {
  .actions-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}
</style>