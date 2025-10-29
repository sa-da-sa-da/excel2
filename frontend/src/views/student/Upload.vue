<template>
  <div class="upload-page">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>上传Excel文件</span>
        </div>
      </template>
      
      <div class="upload-container">
        <el-upload
          class="upload-demo"
          drag
          :auto-upload="false"
          :on-change="handleChange"
          :on-remove="handleRemove"
          :file-list="fileList"
          accept=".xlsx"
        >
          <el-icon class="el-icon--upload"><upload-filled /></el-icon>
          <div class="el-upload__text">
            将文件拖到此处，或<em>点击上传</em>
          </div>
          <template #tip>
            <div class="el-upload__tip">
              请上传.xlsx格式的Excel文件，文件大小不超过10MB
            </div>
          </template>
        </el-upload>
        
        <div class="process-section" v-if="fileList.length > 0">
          <el-button 
            type="primary" 
            @click="handleProcess"
            :loading="processing"
            size="large"
          >
            开始处理
          </el-button>
        </div>
      </div>
    </el-card>
    
    <!-- 处理结果 -->
    <el-card class="result-card" v-if="resultVisible">
      <template #header>
        <div class="card-header">
          <span>处理结果</span>
        </div>
      </template>
      
      <div class="result-content">
        <el-result 
          :icon="processResult.success ? 'success' : 'error'" 
          :title="processResult.title" 
          :sub-title="processResult.subtitle"
        >
          <template #extra>
            <el-button 
              type="primary" 
              @click="viewReport"
              v-if="processResult.reportId"
            >
              查看报告
            </el-button>
            <el-button @click="resetUpload">重新上传</el-button>
          </template>
        </el-result>
        
        <!-- 详细评分信息 -->
        <div class="score-details" v-if="processResult.scores">
          <h4>详细评分</h4>
          <el-table :data="scoreTableData" style="width: 100%">
            <el-table-column prop="module" label="模块" />
            <el-table-column prop="matchRatio" label="匹配度">
              <template #default="scope">
                {{ (scope.row.matchRatio * 100).toFixed(1) }}%
              </template>
            </el-table-column>
            <el-table-column prop="score" label="得分" />
          </el-table>
          
          <div class="total-score">
            <strong>总分: {{ processResult.scores.total }}</strong>
          </div>
        </div>
      </div>
    </el-card>
  </div>
</template>

<script>
import { ref, computed } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import api from '../../utils/api'

export default {
  name: 'StudentUpload',
  setup() {
    const router = useRouter()
    const fileList = ref([])
    const processing = ref(false)
    const resultVisible = ref(false)
    const processResult = ref({
      success: false,
      title: '',
      subtitle: '',
      reportId: null,
      scores: null
    })
    
    // 处理文件变化
    const handleChange = (file, fileList) => {
      // 限制只能上传一个文件
      if (fileList.length > 1) {
        fileList.splice(0, 1)
      }
      // 检查文件类型
      if (!file.name.endsWith('.xlsx')) {
        ElMessage.error('只能上传.xlsx格式的文件')
        fileList.splice(0, 1)
        return
      }
      // 检查文件大小（10MB）
      if (file.size > 10 * 1024 * 1024) {
        ElMessage.error('文件大小不能超过10MB')
        fileList.splice(0, 1)
        return
      }
    }
    
    // 移除文件
    const handleRemove = (file, fileList) => {
      // 清空文件列表
      fileList.splice(0, fileList.length)
    }
    
    // 处理文件
    const handleProcess = async () => {
      if (fileList.value.length === 0) {
        ElMessage.warning('请先选择要处理的文件')
        return
      }
      
      processing.value = true
      resultVisible.value = false
      
      try {
        // 上传文件
        const formData = new FormData()
        formData.append('file', fileList.value[0].raw)
        
        // 上传学生文件
        const uploadResponse = await api.post('/student/upload', formData, {
          headers: {
            'Content-Type': 'multipart/form-data'
          }
        })
        
        const fileId = uploadResponse.data.id
        
        // 处理文件（这里需要选择一个模板，我们先使用默认模板）
        const processResponse = await api.post('/student/process', {
          file_id: fileId,
          template_id: 1  // 默认模板ID
        })
        
        // 显示处理结果
        processResult.value = {
          success: true,
          title: '处理成功',
          subtitle: '您的Excel文件已成功处理并生成评分报告',
          reportId: processResponse.data.report.id,
          scores: processResponse.data.report.score_details
        }
        
        resultVisible.value = true
      } catch (error) {
        processResult.value = {
          success: false,
          title: '处理失败',
          subtitle: '处理过程中发生错误：' + (error.response?.data?.message || '未知错误')
        }
        resultVisible.value = true
      } finally {
        processing.value = false
      }
    }
    
    // 查看报告
    const viewReport = () => {
      if (processResult.value.reportId) {
        router.push(`/student/reports/${processResult.value.reportId}`)
      }
    }
    
    // 重新上传
    const resetUpload = () => {
      fileList.value = []
      resultVisible.value = false
      processResult.value = {
        success: false,
        title: '',
        subtitle: '',
        reportId: null,
        scores: null
      }
    }
    
    // 计算表格数据
    const scoreTableData = computed(() => {
      if (!processResult.value.scores) return []
      
      const moduleNames = {
        data_entry: '数据录入与编辑',
        formulas: '公式与函数',
        formats: '格式设置',
        data_processing: '数据处理',
        charts: '图表制作',
        pivot_tables: '数据透视表'
      }
      
      // 转换评分详情为表格数据
      const tableData = []
      for (const [key, value] of Object.entries(processResult.value.scores)) {
        if (key !== 'total') {
          tableData.push({
            module: moduleNames[key] || key,
            matchRatio: value.match_ratio || 0,
            score: value.score || 0
          })
        }
      }
      
      return tableData
    })
    
    return {
      fileList,
      processing,
      resultVisible,
      processResult,
      scoreTableData,
      handleChange,
      handleRemove,
      handleProcess,
      viewReport,
      resetUpload
    }
  }
}
</script>

<style scoped>
.upload-page {
  padding: 20px;
}

.upload-container {
  padding: 20px 0;
}

.process-section {
  margin-top: 30px;
  text-align: center;
}

.result-card {
  margin-top: 20px;
}

.score-details {
  margin-top: 30px;
}

.total-score {
  text-align: right;
  margin-top: 20px;
  font-size: 18px;
}
</style>