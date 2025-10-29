<script>
import { ref, onMounted, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import api from '../../utils/api'

export default {
  name: 'AdminScoringPoints',
  setup() {
    const route = useRoute()
    const router = useRouter()
    
    const currentTemplate = ref(null)
    const scoringLoading = ref(false)
    
    // 分页相关
    const pagination = ref({
      currentPage: 1,
      pageSize: 50,
      total: 0,
      pages: 0
    })
    
    // 表格引用
    const scoringPointsTable = ref(null)
    
    // 评分点相关
    const scoringPointFormDialogVisible = ref(false)
    const scoringPointForm = ref({
      id: null,
      name: '',
      description: '',
      points: 1
    })
    const scoringPointFormRef = ref(null)
    const scoringPoints = ref([])
    
    // 得分项相关
    const scoringItems = ref([])
    
    // 差异点相关 - 使用Map来持久化保存所有页面的勾选状态
    const selectedDifferences = ref(new Map()) // 使用Map保存所有勾选的项目
    const filterCriteria = ref({
      cellAddress: '',
      differenceType: '',
      isAuto: ''
    })
    
    // 验证规则
    const scoringPointRules = {
      name: [
        { required: true, message: '请输入评分点名称', trigger: 'blur' }
      ],
      points: [
        { required: true, message: '请输入分值', trigger: 'blur' }
      ]
    }
    
    // 计算属性 - 筛选后的差异点
    const filteredScoringPoints = computed(() => {
      // 先检查是否有数据
      console.log('原始评分点数据:', scoringPoints.value);
      
      return scoringPoints.value.filter(point => {
        // 显示所有评分点，不仅仅是自动识别的差异点
        // 但可以通过is_auto字段区分自动识别和手动创建的评分点
        
        // 应用筛选条件
        if (filterCriteria.value.cellAddress && 
            !point.cell_address.includes(filterCriteria.value.cellAddress)) {
          return false
        }
        
        if (filterCriteria.value.differenceType && 
            point.difference_type !== filterCriteria.value.differenceType) {
          return false
        }
        
        if (filterCriteria.value.isAuto !== '' && 
            point.is_auto.toString() !== filterCriteria.value.isAuto) {
          return false
        }
        
        return true
      })
    })
    
    // 返回模板管理
    const handleBack = () => {
      router.push('/admin/templates')
    }
    
    // 获取模板信息
    const fetchTemplate = async (templateId) => {
      try {
        const response = await api.get(`/admin/files/${templateId}`)
        currentTemplate.value = response.data
      } catch (error) {
        ElMessage.error('获取模板信息失败：' + (error.response?.data?.message || '未知错误'))
      }
    }
    
    // 获取评分点列表（带分页和筛选）
    const fetchScoringPoints = async (fileId, page = 1) => {
      scoringLoading.value = true
      try {
        const params = {
          page: page,
          per_page: pagination.value.pageSize,
          cell_address: filterCriteria.value.cellAddress,
          difference_type: filterCriteria.value.differenceType,
          is_auto: filterCriteria.value.isAuto
        }
        
        // 过滤掉空值参数
        Object.keys(params).forEach(key => {
          if (params[key] === '' || params[key] === undefined || params[key] === null) {
            delete params[key]
          }
        })
        
        const response = await api.get(`/admin/files/${fileId}/scoring-points`, { params })
        scoringPoints.value = response.data.data
        pagination.value.total = response.data.total
        pagination.value.pages = response.data.pages
        pagination.value.currentPage = response.data.current_page
        console.log('获取到的评分点数据:', response.data);
        
        // 数据加载完成后，恢复当前页的勾选状态
        restoreSelection()
      } catch (error) {
        ElMessage.error('获取评分点列表失败：' + (error.response?.data?.message || '未知错误'))
      } finally {
        scoringLoading.value = false
      }
    }
    
    // 恢复勾选状态
    const restoreSelection = () => {
      // 等待DOM更新完成后执行
      setTimeout(() => {
        if (scoringPointsTable.value) {
          // 清除当前选择
          scoringPointsTable.value.clearSelection()
          
          // 根据保存的勾选状态重新选择
          scoringPoints.value.forEach(row => {
            if (selectedDifferences.value.has(row.id)) {
              scoringPointsTable.value.toggleRowSelection(row, true)
            }
          })
        }
      }, 0)
    }
    
    // 分页改变
    const handlePageChange = (page) => {
      fetchScoringPoints(currentTemplate.value.id, page)
    }
    
    // 页面大小改变
    const handleSizeChange = (size) => {
      pagination.value.pageSize = size
      fetchScoringPoints(currentTemplate.value.id, 1)
    }
    
    // 获取得分项列表
    const fetchScoringItems = async (fileId) => {
      try {
        const response = await api.get(`/admin/files/${fileId}/scoring-items`)
        scoringItems.value = response.data
        console.log('获取到的得分项数据:', response.data);
      } catch (error) {
        ElMessage.error('获取得分项列表失败：' + (error.response?.data?.message || '未知错误'))
      }
    }
    
    // 添加评分点
    const handleAddScoringPoint = () => {
      scoringPointForm.value = {
        id: null,
        name: '',
        description: '',
        points: 1
      }
      if (scoringPointFormRef.value) {
        scoringPointFormRef.value.resetFields()
      }
      scoringPointFormDialogVisible.value = true
    }
    
    // 编辑评分点
    const handleEditScoringPoint = (row) => {
      scoringPointForm.value = {
        id: row.id,
        name: row.name,
        description: row.description,
        points: row.points
      }
      scoringPointFormDialogVisible.value = true
    }
    
    // 删除评分点
    const handleDeleteScoringPoint = async (row) => {
      try {
        await ElMessageBox.confirm(
          `确定要删除评分点 "${row.name}" 吗？`,
          '确认删除',
          {
            confirmButtonText: '确定',
            cancelButtonText: '取消',
            type: 'warning'
          }
        )
        
        await api.delete(`/admin/scoring-points/${row.id}`)
        ElMessage.success('删除成功')
        // 从勾选状态中移除
        selectedDifferences.value.delete(row.id)
        // 重新获取评分点列表
        await fetchScoringPoints(currentTemplate.value.id)
      } catch (error) {
        if (error !== 'cancel') {
          ElMessage.error('删除失败：' + (error.response?.data?.message || '未知错误'))
        }
      }
    }
    
    // 提交评分点表单
    const submitScoringPointForm = async () => {
      if (!scoringPointFormRef.value) return
      
      scoringPointFormRef.value.validate(async (valid) => {
        if (valid) {
          try {
            const formData = {
              name: scoringPointForm.value.name,
              description: scoringPointForm.value.description,
              points: scoringPointForm.value.points,
              // 手动创建的评分点，不是自动识别的
              is_auto: false
            }
            
            let response;
            if (scoringPointForm.value.id) {
              // 更新评分点
              response = await api.put(`/admin/scoring-points/${scoringPointForm.value.id}`, formData)
            } else {
              // 创建评分点
              response = await api.post(`/admin/files/${currentTemplate.value.id}/scoring-points`, formData)
            }
            
            ElMessage.success(scoringPointForm.value.id ? '评分点更新成功' : '评分点创建成功')
            scoringPointFormDialogVisible.value = false
            // 重新获取评分点列表
            await fetchScoringPoints(currentTemplate.value.id)
          } catch (error) {
            ElMessage.error('操作失败：' + (error.response?.data?.message || '未知错误'))
          }
        }
      })
    }
    
    // 保存评分点配置
    const handleSaveScoringPoints = async () => {
      try {
        // 保存评分点
        const scoringPointsData = scoringPoints.value.map(sp => ({
          id: sp.id,
          name: sp.name,
          description: sp.description,
          points: sp.points,
          is_active: sp.is_active
        }))
        
        await api.put(`/admin/files/${currentTemplate.value.id}/scoring-points/batch-update`, {
          scoring_points: scoringPointsData
        })
        
        ElMessage.success('评分点配置保存成功')
      } catch (error) {
        ElMessage.error('保存失败：' + (error.response?.data?.message || '未知错误'))
      }
    }
    
    // 差异点选择相关方法
    const handleSelectionChange = (selection) => {
      // 更新当前页的勾选状态
      // 先清除当前页的所有勾选记录
      scoringPoints.value.forEach(row => {
        if (selectedDifferences.value.has(row.id)) {
          selectedDifferences.value.delete(row.id)
        }
      })
      
      // 添加当前页的新勾选记录
      selection.forEach(row => {
        selectedDifferences.value.set(row.id, row)
      })
      
      console.log('当前勾选状态:', Array.from(selectedDifferences.value.values()))
    }
    
    const handleSelectAll = () => {
      // 使用Element Plus表格的toggleAllSelection方法
      if (scoringPointsTable.value) {
        scoringPointsTable.value.toggleAllSelection()
      }
    }
    
    const handleSelectInverse = () => {
      // 反选所有差异点
      if (scoringPointsTable.value) {
        // 获取当前表格中的所有数据
        const allData = scoringPoints.value || [];
        const currentSelection = scoringPointsTable.value.getSelectionRows();
        
        // 切换每一行的选择状态
        allData.forEach(row => {
          if (row && row.id !== undefined) {
            const isSelected = currentSelection.some(selectedRow => selectedRow.id === row.id);
            scoringPointsTable.value.toggleRowSelection(row, !isSelected);
          }
        });
      }
    }
    
    // 组合得分点对话框相关
    const comboScoringItemDialogVisible = ref(false)
    const comboScoringItemForm = ref({
      id: null, // 添加ID字段
      name: '',
      description: '',
      total_points: 0,
      scoring_points: []
    })
    const comboScoringItemFormRef = ref(null)
    const showAllScoringPoints = ref(false)
    
    // 创建评分点（从选择的差异点创建组合得分点）
    const handleCreateScoringPoints = async () => {
      const currentSelection = Array.from(selectedDifferences.value.values())
      if (currentSelection.length === 0) {
        ElMessage.warning('请先选择差异点')
        return
      }
      
      // 初始化组合得分点表单
      comboScoringItemForm.value = {
        id: null, // 新建时ID为null
        name: `组合得分点-${new Date().getTime()}`,
        description: `包含${currentSelection.length}个评分点的组合`,
        total_points: 1, // 默认总分值为1分
        scoring_points: currentSelection.map(point => ({
          id: point.id,
          scoring_point_id: point.id, // 添加scoring_point_id
          name: point.name,
          points: 1 // 每个评分点的分值都设置为1，但实际评分时作为一个整体
        }))
      }
      
      // 显示组合得分点对话框
      comboScoringItemDialogVisible.value = true
    }
    
    // 提交组合得分点表单
    const submitComboScoringItemForm = async () => {
      if (!comboScoringItemFormRef.value) return
      
      comboScoringItemFormRef.value.validate(async (valid) => {
        if (valid) {
          try {
            // 准备表单数据
            const formData = {
              name: comboScoringItemForm.value.name,
              description: comboScoringItemForm.value.description,
              total_points: comboScoringItemForm.value.total_points,
              scoring_points: comboScoringItemForm.value.scoring_points.map(sp => ({
                scoring_point_id: sp.id,
                points: sp.points
              }))
            }
            
            let response;
            // 检查是创建还是编辑
            const isEdit = comboScoringItemForm.value.id !== null;
            
            if (isEdit) {
              // 编辑现有得分项
              response = await api.put(`/admin/scoring-items/${comboScoringItemForm.value.id}`, formData)
            } else {
              // 创建新的得分项
              response = await api.post(`/admin/files/${currentTemplate.value.id}/scoring-items`, formData)
            }
            
            ElMessage.success(isEdit ? '得分项更新成功' : '组合得分点创建成功')
            comboScoringItemDialogVisible.value = false
            showAllScoringPoints.value = false // 重置显示状态
            selectedDifferences.value.clear() // 清空选择
            
            // 重新获取评分点列表和得分项列表
            await fetchScoringPoints(currentTemplate.value.id, pagination.value.currentPage)
            await fetchScoringItems(currentTemplate.value.id)
          } catch (error) {
            ElMessage.error('操作失败：' + (error.response?.data?.message || '未知错误'))
          }
        }
      })
    }
    
    // 关闭组合得分点对话框
    const closeComboScoringItemDialog = () => {
      comboScoringItemDialogVisible.value = false
      showAllScoringPoints.value = false // 重置显示状态
      // 注意：不清空选择，用户可能还需要继续操作
    }
    
    // 应用筛选
    const applyFilters = () => {
      ElMessage.success('筛选条件已应用')
    }
    
    // 重新提取差异
    const handleReextractDifferences = async () => {
      try {
        await ElMessageBox.confirm(
          '重新提取将覆盖现有的自动评分点，是否继续？',
          '确认重新提取',
          {
            confirmButtonText: '确定',
            cancelButtonText: '取消',
            type: 'warning'
          }
        )
        
        // 调用后端API重新提取差异
        const response = await api.post(`/admin/files/${currentTemplate.value.id}/auto-detect?use_region_merge=true`)
        ElMessage.success(response.data.message)
        
        // 重新获取评分点列表
        await fetchScoringPoints(currentTemplate.value.id)
      } catch (error) {
        if (error !== 'cancel') {
          ElMessage.error('重新提取失败：' + (error.response?.data?.message || '未知错误'))
        }
      }
    }
    
    // 创建组合得分项
    const handleCreateComboScoringItem = () => {
      // 初始化组合得分点表单
      comboScoringItemForm.value = {
        id: null, // 新建时ID为null
        name: `组合得分项-${new Date().getTime()}`,
        description: '',
        total_points: 1, // 默认总分值为1分
        scoring_points: []
      }
      
      // 显示组合得分点对话框
      comboScoringItemDialogVisible.value = true
    }
    
    // 编辑得分项
    const handleEditScoringItem = (row) => {
      // 初始化组合得分点表单
      comboScoringItemForm.value = {
        id: row.id, // 添加得分项ID
        name: row.name,
        description: row.description,
        total_points: row.total_points,
        scoring_points: row.scoring_points.map(ip => ({
          id: ip.scoring_point?.id || ip.scoring_point_id, // 使用scoring_point.id或scoring_point_id
          scoring_point_id: ip.scoring_point?.id || ip.scoring_point_id, // 添加scoring_point_id用于后端识别
          name: ip.scoring_point?.name || '', // 使用scoring_point.name或空字符串
          points: ip.points // 保持原有的分值
        }))
      }
      
      // 显示组合得分点对话框
      comboScoringItemDialogVisible.value = true
    }
    
    // 删除得分项
    const handleDeleteScoringItem = async (row) => {
      try {
        await ElMessageBox.confirm(
          `确定要删除得分项 "${row.name}" 吗？`,
          '确认删除',
          {
            confirmButtonText: '确定',
            cancelButtonText: '取消',
            type: 'warning'
          }
        )
        
        await api.delete(`/admin/scoring-items/${row.id}`)
        ElMessage.success('删除成功')
        // 重新获取得分项列表
        await fetchScoringItems(currentTemplate.value.id)
      } catch (error) {
        if (error !== 'cancel') {
          ElMessage.error('删除失败：' + (error.response?.data?.message || '未知错误'))
        }
      }
    }
    
    // 初始化
    onMounted(() => {
      const templateId = route.params.id || route.query.templateId
      if (templateId) {
        fetchTemplate(templateId)
        fetchScoringPoints(templateId, 1) // 获取第一页数据
        fetchScoringItems(templateId) // 获取得分项数据
      } else {
        ElMessage.error('未指定模板ID')
        router.push('/admin/templates')
      }
    })
    
    return {
      currentTemplate,
      scoringLoading,
      scoringPointsTable,
      scoringPointFormDialogVisible,
      scoringPointForm,
      scoringPointFormRef,
      scoringPoints,
      scoringItems, // 添加得分项数据
      selectedDifferences,
      filterCriteria,
      pagination, // 添加分页数据
      filteredScoringPoints,
      scoringPointRules,
      // 添加组合得分点相关变量
      comboScoringItemDialogVisible,
      comboScoringItemForm,
      comboScoringItemFormRef,
      showAllScoringPoints, // 添加控制显示所有评分点的变量
      handleBack,
      fetchScoringPoints,
      fetchScoringItems, // 添加获取得分项方法
      handleAddScoringPoint,
      handleEditScoringPoint,
      handleDeleteScoringPoint,
      submitScoringPointForm,
      handleSaveScoringPoints,
      handleSelectionChange,
      handleSelectAll,
      handleSelectInverse,
      handleCreateScoringPoints,
      submitComboScoringItemForm, // 添加组合得分点提交方法
      closeComboScoringItemDialog, // 添加关闭对话框函数
      // 得分项相关方法
      handleCreateComboScoringItem,
      handleEditScoringItem,
      handleDeleteScoringItem,
      // 分页相关方法
      handlePageChange,
      handleSizeChange,
      applyFilters,
      handleReextractDifferences
    }
  }
}

</script>
<template>
  <div class="scoring-points-container">
    <div class="header">
      <el-button @click="handleBack">返回模板管理</el-button>
      <h2>评分点管理 - {{ currentTemplate?.original_filename }}</h2>
    </div>
    
    <el-tabs type="card">
      <!-- 评分点管理 -->
      <el-tab-pane label="评分点管理">
        <div class="toolbar">
        
          <div class="table-footer">
            <div class="selection-info">
              已选择 {{ selectedDifferences ? Array.from(selectedDifferences.values()).length : 0 }} 项
            </div>
            <div class="selection-actions">
              <el-button @click="handleSelectAll">全选</el-button>
              <el-button @click="handleSelectInverse">反选</el-button>
              <el-button type="primary" @click="handleCreateScoringPoints">创建组合得分点</el-button>
            </div>
          </div>
          <el-button @click="handleReextractDifferences">重新提取差异</el-button>
          <el-button @click="handleSaveScoringPoints">保存配置</el-button>
          
          <div class="filters">
            <el-input 
              v-model="filterCriteria.cellAddress" 
              placeholder="按单元格地址筛选" 
              style="width: 150px; margin-right: 10px;"
              @keyup.enter="() => {if(currentTemplate.value) fetchScoringPoints(currentTemplate.value.id, 1)}"
            />
            <el-select 
              v-model="filterCriteria.differenceType" 
              placeholder="差异类型" 
              style="width: 120px; margin-right: 10px;"
              @change="() => {if(currentTemplate.value) fetchScoringPoints(currentTemplate.value.id, 1)}"
            >
              <el-option label="全部类型" value=""></el-option>
              <el-option label="单元格值" value="单元格值"></el-option>
              <el-option label="单元格值（涉及公式检测）" value="单元格值（涉及公式检测）"></el-option>
              <el-option label="公式" value="公式"></el-option>
              <el-option label="字体格式" value="字体格式"></el-option>
              <el-option label="对齐方式" value="对齐方式"></el-option>
              <el-option label="边框格式" value="边框格式"></el-option>
              <el-option label="数字格式" value="数字格式"></el-option>
              <el-option label="条件格式" value="条件格式"></el-option>
              <el-option label="缺少工作表" value="缺少工作表"></el-option>
              <el-option label="额外工作表" value="额外工作表"></el-option>
              <el-option label="缺少单元格" value="缺少单元格"></el-option>
              <el-option label="筛选功能" value="筛选功能"></el-option>
              <el-option label="筛选范围" value="筛选范围"></el-option>
              <el-option label="筛选条件" value="筛选条件"></el-option>
              <el-option label="排序功能" value="排序功能"></el-option>
              <el-option label="排序范围" value="排序范围"></el-option>
              <el-option label="排序条件" value="排序条件"></el-option>
              <el-option label="图表数量" value="图表数量"></el-option>
              <el-option label="缺少图表" value="缺少图表"></el-option>
              <el-option label="图表类型" value="图表类型"></el-option>
              <el-option label="图表标题" value="图表标题"></el-option>
              <el-option label="图表X轴" value="图表X轴"></el-option>
              <el-option label="图表Y轴" value="图表Y轴"></el-option>
              <el-option label="图表图例" value="图表图例"></el-option>
              <el-option label="图表数据系列" value="图表数据系列"></el-option>
              <el-option label="图表位置" value="图表位置"></el-option>
              <el-option label="分类汇总数量" value="分类汇总数量"></el-option>
              <el-option label="缺少分类汇总" value="缺少分类汇总"></el-option>
              <el-option label="分类汇总位置" value="分类汇总位置"></el-option>
              <el-option label="分类汇总功能" value="分类汇总功能"></el-option>
              <el-option label="数据透视表数量" value="数据透视表数量"></el-option>
              <el-option label="缺少数据透视表" value="缺少数据透视表"></el-option>
              <el-option label="数据透视表名称" value="数据透视表名称"></el-option>
              <el-option label="数据透视表数据源" value="数据透视表数据源"></el-option>
              <el-option label="数据透视表行字段" value="数据透视表行字段"></el-option>
              <el-option label="数据透视表列字段" value="数据透视表列字段"></el-option>
              <el-option label="数据透视表数据字段" value="数据透视表数据字段"></el-option>
              <el-option label="数据透视表位置" value="数据透视表位置"></el-option>
            </el-select>
            <el-select 
              v-model="filterCriteria.isAuto" 
              placeholder="自动识别" 
              style="width: 120px; margin-right: 10px;"
              @change="() => {if(currentTemplate.value) fetchScoringPoints(currentTemplate.value.id, 1)}"
            >
              <el-option label="全部" value=""></el-option>
              <el-option label="是" value="true"></el-option>
              <el-option label="否" value="false"></el-option>
            </el-select>
            <el-button @click="() => {if(currentTemplate.value) fetchScoringPoints(currentTemplate.value.id, 1)}">筛选</el-button>
          </div>
        </div>
        
        <el-table 
          :data="filteredScoringPoints" 
          style="width: 100%" 
          v-loading="scoringLoading"
          ref="scoringPointsTable"
          @selection-change="handleSelectionChange"
        >
          <el-table-column type="selection" width="55" />
          <el-table-column prop="name" label="评分点名称" />
          <el-table-column prop="description" label="描述" />
          <el-table-column prop="points" label="分值" width="80" />
          <el-table-column prop="cell_address" label="单元格地址" width="150" />
          <el-table-column prop="difference_type" label="差异类型" width="120" />
          <el-table-column prop="is_auto" label="自动识别" width="100">
            <template #default="scope">
              <el-tag :type="scope.row.is_auto ? 'success' : 'info'">
                {{ scope.row.is_auto ? '是' : '否' }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="is_active" label="启用" width="80">
            <template #default="scope">
              <el-switch 
                v-model="scope.row.is_active" 
                @change="() => {}"
              />
            </template>
          </el-table-column>
          <el-table-column label="操作" width="150">
            <template #default="scope">
              <el-button size="small" @click="handleEditScoringPoint(scope.row)">编辑</el-button>
              <el-button size="small" type="danger" @click="handleDeleteScoringPoint(scope.row)">删除</el-button>
            </template>
          </el-table-column>
        </el-table>
        
        <!-- 分页控件 -->
        <el-pagination
          v-model:current-page="pagination.currentPage"
          v-model:page-size="pagination.pageSize"
          :page-sizes="[10, 20, 50, 100]"
          :total="pagination.total"
          layout="total, sizes, prev, pager, next, jumper"
          @size-change="handleSizeChange"
          @current-change="handlePageChange"
          style="margin-top: 20px; justify-content: center;"
        />
        
       
      </el-tab-pane>
      
      <!-- 得分项管理 -->
      <el-tab-pane label="得分项管理">
        <el-table :data="scoringItems" style="width: 100%" v-loading="scoringLoading">
          <el-table-column prop="name" label="得分项名称" />
          <el-table-column prop="description" label="描述" />
          <el-table-column prop="total_points" label="总分值" width="100" />
          <el-table-column label="包含评分点" width="200">
            <template #default="scope">
              <div style="display: flex; flex-wrap: wrap; gap: 4px;">
                <template v-for="(itemPoint, index) in scope.row.scoring_points" :key="itemPoint.id">
                  <!-- 只显示前5个评分点，超出的部分显示省略号 -->
                  <template v-if="index < 5">
                    <el-tag 
                      size="small" 
                      style="margin-right: 2px;"
                    >
                      {{ itemPoint.scoring_point?.name || '未知评分点' }} ({{ itemPoint.points }})
                    </el-tag>
                  </template>
                  <template v-else-if="index === 5">
                    <el-tag size="small" type="info">...</el-tag>
                    <el-tag size="small" type="info">+{{ scope.row.scoring_points.length - 5 }}个</el-tag>
                  </template>
                </template>
                <!-- 如果没有评分点，显示提示信息 -->
                <template v-if="scope.row.scoring_points.length === 0">
                  <el-tag size="small" type="info">无评分点</el-tag>
                </template>
              </div>
            </template>
          </el-table-column>
          <el-table-column label="操作" width="150">
            <template #default="scope">
              <el-button size="small" @click="handleEditScoringItem(scope.row)">编辑</el-button>
              <el-button size="small" type="danger" @click="handleDeleteScoringItem(scope.row)">删除</el-button>
            </template>
          </el-table-column>
        </el-table>
      </el-tab-pane>
    </el-tabs>
    
    <!-- 添加/编辑评分点对话框 -->
    <el-dialog 
      :title="(scoringPointForm.id ? '编辑' : '添加') + '评分点'" 
      v-model="scoringPointFormDialogVisible" 
      width="500px"
    >
      <el-form 
        :model="scoringPointForm" 
        :rules="scoringPointRules" 
        ref="scoringPointFormRef" 
        label-width="100px"
      >
        <el-form-item label="评分点名称" prop="name">
          <el-input v-model="scoringPointForm.name" />
        </el-form-item>
        <el-form-item label="描述">
          <el-input v-model="scoringPointForm.description" type="textarea" />
        </el-form-item>
        <el-form-item label="分值" prop="points">
          <el-input-number v-model="scoringPointForm.points" :min="0" :max="100" />
        </el-form-item>
      </el-form>
      
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="scoringPointFormDialogVisible = false">取消</el-button>
          <el-button type="primary" @click="submitScoringPointForm">确定</el-button>
        </span>
      </template>
    </el-dialog>
    
    <!-- 组合得分点对话框 -->
    <el-dialog 
      title="创建组合得分点" 
      v-model="comboScoringItemDialogVisible" 
      width="600px"
      @close="closeComboScoringItemDialog"
    >
      <el-form 
        :model="comboScoringItemForm" 
        ref="comboScoringItemFormRef" 
        label-width="100px"
      >
        <el-form-item label="得分项名称" prop="name">
          <el-input v-model="comboScoringItemForm.name" />
        </el-form-item>
        <el-form-item label="描述">
          <el-input v-model="comboScoringItemForm.description" type="textarea" />
        </el-form-item>
        <el-form-item label="总分值">
          <el-input-number v-model="comboScoringItemForm.total_points" :min="0" :max="100" />
          <div style="font-size: 12px; color: #909399; margin-top: 5px;">
            整个组合得分点的总分值，所有评分点必须全部正确才给分
          </div>
        </el-form-item>
        
        <el-form-item label="包含评分点">
          <div style="margin-bottom: 10px;">
            <el-button 
              size="small" 
              @click="showAllScoringPoints = !showAllScoringPoints"
              v-if="comboScoringItemForm.scoring_points.length > 10"
            >
              {{ showAllScoringPoints ? '收起' : '展开全部' }}评分点
            </el-button>
          </div>
          <div style="max-height: 300px; overflow-y: auto;">
            <el-table 
              :data="showAllScoringPoints ? comboScoringItemForm.scoring_points : comboScoringItemForm.scoring_points.slice(0, 10)" 
              style="width: 100%"
            >
              <el-table-column prop="name" label="评分点名称" />
              <el-table-column prop="points" label="分值" width="120">
                <template #default="scope">
                  <span>{{ scope.row.points }}</span>
                </template>
              </el-table-column>
            </el-table>
            <div 
              v-if="!showAllScoringPoints && comboScoringItemForm.scoring_points.length > 10" 
              style="text-align: center; padding: 10px; color: #909399;"
            >
              还有 {{ comboScoringItemForm.scoring_points.length - 10 }} 个评分点未显示
            </div>
          </div>
          <div style="margin-top: 10px; font-size: 14px; color: #606266;">
            共 {{ comboScoringItemForm.scoring_points.length }} 个评分点，总分值：{{ comboScoringItemForm.total_points }}
            <div style="font-size: 12px; color: #909399; margin-top: 3px;">
              所有评分点必须全部正确才给分
            </div>
          </div>
        </el-form-item>
      </el-form>
      
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="closeComboScoringItemDialog">取消</el-button>
          <el-button type="primary" @click="submitComboScoringItemForm">确定</el-button>
        </span>
      </template>
    </el-dialog>
  </div>
</template>

<style scoped>
.scoring-points-container {
  padding: 20px;
}

.header {
  display: flex;
  align-items: center;
  margin-bottom: 20px;
}

.header h2 {
  margin-left: 15px;
}

.toolbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
  flex-wrap: wrap;
}

.filters {
  display: flex;
  align-items: center;
}

.table-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-top: 20px;
}

.selection-info {
  font-size: 14px;
  color: #606266;
}

.dialog-footer {
  text-align: right;
}

.dialog-footer .el-button {
  margin-left: 10px;
}
</style>