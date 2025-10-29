<template>
  <div class="report-detail">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>报告详情</span>
          <el-button @click="goBack">返回</el-button>
        </div>
      </template>
      
      <div v-if="report" class="report-content">
        <!-- 基本信息 -->
        <el-descriptions title="基本信息" :column="2" border>
          <el-descriptions-item label="报告ID">{{ report.id }}</el-descriptions-item>
          <el-descriptions-item label="学生">{{ report.user?.username || 'N/A' }}</el-descriptions-item>
          <el-descriptions-item label="任务">{{ report.assignment?.title || 'N/A' }}</el-descriptions-item>
          <el-descriptions-item label="模板文件">{{ report.template?.original_filename || 'N/A' }}</el-descriptions-item>
          <el-descriptions-item label="学生文件">{{ report.student_file?.original_filename || 'N/A' }}</el-descriptions-item>
          <el-descriptions-item label="总分">
            <el-tag :type="getScoreTagType(report.total_score)">
              {{ report.total_score }}{{ getMaxScore() ? '/' + getMaxScore() : '' }}
            </el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="生成时间">{{ formatDate(report.generated_at) }}</el-descriptions-item>
        </el-descriptions>
        
        <!-- 评分点详情 -->
        <el-card class="module-scores-card" shadow="never" v-if="scoringPointDetails.length > 0">
          <template #header>
            <span>评分点详情</span>
          </template>
          
          <el-table :data="scoringPointDetails" style="width: 100%">
            <el-table-column prop="name" label="评分点">
              <template #default="scope">
                <span :class="{'combo-item': scope.row.type === 'scoring_item'}">
                  {{ scope.row.name }}
                  <el-tag v-if="scope.row.type === 'scoring_item'" size="small" type="success">组合</el-tag>
                </span>
              </template>
            </el-table-column>
            <el-table-column prop="points" label="分值" />
            <el-table-column prop="earned" label="得分" />
            <el-table-column prop="status" label="状态">
              <template #default="scope">
                <el-tag :type="scope.row.correct ? 'success' : 'danger'">
                  {{ scope.row.correct ? '正确' : '错误' }}</el-tag>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
        
        <!-- 各模块得分（仅在使用旧格式时显示） -->
        <el-card class="module-scores-card" shadow="never" v-if="moduleScores.length > 0">
          <template #header>
            <span>各模块得分</span>
          </template>
          
          <el-table :data="moduleScores" style="width: 100%">
            <el-table-column prop="module" label="模块" />
            <el-table-column prop="matchRatio" label="匹配度" />
            <el-table-column prop="score" label="得分" />
          </el-table>
        </el-card>
        
        <!-- 错误详情 -->
        <el-card class="errors-card" shadow="never">
          <template #header>
            <span>错误详情</span>
          </template>
          
          <div v-if="hasErrors">
            <!-- 新格式：基于评分点的错误详情 -->
            <div v-if="Array.isArray(errorDetails) && errorDetails.length > 0">
              <ul>
                <li v-for="(error, index) in errorDetails" :key="index">{{ error }}</li>
              </ul>
            </div>
            <!-- 旧格式：基于模块的错误详情 -->
            <div v-else-if="errorDetails && Object.keys(errorDetails).length > 0">
              <div v-for="(errors, module) in errorDetails" :key="module" class="error-section">
                <h4>{{ getModuleName(module) }}</h4>
                <ul>
                  <li v-for="(error, index) in errors" :key="index">{{ error }}</li>
                </ul>
              </div>
            </div>
            <!-- 没有具体错误信息时显示默认信息 -->
            <div v-else>
              <p>部分评分点未通过检查，但未提供详细错误信息。</p>
            </div>
          </div>
          <div v-else>
            <el-empty description="没有发现错误" />
          </div>
        </el-card>
      </div>
      
      <div v-else class="loading-container">
        <el-skeleton v-if="loading" />
        <el-empty v-else description="未找到报告数据" />
      </div>
    </el-card>
  </div>
</template>

<script>
import { ref, onMounted, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import api from '../../utils/api'

export default {
  name: 'AdminReportDetail',
  setup() {
    const route = useRoute()
    const router = useRouter()
    const report = ref(null)
    const loading = ref(false)
    
    // 获取报告详情
    const fetchReport = async (reportId) => {
      loading.value = true
      try {
        console.log('Fetching report with ID:', reportId)
        const response = await api.get(`/admin/reports/${reportId}`)
        console.log('Report data received:', response.data)
        report.value = response.data
      } catch (error) {
        console.error('获取报告详情失败:', error)
        ElMessage.error('获取报告详情失败：' + (error.response?.data?.message || '未知错误'))
      } finally {
        loading.value = false
      }
    }
    
    // 根据分数获取标签类型
    const getScoreTagType = (score) => {
      if (score >= 90) return 'success'
      if (score >= 80) return 'warning'
      if (score >= 60) return ''
      return 'danger'
    }
    
    // 获取最大得分
    const getMaxScore = () => {
      if (!report.value || !report.value.score_details || !report.value.score_details.scores) {
        return 0
      }
      
      // 检查是否是基于评分点的新格式
      if (report.value.score_details.scores.max_score !== undefined) {
        return report.value.score_details.scores.max_score
      }
      
      return 0
    }
    
    // 获取模块名称
    const getModuleName = (moduleKey) => {
      const moduleNames = {
        'data_entry': '数据录入与编辑',
        'formulas': '公式与函数',
        'formats': '格式设置',
        'data_processing': '数据处理',
        'charts': '图表制作',
        'pivot_tables': '数据透视表'
      }
      return moduleNames[moduleKey] || moduleKey
    }
    
    // 格式化日期
    const formatDate = (dateString) => {
      if (!dateString) return 'N/A'
      try {
        const date = new Date(dateString)
        return date.toLocaleString('zh-CN')
      } catch (e) {
        return 'N/A'
      }
    }
    
    // 计算属性：评分点详情
    const scoringPointDetails = computed(() => {
      if (!report.value || !report.value.score_details || !report.value.score_details.scores) {
        return []
      }
      
      // 检查是否是基于评分点的新格式
      if (report.value.score_details.scores.details) {
        // 新格式：基于评分点
        // 只显示组合得分项（scoring_item类型）
        const scoringItems = report.value.score_details.scores.details.filter(point => point.type === 'scoring_item');
        
        return scoringItems.map(point => ({
          name: point.name,
          points: point.points,
          earned: point.earned,
          correct: point.correct,
          status: point.correct ? '正确' : '错误',
          type: point.type
        }))
      } else {
        // 旧格式：基于模块
        const scores = report.value.score_details.scores
        const moduleScores = []
        
        for (const [module, scoreInfo] of Object.entries(scores)) {
          if (module !== 'total') {
            moduleScores.push({
              module: getModuleName(module),
              matchRatio: (scoreInfo.match_ratio * 100).toFixed(1) + '%',
              score: scoreInfo.score
            })
          }
        }
        
        return moduleScores
      }
    })
    
    // 计算属性：模块得分
    const moduleScores = computed(() => {
      if (!report.value || !report.value.score_details || !report.value.score_details.scores) {
        return []
      }
      
      // 检查是否是基于评分点的新格式
      if (report.value.score_details.scores && report.value.score_details.scores.details) {
        // 新格式：基于评分点，返回空数组因为已经在scoringPointDetails中处理
        return []
      } else {
        // 旧格式：基于模块
        const scores = report.value.score_details.scores
        const moduleScores = []
        
        for (const [module, scoreInfo] of Object.entries(scores)) {
          if (module !== 'total') {
            moduleScores.push({
              module: getModuleName(module),
              matchRatio: (scoreInfo.match_ratio * 100).toFixed(1) + '%',
              score: scoreInfo.score
            })
          }
        }
        
        return moduleScores
      }
    })
    
    // 计算属性：错误详情
    const errorDetails = computed(() => {
      if (!report.value || !report.value.score_details || !report.value.score_details.errors) {
        return []
      }
      
      // 检查是否是基于评分点的新格式
      if (report.value.score_details.scores && report.value.score_details.scores.details) {
        // 新格式：基于评分点，返回错误列表
        return report.value.score_details.errors || []
      } else {
        // 旧格式：返回错误对象
        return report.value.score_details.errors || {}
      }
    })
    
    // 计算属性：检查是否有错误
    const hasErrors = computed(() => {
      if (!report.value || !report.value.score_details) {
        return false
      }
      
      // 检查是否是基于评分点的新格式
      if (report.value.score_details.scores && report.value.score_details.scores.details) {
        // 新格式：检查是否有评分点错误或错误详情
        const hasScoringPointErrors = report.value.score_details.scores.details.some(point => !point.correct)
        const hasErrorDetails = report.value.score_details.errors && report.value.score_details.errors.length > 0
        return hasScoringPointErrors || hasErrorDetails
      } else {
        // 旧格式：检查错误列表
        if (!report.value.score_details.errors) {
          return false
        }
        
        const errors = report.value.score_details.errors
        for (const errorList of Object.values(errors)) {
          if (errorList && errorList.length > 0) {
            return true
          }
        }
        return false
      }
    })
    
    // 返回上一页
    const goBack = () => {
      router.go(-1)
    }
    
    // 初始化
    onMounted(() => {
      const reportId = route.params.id
      console.log('Report ID from route params:', reportId)
      if (reportId) {
        fetchReport(reportId)
      } else {
        ElMessage.error('未提供报告ID')
      }
    })
    
    return {
      report,
      loading,
      fetchReport,
      getScoreTagType,
      getMaxScore,
      getModuleName,
      formatDate,
      moduleScores,
      scoringPointDetails,
      errorDetails,
      hasErrors,
      goBack
    }
  }
}
</script>

<style scoped>
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.report-content {
  padding: 20px 0;
}

.module-scores-card {
  margin: 20px 0;
}

.errors-card {
  margin: 20px 0;
}

.error-section {
  margin-bottom: 20px;
}

.error-section h4 {
  margin-bottom: 10px;
  color: #333;
}

.error-section ul {
  padding-left: 20px;
}

.loading-container {
  padding: 50px 0;
  text-align: center;
}

/* 组合得分项样式 */
.combo-item {
  font-weight: bold;
  color: #409eff;
}
</style>