<template>
  <div class="templates-container">
    <div class="header">
      <h2>模板管理</h2>
      <el-button type="primary" @click="handleUploadFiles">上传文件</el-button>
    </div>
    
    <el-table :data="files" style="width: 100%" v-loading="loading">
      <el-table-column prop="id" label="ID" width="80" />
      <el-table-column prop="original_filename" label="模板文件" />
      <el-table-column prop="task_file.original_filename" label="任务文件">
        <template #default="scope">
          <span v-if="scope.row.task_file">{{ scope.row.task_file.original_filename }}</span>
          <span v-else>无</span>
        </template>
      </el-table-column>
      <el-table-column prop="description" label="描述" />
      <el-table-column prop="created_at" label="上传时间" width="180" />
      <el-table-column label="评分点" width="100">
        <template #default="scope">
          <el-tag v-if="scope.row.scoring_points && scope.row.scoring_points.length > 0">
            {{ scope.row.scoring_points.length }}个
          </el-tag>
          <el-tag v-else type="info">无</el-tag>
        </template>
      </el-table-column>
      <el-table-column label="操作" width="250">
        <template #default="scope">
          <el-button size="small" @click="handleDownloadFile(scope.row)">下载</el-button>
          <el-button 
            size="small" 
            type="primary" 
            @click="handleManageScoringPoints(scope.row)"
          >
            评分点
          </el-button>
          <el-button size="small" type="danger" @click="handleDeleteFile(scope.row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>
    
    <!-- 上传文件对话框 -->
    <el-dialog 
      title="上传文件" 
      v-model="uploadDialogVisible" 
      width="500px"
      @close="handleUploadDialogClose"
    >
      <el-form :model="uploadForm" :rules="uploadRules" ref="uploadFormRef">
        <el-form-item label="模板文件" prop="template_file">
          <el-upload
            class="upload-demo"
            action="#"
            :auto-upload="false"
            :on-change="handleTemplateFileChange"
            :on-remove="handleTemplateFileRemove"
            :file-list="templateFileList"
          >
            <el-button size="small" type="primary">选择文件</el-button>
          </el-upload>
        </el-form-item>
        <el-form-item label="任务文件" prop="task_file">
          <el-upload
            class="upload-demo"
            action="#"
            :auto-upload="false"
            :on-change="handleTaskFileChange"
            :on-remove="handleTaskFileRemove"
            :file-list="taskFileList"
          >
            <el-button size="small" type="primary">选择文件</el-button>
          </el-upload>
        </el-form-item>
        <el-form-item label="描述">
          <el-input 
            v-model="uploadForm.description" 
            type="textarea" 
            :rows="3" 
            placeholder="请输入文件描述"
          />
        </el-form-item>
      </el-form>
      
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="uploadDialogVisible = false">取消</el-button>
          <el-button type="primary" @click="submitUploadForm" :loading="uploading">确定上传</el-button>
        </span>
      </template>
    </el-dialog>
  </div>
</template>

<script>
import { ref, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import api from '../../utils/api'

export default {
  name: 'AdminTemplates',
  setup() {
    const router = useRouter()
    const files = ref([])
    const loading = ref(false)
    const uploading = ref(false)
    
    // 对话框
    const uploadDialogVisible = ref(false)
    const uploadForm = ref({
      description: ''
    })
    const uploadFormRef = ref(null)
    const templateFileList = ref([])
    const taskFileList = ref([])
    const currentTemplateFile = ref(null)
    const currentTaskFile = ref(null)
    
    // 验证规则
    const uploadRules = {
      template_file: [
        { required: true, validator: validateTemplateFile, trigger: 'change' }
      ],
      task_file: [
        { required: true, validator: validateTaskFile, trigger: 'change' }
      ]
    }
    
    // 自定义验证函数
    function validateTemplateFile(rule, value, callback) {
      if (!currentTemplateFile.value) {
        callback(new Error('请选择模板文件'))
      } else {
        callback()
      }
    }
    
    function validateTaskFile(rule, value, callback) {
      if (!currentTaskFile.value) {
        callback(new Error('请选择任务文件'))
      } else {
        callback()
      }
    }
    
    // 获取文件列表
    const fetchFiles = async () => {
      loading.value = true
      try {
        const response = await api.get('/admin/files')
        files.value = response.data
      } catch (error) {
        ElMessage.error('获取文件列表失败：' + (error.response?.data?.message || '未知错误'))
      } finally {
        loading.value = false
      }
    }
    
    // 上传文件
    const handleUploadFiles = () => {
      uploadForm.value = {
        description: ''
      }
      templateFileList.value = []
      taskFileList.value = []
      currentTemplateFile.value = null
      currentTaskFile.value = null
      uploadDialogVisible.value = true
    }
    
    // 处理模板文件变更
    const handleTemplateFileChange = (file, fileList) => {
      currentTemplateFile.value = file
      templateFileList.value = fileList
    }
    
    // 移除模板文件
    const handleTemplateFileRemove = (file, fileList) => {
      currentTemplateFile.value = null
      templateFileList.value = fileList
    }
    
    // 处理任务文件变更
    const handleTaskFileChange = (file, fileList) => {
      currentTaskFile.value = file
      taskFileList.value = fileList
    }
    
    // 移除任务文件
    const handleTaskFileRemove = (file, fileList) => {
      currentTaskFile.value = null
      taskFileList.value = fileList
    }
    
    // 提交上传表单
    const submitUploadForm = async () => {
      if (!uploadFormRef.value) return
      
      // 手动验证文件选择
      if (!currentTemplateFile.value) {
        ElMessage.error('请选择模板文件')
        return
      }
      
      if (!currentTaskFile.value) {
        ElMessage.error('请选择任务文件')
        return
      }
      
      uploadFormRef.value.validate(async (valid) => {
        if (valid) {
          uploading.value = true
          try {
            // 创建FormData对象来上传文件
            const formData = new FormData()
            formData.append('template_file', currentTemplateFile.value.raw)
            formData.append('task_file', currentTaskFile.value.raw)
            formData.append('description', uploadForm.value.description)
            
            // 上传文件
            const response = await api.post('/admin/files', formData, {
              headers: {
                'Content-Type': 'multipart/form-data'
              }
            })
            
            ElMessage.success('文件上传成功')
            uploadDialogVisible.value = false
            
            // 重新获取文件列表
            fetchFiles()
          } catch (error) {
            ElMessage.error('上传失败：' + (error.response?.data?.message || '未知错误'))
          } finally {
            uploading.value = false
          }
        }
      })
    }
    
    // 对话框关闭
    const handleUploadDialogClose = () => {
      if (uploadFormRef.value) {
        uploadFormRef.value.resetFields()
      }
      templateFileList.value = []
      taskFileList.value = []
      currentTemplateFile.value = null
      currentTaskFile.value = null
    }
    
    // 下载模板文件
    const handleDownloadFile = async (file) => {
      try {
        // 直接请求下载接口
        const response = await fetch(`/api/admin/download/file/${file.id}`, {
          method: 'GET',
          headers: {
            'Authorization': `Bearer ${localStorage.getItem('token')}`
          }
        });
        
        if (response.ok) {
          // 获取文件名
          const disposition = response.headers.get('Content-Disposition');
          let filename = file.original_filename;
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
          
          ElMessage.success('开始下载模板文件')
        } else {
          throw new Error('下载失败');
        }
      } catch (error) {
        ElMessage.error('下载失败：' + (error.message || '未知错误'))
      }
    }
    
    // 删除文件
    const handleDeleteFile = (file) => {
      ElMessageBox.confirm(
        `确定要删除文件 "${file.original_filename}" 吗？`,
        '确认删除',
        {
          confirmButtonText: '确定',
          cancelButtonText: '取消',
          type: 'warning'
        }
      ).then(async () => {
        try {
          await api.delete(`/admin/files/${file.id}`)
          ElMessage.success('删除成功')
          
          // 重新获取文件列表
          fetchFiles()
        } catch (error) {
          ElMessage.error('删除失败：' + (error.response?.data?.message || '未知错误'))
        }
      }).catch(() => {
        // 取消删除
      })
    }
    
    // 评分点管理
    const handleManageScoringPoints = (file) => {
      // 跳转到评分点管理页面
      router.push(`/admin/scoring-points/${file.id}`)
    }
    
    // 初始化
    onMounted(() => {
      fetchFiles()
    })
    
    return {
      files,
      loading,
      uploading,
      uploadDialogVisible,
      uploadForm,
      uploadFormRef,
      templateFileList,
      taskFileList,
      currentTemplateFile,
      currentTaskFile,
      uploadRules,
      fetchFiles,
      handleUploadFiles,
      handleTemplateFileChange,
      handleTemplateFileRemove,
      handleTaskFileChange,
      handleTaskFileRemove,
      submitUploadForm,
      handleUploadDialogClose,
      handleDownloadFile,
      handleDeleteFile,
      handleManageScoringPoints
    }
  }
}
</script>

<style scoped>
.templates-container {
  padding: 20px;
}

.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.dialog-footer {
  text-align: right;
}

.dialog-footer .el-button {
  margin-left: 10px;
}

.upload-demo {
  width: 100%;
}

</style>