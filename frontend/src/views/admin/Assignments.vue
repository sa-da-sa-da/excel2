<template>
  <div class="assignments-management">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>任务管理</span>
          <el-button type="primary" @click="handleCreateAssignment">创建任务</el-button>
        </div>
      </template>
      
      <el-table :data="assignments" style="width: 100%" v-loading="loading">
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="title" label="任务标题" />
        <el-table-column prop="description" label="描述" />
        <el-table-column prop="template.original_filename" label="模板文件" />
        <el-table-column prop="target_type" label="发布范围" width="120">
          <template #default="scope">
            <el-tag v-if="scope.row.target_type === 'all'">全部</el-tag>
            <el-tag v-else-if="scope.row.target_type === 'school'">学校</el-tag>
            <el-tag v-else-if="scope.row.target_type === 'grade'">年级</el-tag>
            <el-tag v-else-if="scope.row.target_type === 'class'">班级</el-tag>
            <el-tag v-else-if="scope.row.target_type === 'student'">学生</el-tag>
            <el-tag v-else>未知</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="创建时间" width="180" />
        <el-table-column prop="deadline" label="截止时间" width="180" />
        <el-table-column label="操作" width="200">
          <template #default="scope">
            <el-button size="small" @click="handleEditAssignment(scope.row)">编辑</el-button>
            <el-button 
              size="small" 
              type="danger" 
              @click="handleDeleteAssignment(scope.row)"
            >
              删除
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
    
    <!-- 创建/编辑任务对话框 -->
    <el-dialog 
      :title="dialogTitle" 
      v-model="dialogVisible" 
      width="600px"
      @close="handleDialogClose"
    >
      <el-form :model="assignmentForm" :rules="assignmentRules" ref="assignmentFormRef">
        <el-form-item label="任务标题" prop="title">
          <el-input v-model="assignmentForm.title" />
        </el-form-item>
        <el-form-item label="描述" prop="description">
          <el-input 
            v-model="assignmentForm.description" 
            type="textarea" 
            :rows="3" 
          />
        </el-form-item>
        <el-form-item label="文件" prop="file_id">
          <el-select v-model="assignmentForm.file_id" placeholder="请选择文件">
            <el-option
              v-for="file in files"
              :key="file.id"
              :label="file.original_filename"
              :value="file.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="发布范围" prop="target_type">
          <el-select v-model="assignmentForm.target_type" placeholder="请选择发布范围">
            <el-option label="全部" value="all" />
            <el-option label="学校" value="school" />
            <el-option label="年级" value="grade" />
            <el-option label="班级" value="class" />
            <el-option label="学生" value="student" />
          </el-select>
        </el-form-item>
        <el-form-item 
          v-if="assignmentForm.target_type !== 'all'" 
          :label="targetLabel" 
          prop="target_id"
        >
          <el-input 
            v-model="assignmentForm.target_id" 
            :placeholder="`请输入${targetLabel}`"
          />
        </el-form-item>
        <el-form-item label="截止时间" prop="deadline">
          <el-date-picker
            v-model="assignmentForm.deadline"
            type="datetime"
            placeholder="选择截止时间"
            format="YYYY-MM-DD HH:mm:ss"
            value-format="YYYY-MM-DD HH:mm:ss"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="dialogVisible = false">取消</el-button>
          <el-button type="primary" @click="submitAssignmentForm">确定</el-button>
        </span>
      </template>
    </el-dialog>
  </div>
</template>

<script>
import { ref, onMounted, computed } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import api from '../../utils/api'

export default {
  name: 'AdminAssignments',
  setup() {
    const assignments = ref([])
    const files = ref([])
    const loading = ref(false)
    
    // 对话框
    const dialogVisible = ref(false)
    const isEdit = ref(false)
    const assignmentForm = ref({
      title: '',
      description: '',
      file_id: null,
      target_type: 'all',
      target_id: null,
      deadline: ''
    })
    const assignmentFormRef = ref(null)
    
    // 验证规则
    const assignmentRules = {
      title: [
        { required: true, message: '请输入任务标题', trigger: 'blur' }
      ],
      file_id: [
        { required: true, message: '请选择文件', trigger: 'change' }
      ],
      target_type: [
        { required: true, message: '请选择发布范围', trigger: 'change' }
      ]
    }
    
    // 计算属性
    const dialogTitle = computed(() => {
      return isEdit.value ? '编辑任务' : '创建任务'
    })
    
    const targetLabel = computed(() => {
      switch (assignmentForm.value.target_type) {
        case 'school': return '学校ID'
        case 'grade': return '年级ID'
        case 'class': return '班级ID'
        case 'student': return '学生ID'
        default: return '目标ID'
      }
    })
    
    // 获取任务列表
    const fetchAssignments = async () => {
      loading.value = true
      try {
        const response = await api.get('/admin/assignments')
        assignments.value = response.data
        console.log('获取任务列表成功:', response.data)
      } catch (error) {
        console.error('获取任务列表失败:', error)
        ElMessage.error('获取任务列表失败：' + (error.response?.data?.message || '未知错误'))
      } finally {
        loading.value = false
      }
    }
    
    // 获取文件列表
    const fetchFiles = async () => {
      try {
        const response = await api.get('/admin/files')
        files.value = response.data
        console.log('获取文件列表成功:', response.data)
      } catch (error) {
        console.error('获取文件列表失败:', error)
        ElMessage.error('获取文件列表失败：' + (error.response?.data?.message || '未知错误'))
      }
    }
    
    // 创建任务
    const handleCreateAssignment = () => {
      isEdit.value = false
      assignmentForm.value = {
        title: '',
        description: '',
        file_id: null,
        target_type: 'all',
        target_id: null,
        deadline: ''
      }
      // 重置表单验证
      if (assignmentFormRef.value) {
        assignmentFormRef.value.resetFields()
      }
      dialogVisible.value = true
    }
    
    // 编辑任务
    const handleEditAssignment = (assignment) => {
      isEdit.value = true
      assignmentForm.value = {
        id: assignment.id,
        title: assignment.title,
        description: assignment.description,
        file_id: assignment.template_id,
        target_type: assignment.target_type,
        target_id: assignment.target_id,
        deadline: assignment.deadline
      }
      dialogVisible.value = true
    }
    
    // 删除任务
    const handleDeleteAssignment = (assignment) => {
      ElMessageBox.confirm(
        `确定要删除任务 "${assignment.title}" 吗？`,
        '确认删除',
        {
          confirmButtonText: '确定',
          cancelButtonText: '取消',
          type: 'warning'
        }
      ).then(async () => {
        try {
          await api.delete(`/admin/assignments/${assignment.id}`)
          ElMessage.success('删除成功')
          fetchAssignments()
        } catch (error) {
          ElMessage.error('删除失败：' + (error.response?.data?.message || '未知错误'))
        }
      }).catch(() => {
        // 取消删除
      })
    }
    
    // 提交任务表单
    const submitAssignmentForm = async () => {
      if (!assignmentFormRef.value) return
      
      assignmentFormRef.value.validate(async (valid) => {
        if (valid) {
          try {
            let response
            const formData = { ...assignmentForm.value }
            
            if (isEdit.value) {
              // 编辑任务
              response = await api.put(`/admin/assignments/${assignmentForm.value.id}`, formData)
              ElMessage.success('任务更新成功')
            } else {
              // 创建任务
              response = await api.post('/admin/assignments', formData)
              ElMessage.success('任务创建成功')
            }
            dialogVisible.value = false
            fetchAssignments()
          } catch (error) {
            ElMessage.error('操作失败：' + (error.response?.data?.message || '未知错误'))
          }
        }
      })
    }
    
    // 对话框关闭
    const handleDialogClose = () => {
      if (assignmentFormRef.value) {
        assignmentFormRef.value.resetFields()
      }
    }
    
    // 初始化
    onMounted(() => {
      fetchAssignments()
      fetchFiles()
    })
    
    return {
      assignments,
      files,
      loading,
      dialogVisible,
      isEdit,
      assignmentForm,
      assignmentFormRef,
      assignmentRules,
      dialogTitle,
      targetLabel,
      fetchAssignments,
      fetchFiles,
      handleCreateAssignment,
      handleEditAssignment,
      handleDeleteAssignment,
      submitAssignmentForm,
      handleDialogClose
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