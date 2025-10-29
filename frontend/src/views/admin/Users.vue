<template>
  <div class="users-management">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>用户管理</span>
          <el-button type="primary" @click="handleCreateUser">创建用户</el-button>
        </div>
      </template>
      
      <el-table :data="users" style="width: 100%" v-loading="loading">
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="username" label="账号" />
        <el-table-column prop="nickname" label="昵称" />
        <el-table-column prop="role" label="角色" width="100">
          <template #default="scope">
            <el-tag :type="getRoleTagType(scope.row.role)">
              {{ scope.row.role }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="school" label="学校" />
        <el-table-column prop="grade" label="年级" />
        <el-table-column prop="class_name" label="班级" />
        <el-table-column prop="school_type" label="学校类型" />
        <el-table-column prop="created_at" label="创建时间" width="180" />
        <el-table-column label="操作" width="200">
          <template #default="scope">
            <el-button size="small" @click="handleEditUser(scope.row)">编辑</el-button>
            <el-button 
              size="small" 
              type="danger" 
              @click="handleDeleteUser(scope.row)"
              :disabled="scope.row.id === currentUser.id"
            >
              删除
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
    
    <!-- 创建/编辑用户对话框 -->
    <el-dialog 
      :title="dialogTitle" 
      v-model="dialogVisible" 
      width="500px"
      @close="handleDialogClose"
    >
      <el-form :model="userForm" :rules="userRules" ref="userFormRef">
        <el-form-item label="账号" prop="username">
          <el-input v-model="userForm.username" />
        </el-form-item>
        <el-form-item label="昵称" prop="nickname">
          <el-input v-model="userForm.nickname" />
        </el-form-item>
        <el-form-item label="密码" prop="password">
          <el-input 
            v-model="userForm.password" 
            type="password"
            :placeholder="isEdit ? '留空则不修改密码' : '请输入密码'"
          />
        </el-form-item>
        <el-form-item label="角色" prop="role">
          <el-select v-model="userForm.role" placeholder="请选择角色">
            <el-option label="管理员" value="admin" />
            <el-option label="教师" value="teacher" />
            <el-option label="学生" value="student" />
          </el-select>
        </el-form-item>
        <el-form-item label="学校" prop="school">
          <el-input v-model="userForm.school" />
        </el-form-item>
        <el-form-item label="年级" prop="grade">
          <el-input v-model="userForm.grade" />
        </el-form-item>
        <el-form-item label="班级" prop="class_name">
          <el-input v-model="userForm.class_name" />
        </el-form-item>
        <el-form-item label="学校类型" prop="school_type">
          <el-select v-model="userForm.school_type" placeholder="请选择学校类型">
            <el-option label="小学" value="小学" />
            <el-option label="初中" value="初中" />
            <el-option label="高中" value="高中" />
            <el-option label="大学" value="大学" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="dialogVisible = false">取消</el-button>
          <el-button type="primary" @click="submitUserForm">确定</el-button>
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
  name: 'AdminUsers',
  setup() {
    const users = ref([])
    const loading = ref(false)
    const currentUser = ref({})
    
    // 对话框
    const dialogVisible = ref(false)
    const isEdit = ref(false)
    const userForm = ref({
      username: '',
      nickname: '',
      password: '',
      role: 'student',
      school: '',
      grade: '',
      class_name: '',
      school_type: ''
    })
    const userFormRef = ref(null)
    
    // 验证规则
    const userRules = {
      username: [
        { required: true, message: '请输入账号', trigger: 'blur' }
      ],
      password: [
        { 
          required: true, 
          message: '请输入密码', 
          trigger: 'blur',
          validator: (rule, value, callback) => {
            // 在编辑模式下，密码可以为空
            if (isEdit.value && !value) {
              callback();
            } else if (!value) {
              callback(new Error('请输入密码'));
            } else if (value.length < 6) {
              callback(new Error('密码长度不能少于6位'));
            } else {
              callback();
            }
          }
        }
      ],
      role: [
        { required: true, message: '请选择角色', trigger: 'change' }
      ]
    }
    
    // 计算属性
    const dialogTitle = computed(() => {
      return isEdit.value ? '编辑用户' : '创建用户'
    })
    
    // 根据角色获取标签类型
    const getRoleTagType = (role) => {
      switch (role) {
        case 'admin': return 'danger'
        case 'teacher': return 'warning'
        case 'student': return 'success'
        default: return 'info'
      }
    }
    
    // 获取用户列表
    const fetchUsers = async () => {
      loading.value = true
      try {
        const response = await api.get('/admin/users')
        users.value = response.data
      } catch (error) {
        ElMessage.error('获取用户列表失败：' + (error.response?.data?.message || '未知错误'))
      } finally {
        loading.value = false
      }
    }
    
    // 获取当前用户信息
    const fetchCurrentUser = () => {
      const userStr = localStorage.getItem('user')
      if (userStr) {
        currentUser.value = JSON.parse(userStr)
      }
    }
    
    // 创建用户
    const handleCreateUser = () => {
      isEdit.value = false
      userForm.value = {
        username: '',
        nickname: '',
        password: '',
        role: 'student',
        school: '',
        grade: '',
        class_name: '',
        school_type: ''
      }
      dialogVisible.value = true
    }
    
    // 编辑用户
    const handleEditUser = (user) => {
      isEdit.value = true
      userForm.value = {
        id: user.id,
        username: user.username,
        nickname: user.nickname || '',
        password: '',
        role: user.role,
        school: user.school || '',
        grade: user.grade || '',
        class_name: user.class_name || '',
        school_type: user.school_type || ''
      }
      dialogVisible.value = true
    }
    
    // 删除用户
    const handleDeleteUser = (user) => {
      if (user.id === currentUser.value.id) {
        ElMessage.warning('不能删除自己')
        return
      }
      
      ElMessageBox.confirm(
        `确定要删除用户 "${user.username}" 吗？`,
        '确认删除',
        {
          confirmButtonText: '确定',
          cancelButtonText: '取消',
          type: 'warning'
        }
      ).then(async () => {
        try {
          await api.delete(`/admin/users/${user.id}`)
          ElMessage.success('删除成功')
          fetchUsers()
        } catch (error) {
          ElMessage.error('删除失败：' + (error.response?.data?.message || '未知错误'))
        }
      }).catch(() => {
        // 取消删除
      })
    }
    
    // 提交用户表单
    const submitUserForm = async () => {
      if (!userFormRef.value) return
      
      userFormRef.value.validate(async (valid) => {
        if (valid) {
          try {
            let response
            if (isEdit.value) {
              // 编辑用户
              const formData = { ...userForm.value }
              // 如果密码为空，则不修改密码
              if (!formData.password) {
                delete formData.password
              }
              response = await api.put(`/admin/users/${userForm.value.id}`, formData)
              ElMessage.success('用户更新成功')
            } else {
              // 创建用户
              response = await api.post('/admin/users', userForm.value)
              ElMessage.success('用户创建成功')
            }
            dialogVisible.value = false
            fetchUsers()
          } catch (error) {
            ElMessage.error('操作失败：' + (error.response?.data?.message || '未知错误'))
          }
        }
      })
    }
    
    // 对话框关闭
    const handleDialogClose = () => {
      if (userFormRef.value) {
        userFormRef.value.resetFields()
      }
    }
    
    // 初始化
    onMounted(() => {
      fetchUsers()
      fetchCurrentUser()
    })
    
    return {
      users,
      loading,
      currentUser,
      dialogVisible,
      isEdit,
      userForm,
      userFormRef,
      userRules,
      dialogTitle,
      getRoleTagType,
      fetchUsers,
      handleCreateUser,
      handleEditUser,
      handleDeleteUser,
      submitUserForm,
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
</style>