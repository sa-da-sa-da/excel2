<template>
  <div class="assignments">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>任务列表</span>
        </div>
      </template>
      
      <el-table :data="assignments" style="width: 100%" v-loading="loading">
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="title" label="任务标题" />
        <el-table-column prop="description" label="描述" />
        <el-table-column prop="deadline" label="截止时间" width="180" />
        <el-table-column label="状态" width="120">
          <template #default="scope">
            <el-tag :type="getStatusTagType(scope.row)">
              {{ getStatusText(scope.row) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="250">
          <template #default="scope">
            <el-button 
              size="small" 
              @click="handleDownloadTaskFile(scope.row)"
              :disabled="!scope.row.task_file_id || scope.row.task_file_id === 0 || scope.row.task_file_id === '0'"
            >
              下载任务
            </el-button>
            <el-button 
              size="small" 
              type="primary" 
              @click="handleUpload(scope.row)"
            >
              {{ hasSubmitted(scope.row) ? '重新提交' : '上传文件' }}
            </el-button>
            <el-button 
              size="small" 
              @click="handleViewReport(scope.row)"
              :disabled="!hasSubmitted(scope.row)"
            >
              查看报告
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
    
    <!-- 上传对话框 -->
    <el-dialog 
      title="上传文件" 
      v-model="uploadDialogVisible" 
      width="500px"
      :close-on-click-modal="false"
    >
      <el-form 
        :model="uploadForm" 
        :rules="uploadRules" 
        ref="uploadFormRef"
        label-width="80px"
      >
        <el-form-item label="任务">
          <el-input v-model="currentAssignment.title" disabled />
        </el-form-item>
        
      
        
        <el-form-item label="文件" prop="file">
          <el-upload
            class="upload-demo"
            drag
            :auto-upload="false"
            :show-file-list="true"
            :on-change="handleFileChange"
            :on-remove="handleFileRemove"
            :limit="1"
            :file-list="fileList"
          >
            <el-icon class="el-icon--upload"><UploadFilled /></el-icon>
            <div class="el-upload__text">
              将文件拖到此处，或<em>点击上传</em>
            </div>
            <template #tip>
              <div class="el-upload__tip">
                只能上传xlsx文件，且不超过16MB
              </div>
            </template>
          </el-upload>
        </el-form-item>
      </el-form>
      
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="uploadDialogVisible = false">取消</el-button>
          <el-button 
            type="primary" 
            @click="submitUpload" 
            :loading="uploading"
            :disabled="!uploadForm.file"
          >
            {{ hasSubmitted(currentAssignment) ? '重新提交' : '确定上传' }}
          </el-button>
        </span>
      </template>
    </el-dialog>
  </div>
</template>

<script>
import { ref, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { UploadFilled } from '@element-plus/icons-vue'  // 导入图标组件
import api from '../../utils/api'

export default {
  name: 'StudentAssignments',
  components: {
    UploadFilled  // 注册图标组件
  },
  setup() {
    const router = useRouter()
    const assignments = ref([])
    const loading = ref(false)
    const uploadDialogVisible = ref(false)
    const uploading = ref(false)
    const currentAssignment = ref({})
    const reports = ref([])
    
    const uploadForm = ref({
      file: null
    })
    const uploadFormRef = ref(null)
    const fileList = ref([])
    
    const uploadRules = {
      file: [
        { required: true, message: '请选择文件', trigger: 'change' }
      ]
    }
    
    // 获取任务列表
    const fetchAssignments = async () => {
      loading.value = true
      try {
        // 获取任务列表
        const assignmentResponse = await api.get('/student/assignments')
        console.log('Assignment data:', assignmentResponse.data) // 调试信息
        // 添加更多调试信息
        if (assignmentResponse.data && assignmentResponse.data.length > 0) {
          console.log('First assignment:', assignmentResponse.data[0])
          console.log('First assignment task_file_id:', assignmentResponse.data[0].task_file_id)
          console.log('First assignment task_file_id type:', typeof assignmentResponse.data[0].task_file_id)
        }
        assignments.value = assignmentResponse.data
        
        // 获取报告列表
        const reportResponse = await api.get('/student/reports')
        reports.value = reportResponse.data
      } catch (error) {
        ElMessage.error('获取任务列表失败：' + (error.response?.data?.message || '未知错误'))
      } finally {
        loading.value = false
      }
    }
    
    // 检查是否已提交
    const hasSubmitted = (assignment) => {
      return reports.value.some(report => report.assignment_id === assignment.id)
    }
    
    // 获取状态文本
    const getStatusText = (assignment) => {
      if (hasSubmitted(assignment)) {
        const report = reports.value.find(r => r.assignment_id === assignment.id)
        return report.is_completed ? '已完成' : '已提交'
      }
      return '未提交'
    }
    
    // 获取状态标签类型
    const getStatusTagType = (assignment) => {
      if (hasSubmitted(assignment)) {
        const report = reports.value.find(r => r.assignment_id === assignment.id)
        return report.is_completed ? 'success' : 'warning'
      }
      return 'info'
    }
    
    // 处理上传
    const handleUpload = (assignment) => {
      currentAssignment.value = assignment
      uploadForm.value.file = null
      fileList.value = []
      uploadDialogVisible.value = true
    }
    
    // 处理文件变更
    const handleFileChange = (file, fileList) => {
      uploadForm.value.file = file
      fileList.value = fileList
    }
    
    // 移除文件
    const handleFileRemove = (file, fileList) => {
      uploadForm.value.file = null
      fileList.value = []
    }
    
    // 提交上传
    const submitUpload = async () => {
      if (!uploadForm.value.file) {
        ElMessage.error('请选择文件')
        return
      }
      
      uploading.value = true
      try {
        // 创建FormData对象来上传文件
        const formData = new FormData()
        formData.append('file', uploadForm.value.file.raw)
        formData.append('assignment_id', currentAssignment.value.id)
        
        // 上传文件 - 修复：使用正确的端点
        const response = await api.post('/student/upload', formData, {
          headers: {
            'Content-Type': 'multipart/form-data'
          }
        })
        
        ElMessage.success(hasSubmitted(currentAssignment.value) ? '文件重新提交成功' : '文件上传成功')
        uploadDialogVisible.value = false
        // 重新获取任务和报告信息
        fetchAssignments()
      } catch (error) {
        ElMessage.error('上传失败：' + (error.response?.data?.message || '未知错误'))
      } finally {
        uploading.value = false
      }
    }
    
    // 查看报告
    const handleViewReport = (assignment) => {
      // 找到对应的报告
      const report = reports.value.find(r => r.assignment_id === assignment.id)
      if (report) {
        // 跳转到我的报告页面
        router.push('/student/reports')
      }
    }
    
    // 下载任务文件
    const handleDownloadTaskFile = async (assignment) => {
      try {
        console.log('Assignment data for download:', assignment); // 调试信息
        console.log('Task file ID:', assignment.task_file_id); // 调试信息
        console.log('Task file ID type:', typeof assignment.task_file_id); // 调试信息
        
        if (!assignment.task_file_id || assignment.task_file_id === 0) {
          ElMessage.error('该任务没有关联的任务文件')
          return
        }
        
        // 直接请求下载接口
        const response = await fetch(`/api/student/download/task-file/${assignment.task_file_id}`, {
          method: 'GET',
          headers: {
            'Authorization': `Bearer ${localStorage.getItem('token')}`
          }
        });
        
        if (response.ok) {
          // 获取文件名
          const disposition = response.headers.get('Content-Disposition');
          let filename = 'task.xlsx';
          if (disposition && disposition.indexOf('attachment') !== -1) {
            const filenameRegex = /filename[^;=\n]*=((['"]).*?\2|[^;\n]*)/;
            const matches = filenameRegex.exec(disposition);
            if (matches != null && matches[1]) {
              filename = matches[1].replace(/['"]/g, '');
            }
          }
          
          // 创建下载链接
          const blob = await response.blob();
          const url = window.URL.createObjectURL(blob);
          const link = document.createElement('a');
          link.href = url;
          link.download = filename;
          link.click();
          window.URL.revokeObjectURL(url);
          
          ElMessage.success('开始下载任务文件')
        } else {
          const errorData = await response.json();
          throw new Error(errorData.message || '下载失败');
        }
      } catch (error) {
        console.error('Download error:', error); // 调试信息
        ElMessage.error('下载失败：' + (error.message || '未知错误'))
      }
    }
    
    
    // 初始化
    onMounted(() => {
      fetchAssignments()
    })
    
    return {
      assignments,
      loading,
      uploadDialogVisible,
      uploading,
      currentAssignment,
      uploadForm,
      uploadFormRef,
      fileList,
      uploadRules,
      fetchAssignments,
      hasSubmitted,
      getStatusText,
      getStatusTagType,
      handleUpload,
      handleFileChange,
      handleFileRemove,
      handleDownloadTaskFile, // 添加下载任务文件函数

      submitUpload,
      handleViewReport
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

.upload-demo {
  width: 100%;
}
</style>