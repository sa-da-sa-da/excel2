<template>
  <div class="dashboard">
    <el-card class="welcome-card">
      <h3>欢迎使用Excel自动评分系统</h3>
      <p>学生 {{ currentUser.username }}，您可以在这里查看任务列表并上传Excel文件。</p>
    </el-card>
    
    <el-row :gutter="20" class="stats-row">
      <el-col :span="8">
        <el-card class="stat-card">
          <div class="stat-content">
            <div class="stat-number">{{ stats.uploaded }}</div>
            <div class="stat-label">已上传文件</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="8">
        <el-card class="stat-card">
          <div class="stat-content">
            <div class="stat-number">{{ stats.reports }}</div>
            <div class="stat-label">生成报告</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="8">
        <el-card class="stat-card">
          <div class="stat-content">
            <div class="stat-number">{{ stats.averageScore }}</div>
            <div class="stat-label">平均分</div>
          </div>
        </el-card>
      </el-col>
    </el-row>
    
    <el-card class="quick-actions">
      <h4>快捷操作</h4>
      <div class="actions-grid">
        <el-button type="primary" @click="$router.push('/student/assignments')">
          <el-icon><List /></el-icon>
          <span>任务列表</span>
        </el-button>
        <el-button type="success" @click="$router.push('/student/reports')">
          <el-icon><Document /></el-icon>
          <span>查看报告</span>
        </el-button>
      </div>
    </el-card>
    
    <el-card class="instructions">
      <h4>使用说明</h4>
      <ol>
        <li>点击"任务列表"按钮，查看老师发布的任务</li>
        <li>选择任务并上传您的Excel文件</li>
        <li>系统将自动与模板进行对比评分</li>
        <li>评分完成后，您可以在"查看报告"中查看详细结果</li>
        <li>如有疑问，请联系您的老师</li>
      </ol>
    </el-card>
  </div>
</template>

<script>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import api from '../../utils/api'

export default {
  name: 'StudentDashboard',
  setup() {
    const router = useRouter()
    const currentUser = ref({})
    const stats = ref({
      uploaded: 0,
      reports: 0,
      averageScore: 0
    })
    
    // 获取统计数据
    const fetchStats = async () => {
      try {
        // 获取学生文件数量
        // 注意：这里需要一个API来获取学生上传的文件数量
        // 暂时使用报告数量作为替代
        const reportResponse = await api.get('/student/reports')
        const reports = reportResponse.data
        const reportCount = reports.length
        
        // 计算平均分
        let totalScore = 0
        if (reports.length > 0) {
          totalScore = reports.reduce((sum, report) => sum + report.total_score, 0)
        }
        const averageScore = reports.length > 0 ? (totalScore / reports.length).toFixed(1) : 0
        
        // 更新统计数据
        stats.value = {
          uploaded: reportCount, // 暂时使用报告数量作为上传文件数量
          reports: reportCount,
          averageScore: parseFloat(averageScore)
        }
      } catch (error) {
        console.error('获取统计数据失败：', error)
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
    
    return {
      currentUser,
      stats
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
}

.stats-row {
  margin-bottom: 20px;
}

.stat-card {
  text-align: center;
}

.stat-content {
  padding: 20px 0;
}

.stat-number {
  font-size: 24px;
  font-weight: bold;
  color: #409eff;
}

.stat-label {
  font-size: 14px;
  color: #666;
  margin-top: 10px;
}

.quick-actions {
  margin-top: 20px;
  margin-bottom: 20px;
}

.actions-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(150px, 1fr));
  gap: 20px;
  margin-top: 20px;
}

.actions-grid .el-button {
  height: 80px;
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
}

.actions-grid .el-button span {
  margin-top: 10px;
}

.instructions {
  margin-top: 20px;
}

.instructions ol {
  padding-left: 20px;
}

.instructions li {
  margin-bottom: 10px;
}
</style>