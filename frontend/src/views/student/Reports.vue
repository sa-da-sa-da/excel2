<template>
  <div class="student-reports">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>我的报告</span>
        </div>
      </template>
      
      <!-- 报告表格 -->
      <el-table :data="reports" style="width: 100%" v-loading="loading">
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="assignment.title" label="任务" />
        <el-table-column prop="template.original_filename" label="模板" />
        <el-table-column prop="student_file.original_filename" label="文件名" />
        <el-table-column prop="total_score" label="总分" width="100">
          <template #default="scope">
            <el-tag :type="getScoreTagType(scope.row.total_score)">
              {{ scope.row.total_score }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="generated_at" label="生成时间" width="180" />
        <el-table-column label="操作" width="200">
          <template #default="scope">
            <el-button size="small" @click="handleViewReport(scope.row)">查看</el-button>
            <el-button size="small" @click="handleHideReport(scope.row)">隐藏</el-button>
          </template>
        </el-table-column>
      </el-table>
      
      <!-- 分页 -->
      <div class="pagination-container">
        <el-pagination
          v-model:current-page="pagination.currentPage"
          v-model:page-size="pagination.pageSize"
          :page-sizes="[10, 20, 50]"
          :total="pagination.total"
          layout="total, sizes, prev, pager, next, jumper"
          @size-change="handleSizeChange"
          @current-change="handleCurrentChange"
        />
      </div>
    </el-card>
  </div>
</template>

<script>
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { useRouter } from 'vue-router'
import api from '../../utils/api'

export default {
  name: 'StudentReports',
  setup() {
    const router = useRouter()
    const reports = ref([])
    const loading = ref(false)
    
    // 分页
    const pagination = ref({
      currentPage: 1,
      pageSize: 10,
      total: 0
    })
    
    // 获取报告列表
    const fetchReports = async () => {
      loading.value = true
      try {
        // 从后端API获取报告列表
        const response = await api.get('/student/reports')
        reports.value = response.data
        pagination.value.total = reports.value.length
      } catch (error) {
        ElMessage.error('获取报告列表失败：' + (error.response?.data?.message || '未知错误'))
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
    
    // 查看报告
    const handleViewReport = (report) => {
      // 跳转到报告详情页
      router.push(`/student/reports/${report.id}`)
    }
    
    // 隐藏报告（学生不能真正删除报告，只能隐藏）
    const handleHideReport = (report) => {
      ElMessageBox.confirm(
        `确定要隐藏报告 "${report.student_file.original_filename}" 吗？隐藏后您将无法在列表中看到此报告，但管理员仍可查看。`,
        '确认隐藏',
        {
          confirmButtonText: '确定',
          cancelButtonText: '取消',
          type: 'warning'
        }
      ).then(async () => {
        try {
          // 调用隐藏API
          await api.post(`/student/reports/${report.id}/hide`)
          ElMessage.success('报告已隐藏')
          // 重新获取报告列表
          fetchReports()
        } catch (error) {
          ElMessage.error('隐藏失败：' + (error.response?.data?.message || '未知错误'))
        }
      }).catch(() => {
        // 取消隐藏
      })
    }
    
    // 下载报告
    const handleDownloadReport = (report) => {
      ElMessage.info(`开始下载报告: ${report.student_file.original_filename}`)
      // 实际项目中这里应该调用下载接口
    }
    
    // 分页相关
    const handleSizeChange = (val) => {
      pagination.value.pageSize = val
      fetchReports()
    }
    
    const handleCurrentChange = (val) => {
      pagination.value.currentPage = val
      fetchReports()
    }
    
    // 初始化
    onMounted(() => {
      fetchReports()
    })
    
    return {
      reports,
      loading,
      pagination,
      fetchReports,
      getScoreTagType,
      handleViewReport,
      handleHideReport,
      handleDownloadReport,
      handleSizeChange,
      handleCurrentChange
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

.pagination-container {
  margin-top: 20px;
  display: flex;
  justify-content: center;
}
</style>