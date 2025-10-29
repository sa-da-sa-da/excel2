<template>
  <div class="bulk-upload">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>批量上传用户</span>
        </div>
      </template>
      
      <div class="upload-section">
        <el-alert
          title="使用说明"
          type="info"
          description="请下载模板文件，按照模板格式填写用户信息后上传。支持上传学生和教师信息。"
          show-icon
          closable
          style="margin-bottom: 20px;"
        />
        
        <div class="actions">
          <el-button @click="downloadTemplate">下载模板</el-button>
          <el-button type="primary" @click="uploadDialogVisible = true">上传文件</el-button>
        </div>
        
        <!-- 上传对话框 -->
        <el-dialog
          title="上传Excel文件"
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
            <el-form-item label="Excel文件" prop="file">
              <el-upload
                class="upload-demo"
                drag
                :auto-upload="false"
                :show-file-list="true"
                :on-change="handleFileChange"
                :on-remove="handleFileRemove"
                :limit="1"
                :file-list="fileList"
                accept=".xlsx,.xls"
              >
                <el-icon class="el-icon--upload"><upload-filled /></el-icon>
                <div class="el-upload__text">
                  将文件拖到此处，或<em>点击上传</em>
                </div>
                <template #tip>
                  <div class="el-upload__tip">
                    只能上传xlsx或xls文件，且不超过10MB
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
                确定上传
              </el-button>
            </span>
          </template>
        </el-dialog>
        
        <!-- 上传结果对话框 -->
        <el-dialog
          title="上传结果"
          v-model="resultDialogVisible"
          width="600px"
        >
          <div v-if="uploadResult">
            <el-alert
              :type="uploadResult.success > 0 ? 'success' : 'error'"
              :closable="false"
            >
              <p>成功导入: {{ uploadResult.success }} 条记录</p>
              <p>失败记录: {{ uploadResult.failed }} 条记录</p>
            </el-alert>
            
            <div v-if="uploadResult.errors && uploadResult.errors.length > 0" style="margin-top: 20px;">
              <h4>错误详情:</h4>
              <el-table :data="uploadResult.errors" style="width: 100%" max-height="300">
                <el-table-column prop="row" label="行号" width="80" />
                <el-table-column prop="message" label="错误信息" />
              </el-table>
            </div>
          </div>
          
          <template #footer>
            <span class="dialog-footer">
              <el-button @click="resultDialogVisible = false">关闭</el-button>
            </span>
          </template>
        </el-dialog>
      </div>
    </el-card>
  </div>
</template>

<script>
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { UploadFilled } from '@element-plus/icons-vue'
import api from '../../utils/api'

export default {
  name: 'AdminBulkUpload',
  components: {
    UploadFilled
  },
  setup() {
    const uploadDialogVisible = ref(false)
    const resultDialogVisible = ref(false)
    const uploading = ref(false)
    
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
    
    const uploadResult = ref(null)
    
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
    
    // 下载模板
    const downloadTemplate = async () => {
      try {
        // 直接请求下载接口
        const response = await fetch('/api/admin/users/template', {
          method: 'GET',
          headers: {
            'Authorization': `Bearer ${localStorage.getItem('token')}`
          }
        })
        
        if (response.ok) {
          // 获取文件名
          const disposition = response.headers.get('Content-Disposition')
          let filename = 'user_template.xlsx'  // 默认文件名
          if (disposition && disposition.indexOf('attachment') !== -1) {
            const filenameRegex = /filename[^;=\n]*=((['"]).*?\2|[^;\n]*)/
            const matches = filenameRegex.exec(disposition)
            if (matches != null && matches[1]) {
              filename = matches[1].replace(/['"]/g, '')
            }
          }
          
          // 创建下载链接
          const blob = await response.blob()
          const url = window.URL.createObjectURL(blob)
          const link = document.createElement('a')
          link.href = url
          link.download = filename
          link.click()
          window.URL.revokeObjectURL(url)
          
          ElMessage.success('模板下载成功')
        } else {
          throw new Error('下载失败')
        }
      } catch (error) {
        ElMessage.error('模板下载失败：' + (error.message || '未知错误'))
      }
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
        
        // 上传文件
        const response = await api.post('/admin/users/bulk-upload', formData, {
          headers: {
            'Content-Type': 'multipart/form-data'
          }
        })
        
        ElMessage.success('文件上传成功')
        uploadDialogVisible.value = false
        
        // 显示结果
        uploadResult.value = response.data
        resultDialogVisible.value = true
        
        // 清空文件列表
        fileList.value = []
        uploadForm.value.file = null
      } catch (error) {
        ElMessage.error('上传失败：' + (error.response?.data?.message || '未知错误'))
      } finally {
        uploading.value = false
      }
    }
    
    return {
      uploadDialogVisible,
      resultDialogVisible,
      uploading,
      uploadForm,
      uploadFormRef,
      fileList,
      uploadRules,
      uploadResult,
      handleFileChange,
      handleFileRemove,
      downloadTemplate,
      submitUpload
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

.upload-section {
  padding: 20px 0;
}

.actions {
  margin-bottom: 20px;
}

.actions .el-button {
  margin-right: 10px;
}

.upload-demo {
  width: 100%;
}
</style>