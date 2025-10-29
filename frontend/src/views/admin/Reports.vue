<template>
  <div class="reports-management">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>报告管理</span>
          <div>
            <el-button 
              type="danger" 
              @click="handleBatchDelete" 
              :disabled="selectedReports.length === 0"
              v-if="hasSelectedReports"
            >
              批量删除 ({{ selectedReports.length }})
            </el-button>
          </div>
        </div>
      </template>
      
      <el-table 
        :data="reports" 
        style="width: 100%" 
        v-loading="loading"
        @selection-change="handleSelectionChange"
      >
        <el-table-column type="selection" width="55" />
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="assignment.title" label="任务" />
        <el-table-column prop="user.username" label="学生" />
        <el-table-column prop="student_file.original_filename" label="原始文件名" />
        <el-table-column prop="student_file.unique_filename" label="系统文件名" />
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
            <el-button 
              size="small" 
              type="danger" 
              @click="handleDeleteReport(scope.row)"
            >
              删除
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<script>
import { ref, onMounted, computed } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { useRouter } from 'vue-router'
import api from '../../utils/api'

export default {
  name: 'AdminReports',
  setup() {
    const router = useRouter()
    const reports = ref([])
    const loading = ref(false)
    const selectedReports = ref([])
    const reprocessing = ref({}) // 用于跟踪正在重新处理的报告
    
    // 获取报告列表
    const fetchReports = async () => {
      loading.value = true
      try {
        const response = await api.get('/admin/reports')
        reports.value = response.data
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
      router.push(`/admin/reports/${report.id}`)
    }
    
    // 删除报告
    const handleDeleteReport = (report) => {
      ElMessageBox.confirm(
        `确定要删除报告 "${report.student_file.original_filename}" 吗？此操作将同时删除相关的学生文件和提交记录。`,
        '确认删除',
        {
          confirmButtonText: '确定',
          cancelButtonText: '取消',
          type: 'warning'
        }
      ).then(async () => {
        try {
          await api.delete(`/admin/reports/${report.id}`)
          ElMessage.success('删除成功')
          fetchReports()
        } catch (error) {
          ElMessage.error('删除失败：' + (error.response?.data?.message || '未知错误'))
        }
      }).catch(() => {
        // 取消删除
      })
    }
    
    // 批量删除报告
    const handleBatchDelete = () => {
      if (selectedReports.value.length === 0) {
        ElMessage.warning('请先选择要删除的报告')
        return
      }
      
      ElMessageBox.confirm(
        `确定要删除选中的 ${selectedReports.value.length} 个报告吗？此操作将同时删除相关的所有文件和记录。`,
        '确认批量删除',
        {
          confirmButtonText: '确定',
          cancelButtonText: '取消',
          type: 'warning'
        }
      ).then(async () => {
        try {
          // 获取选中报告的ID列表
          const reportIds = selectedReports.value.map(report => report.id)
          
          // 调用批量删除API
          await api.post('/admin/reports/batch-delete', { report_ids: reportIds })
          
          ElMessage.success('批量删除成功')
          fetchReports()
          selectedReports.value = [] // 清空选中项
        } catch (error) {
          ElMessage.error('批量删除失败：' + (error.response?.data?.message || '未知错误'))
        }
      }).catch(() => {
        // 取消删除
      })
    }
    
    // 处理表格选择变化
    const handleSelectionChange = (selection) => {
      selectedReports.value = selection
    }
    
    // 重新处理文件
    const handleReprocess = async (report) => {
      try {
        // 设置正在重新处理状态
        reprocessing.value = { ...reprocessing.value, [report.id]: true }
        
        // 调用重新处理API
        const response = await api.post(`/admin/reprocess/${report.file_id}`)
        
        ElMessage.success('文件重新处理完成')
        
        // 更新报告列表
        await fetchReports()
      } catch (error) {
        ElMessage.error('重新处理失败：' + (error.response?.data?.message || '未知错误'))
      } finally {
        // 清除正在重新处理状态
        reprocessing.value = { ...reprocessing.value, [report.id]: false }
      }
    }
    
    // 计算属性：是否有选中的报告
    const hasSelectedReports = computed(() => {
      return selectedReports.value.length > 0
    })
    
    // 初始化
    onMounted(() => {
      fetchReports()
    })
    
    return {
      reports,
      loading,
      selectedReports,
      reprocessing,
      hasSelectedReports,
      fetchReports,
      getScoreTagType,
      handleViewReport,
      handleDeleteReport,
      handleBatchDelete,
      handleSelectionChange,
      handleReprocess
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
</style>