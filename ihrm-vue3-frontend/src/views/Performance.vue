<template>
  <div class="page-container">
    <el-tabs v-model="activeTab" @tab-change="handleTabChange">
      <el-tab-pane label="考核模板" name="templates">
        <div class="table-toolbar">
          <el-button type="primary" @click="handleAddTemplate">
            <el-icon><Plus /></el-icon>新增模板
          </el-button>
        </div>

        <el-table :data="templateData" v-loading="templateLoading" stripe>
          <el-table-column prop="id" label="ID" width="80" />
          <el-table-column prop="name" label="模板名称" min-width="200" />
          <el-table-column prop="description" label="描述" min-width="200" />
          <el-table-column prop="category" label="考核类别" width="120">
            <template #default="{ row }">
              <el-tag>{{ getCategoryLabel(row.category) }}</el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="max_score" label="最高分" width="100" />
          <el-table-column prop="status" label="状态" width="80">
            <template #default="{ row }">
              <el-tag :type="row.status === 1 ? 'success' : 'info'">
                {{ row.status === 1 ? '启用' : '停用' }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column label="操作" width="200" fixed="right">
            <template #default="{ row }">
              <el-button link type="primary" @click="handleEditTemplate(row)">编辑</el-button>
              <el-button link type="danger" @click="handleDeleteTemplate(row)">删除</el-button>
            </template>
          </el-table-column>
        </el-table>
      </el-tab-pane>

      <el-tab-pane label="评分记录" name="reviews">
        <div class="table-toolbar">
          <el-button type="primary" @click="handleAddReview">
            <el-icon><Plus /></el-icon>新增评分
          </el-button>
        </div>

        <el-table :data="reviewData" v-loading="reviewLoading" stripe>
          <el-table-column prop="id" label="ID" width="80" />
          <el-table-column prop="employee_id" label="员工ID" width="100" />
          <el-table-column prop="template_id" label="模板ID" width="100" />
          <el-table-column prop="score" label="评分" width="100" />
          <el-table-column prop="comments" label="评语" min-width="200" />
          <el-table-column prop="review_date" label="考核日期" width="120" />
          <el-table-column prop="status" label="状态" width="100">
            <template #default="{ row }">
              <el-tag :type="getStatusType(row.status)">
                {{ getStatusLabel(row.status) }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column label="操作" width="250" fixed="right">
            <template #default="{ row }">
              <el-button link type="primary" @click="handleApprove(row)" v-if="row.status === 'pending'">通过</el-button>
              <el-button link type="danger" @click="handleReject(row)" v-if="row.status === 'pending'">驳回</el-button>
              <el-button link type="primary" @click="handleEditReview(row)">编辑</el-button>
              <el-button link type="danger" @click="handleDeleteReview(row)">删除</el-button>
            </template>
          </el-table-column>
        </el-table>
      </el-tab-pane>

      <el-tab-pane label="统计报表" name="statistics">
        <el-card>
          <template #header>
            <span>绩效统计</span>
          </template>
          <el-row :gutter="20">
            <el-col :span="6">
              <el-statistic title="总评分次数" :value="statistics.total_count" />
            </el-col>
            <el-col :span="6">
              <el-statistic title="平均分" :value="statistics.average_score" :precision="2" />
            </el-col>
            <el-col :span="6">
              <el-statistic title="已通过" :value="statistics.approved_count">
                <template #suffix>
                  <el-tag type="success" size="small">通过</el-tag>
                </template>
              </el-statistic>
            </el-col>
            <el-col :span="6">
              <el-statistic title="待审批" :value="statistics.pending_count">
                <template #suffix>
                  <el-tag type="warning" size="small">待审</el-tag>
                </template>
              </el-statistic>
            </el-col>
          </el-row>
        </el-card>
      </el-tab-pane>
    </el-tabs>

    <el-dialog 
      v-model="templateDialogVisible" 
      :title="templateDialogTitle" 
      width="500px"
      @close="resetTemplateForm"
    >
      <el-form ref="templateFormRef" :model="templateForm" :rules="templateRules" label-width="100px">
        <el-form-item label="模板名称" prop="name">
          <el-input v-model="templateForm.name" />
        </el-form-item>
        <el-form-item label="描述" prop="description">
          <el-input v-model="templateForm.description" type="textarea" :rows="3" />
        </el-form-item>
        <el-form-item label="考核类别" prop="category">
          <el-select v-model="templateForm.category" style="width: 100%;">
            <el-option label="季度考核" value="quarterly" />
            <el-option label="年度考核" value="annual" />
            <el-option label="月度考核" value="monthly" />
            <el-option label="项目考核" value="project" />
          </el-select>
        </el-form-item>
        <el-form-item label="最高分" prop="max_score">
          <el-input-number v-model="templateForm.max_score" :min="0" :max="1000" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="templateDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleTemplateSubmit" :loading="templateSubmitLoading">确定</el-button>
      </template>
    </el-dialog>

    <el-dialog 
      v-model="reviewDialogVisible" 
      :title="reviewDialogTitle" 
      width="500px"
      @close="resetReviewForm"
    >
      <el-form ref="reviewFormRef" :model="reviewForm" :rules="reviewRules" label-width="100px">
        <el-form-item label="员工ID" prop="employee_id">
          <el-input-number v-model="reviewForm.employee_id" :min="1" />
        </el-form-item>
        <el-form-item label="模板ID" prop="template_id">
          <el-input-number v-model="reviewForm.template_id" :min="1" />
        </el-form-item>
        <el-form-item label="评分" prop="score">
          <el-input-number v-model="reviewForm.score" :min="0" :max="100" />
        </el-form-item>
        <el-form-item label="考核日期" prop="review_date">
          <el-date-picker 
            v-model="reviewForm.review_date" 
            type="date" 
            placeholder="选择日期"
            format="YYYY-MM-DD"
            value-format="YYYY-MM-DD"
            style="width: 100%;"
          />
        </el-form-item>
        <el-form-item label="评语" prop="comments">
          <el-input v-model="reviewForm.comments" type="textarea" :rows="3" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="reviewDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleReviewSubmit" :loading="reviewSubmitLoading">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import performanceApi from '../api/performance'

const activeTab = ref('templates')
const templateData = ref([])
const reviewData = ref([])
const templateLoading = ref(false)
const reviewLoading = ref(false)
const statistics = reactive({
  total_count: 0,
  average_score: 0,
  approved_count: 0,
  rejected_count: 0,
  pending_count: 0
})

const templateDialogVisible = ref(false)
const templateDialogTitle = ref('')
const templateSubmitLoading = ref(false)
const templateFormRef = ref(null)
const isEditTemplate = ref(false)
const editTemplateId = ref(null)

const templateForm = reactive({
  name: '',
  description: '',
  category: 'quarterly',
  max_score: 100
})

const templateRules = {
  name: [{ required: true, message: '请输入模板名称', trigger: 'blur' }]
}

const reviewDialogVisible = ref(false)
const reviewDialogTitle = ref('')
const reviewSubmitLoading = ref(false)
const reviewFormRef = ref(null)
const isEditReview = ref(false)
const editReviewId = ref(null)

const reviewForm = reactive({
  employee_id: null,
  template_id: null,
  score: null,
  review_date: '',
  comments: ''
})

const reviewRules = {
  employee_id: [{ required: true, message: '请输入员工ID', trigger: 'blur' }],
  template_id: [{ required: true, message: '请输入模板ID', trigger: 'blur' }]
}

const getCategoryLabel = (category) => {
  const map = {
    quarterly: '季度考核',
    annual: '年度考核',
    monthly: '月度考核',
    project: '项目考核'
  }
  return map[category] || category
}

const getStatusLabel = (status) => {
  const map = {
    pending: '待审批',
    approved: '已通过',
    rejected: '已驳回'
  }
  return map[status] || status
}

const getStatusType = (status) => {
  const map = {
    pending: 'warning',
    approved: 'success',
    rejected: 'danger'
  }
  return map[status] || ''
}

const loadTemplates = async () => {
  templateLoading.value = true
  try {
    const response = await performanceApi.getTemplateList({ page: 1, page_size: 100 })
    if (response.data.success) {
      templateData.value = response.data.data
    }
  } catch (error) {
    ElMessage.error('加载模板失败')
  } finally {
    templateLoading.value = false
  }
}

const loadReviews = async () => {
  reviewLoading.value = true
  try {
    const response = await performanceApi.getReviewList({ page: 1, page_size: 100 })
    if (response.data.success) {
      reviewData.value = response.data.data
    }
  } catch (error) {
    ElMessage.error('加载评分记录失败')
  } finally {
    reviewLoading.value = false
  }
}

const loadStatistics = async () => {
  try {
    const response = await performanceApi.getStatistics({})
    if (response.data.success) {
      Object.assign(statistics, response.data.data)
    }
  } catch (error) {
    console.error('加载统计失败:', error)
  }
}

const handleTabChange = (tab) => {
  if (tab === 'templates') {
    loadTemplates()
  } else if (tab === 'reviews') {
    loadReviews()
  } else if (tab === 'statistics') {
    loadStatistics()
  }
}

const handleAddTemplate = () => {
  templateDialogTitle.value = '新增模板'
  isEditTemplate.value = false
  templateDialogVisible.value = true
}

const handleEditTemplate = (row) => {
  templateDialogTitle.value = '编辑模板'
  isEditTemplate.value = true
  editTemplateId.value = row.id
  Object.assign(templateForm, {
    name: row.name,
    description: row.description || '',
    category: row.category,
    max_score: row.max_score
  })
  templateDialogVisible.value = true
}

const handleDeleteTemplate = async (row) => {
  try {
    await ElMessageBox.confirm('确定要删除该模板吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    await performanceApi.deleteTemplate(row.id)
    ElMessage.success('删除成功')
    loadTemplates()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('删除失败')
    }
  }
}

const handleTemplateSubmit = async () => {
  if (!templateFormRef.value) return
  
  await templateFormRef.value.validate(async (valid) => {
    if (valid) {
      templateSubmitLoading.value = true
      try {
        if (isEditTemplate.value) {
          await performanceApi.updateTemplate(editTemplateId.value, templateForm)
          ElMessage.success('更新成功')
        } else {
          await performanceApi.createTemplate(templateForm)
          ElMessage.success('创建成功')
        }
        templateDialogVisible.value = false
        loadTemplates()
      } catch (error) {
        ElMessage.error(isEditTemplate.value ? '更新失败' : '创建失败')
      } finally {
        templateSubmitLoading.value = false
      }
    }
  })
}

const resetTemplateForm = () => {
  templateFormRef.value?.resetFields()
  Object.assign(templateForm, {
    name: '',
    description: '',
    category: 'quarterly',
    max_score: 100
  })
}

const handleAddReview = () => {
  reviewDialogTitle.value = '新增评分'
  isEditReview.value = false
  reviewDialogVisible.value = true
}

const handleEditReview = (row) => {
  reviewDialogTitle.value = '编辑评分'
  isEditReview.value = true
  editReviewId.value = row.id
  Object.assign(reviewForm, {
    employee_id: row.employee_id,
    template_id: row.template_id,
    score: row.score,
    review_date: row.review_date || '',
    comments: row.comments || ''
  })
  reviewDialogVisible.value = true
}

const handleDeleteReview = async (row) => {
  try {
    await ElMessageBox.confirm('确定要删除该评分记录吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    await performanceApi.deleteReview(row.id)
    ElMessage.success('删除成功')
    loadReviews()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('删除失败')
    }
  }
}

const handleApprove = async (row) => {
  try {
    await performanceApi.approveReview(row.id, { approve: true, comments: '审批通过' })
    ElMessage.success('审批通过')
    loadReviews()
    loadStatistics()
  } catch (error) {
    ElMessage.error('审批失败')
  }
}

const handleReject = async (row) => {
  try {
    await performanceApi.approveReview(row.id, { approve: false, comments: '审批驳回' })
    ElMessage.success('已驳回')
    loadReviews()
    loadStatistics()
  } catch (error) {
    ElMessage.error('操作失败')
  }
}

const handleReviewSubmit = async () => {
  if (!reviewFormRef.value) return
  
  await reviewFormRef.value.validate(async (valid) => {
    if (valid) {
      reviewSubmitLoading.value = true
      try {
        if (isEditReview.value) {
          await performanceApi.updateReview(editReviewId.value, reviewForm)
          ElMessage.success('更新成功')
        } else {
          await performanceApi.submitReview(reviewForm)
          ElMessage.success('创建成功')
        }
        reviewDialogVisible.value = false
        loadReviews()
        loadStatistics()
      } catch (error) {
        ElMessage.error(isEditReview.value ? '更新失败' : '创建失败')
      } finally {
        reviewSubmitLoading.value = false
      }
    }
  })
}

const resetReviewForm = () => {
  reviewFormRef.value?.resetFields()
  Object.assign(reviewForm, {
    employee_id: null,
    template_id: null,
    score: null,
    review_date: '',
    comments: ''
  })
}

onMounted(() => {
  loadTemplates()
})
</script>
