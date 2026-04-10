<template>
  <div class="projects">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>项目管理</span>
          <el-button type="primary" size="small" @click="handleAdd" v-if="userStore.userInfo.role !== 'operator'">创建项目</el-button>
        </div>
      </template>
      <el-table :data="tableData" style="width: 100%">
        <el-table-column prop="name" label="项目名称" />
        <el-table-column prop="client" label="客户名称" />
        <el-table-column prop="start_time" label="开始时间" />
        <el-table-column prop="end_time" label="结束时间" />
        <el-table-column label="操作" width="300" v-if="userStore.userInfo.role !== 'operator'">
          <template #default="scope">
            <el-button size="small" type="info" @click="viewReport(scope.row)">数据报告</el-button>
            <el-button size="small" type="primary" @click="handleEdit(scope.row)">编辑</el-button>
            <el-popconfirm title="确定要删除该项目吗？" @confirm="handleDelete(scope.row.id)">
              <template #reference>
                <el-button size="small" type="danger">删除</el-button>
              </template>
            </el-popconfirm>
            <el-button size="small" type="success" @click="handleExport(scope.row)">导出Excel</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <el-dialog v-model="dialogVisible" :title="isEdit ? '编辑项目' : '创建项目'" width="500px">
      <el-form :model="form" label-width="80px">
        <el-form-item label="项目名称">
          <el-input v-model="form.name"></el-input>
        </el-form-item>
        <el-form-item label="客户名称">
          <el-input v-model="form.client"></el-input>
        </el-form-item>
        <el-form-item label="开始时间">
          <el-date-picker v-model="form.start_time" type="date" value-format="YYYY-MM-DD" style="width: 100%"></el-date-picker>
        </el-form-item>
        <el-form-item label="结束时间">
          <el-date-picker v-model="form.end_time" type="date" value-format="YYYY-MM-DD" style="width: 100%"></el-date-picker>
        </el-form-item>
      </el-form>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="dialogVisible = false">取消</el-button>
          <el-button type="primary" @click="submitProject">确定</el-button>
        </span>
      </template>
    </el-dialog>
    <!-- 数据报告弹窗 -->
    <el-dialog v-model="reportDialogVisible" title="项目数据自动化报告" width="800px">
      <div v-if="reportData">
        <el-descriptions title="项目概览" :column="3" border>
          <el-descriptions-item label="项目名称">{{ reportData.project_name }}</el-descriptions-item>
          <el-descriptions-item label="总任务数">{{ reportData.summary.total_tasks }}</el-descriptions-item>
          <el-descriptions-item label="已完成任务">{{ reportData.summary.completed_tasks }}</el-descriptions-item>
          <el-descriptions-item label="上传图像总数">{{ reportData.summary.total_images }}</el-descriptions-item>
          <el-descriptions-item label="自动审核通过数">
            <span style="color: #67c23a; font-weight: bold;">{{ reportData.summary.approved_images }}</span>
          </el-descriptions-item>
          <el-descriptions-item label="整体合格率">
            <el-tag :type="parseFloat(reportData.summary.pass_rate) > 80 ? 'success' : 'warning'">
              {{ reportData.summary.pass_rate }}
            </el-tag>
          </el-descriptions-item>
        </el-descriptions>

        <div style="margin-top: 20px;">
          <h4>常见数据质量问题统计</h4>
          <el-row :gutter="20" style="margin-top: 10px;">
            <el-col :span="12">
              <el-card shadow="never" style="background-color: #fff1f0;">
                <div style="text-align: center;">
                  <div style="color: #f5222d; font-size: 24px; font-weight: bold;">{{ reportData.issues.missing_gps }}</div>
                  <div style="color: #666; font-size: 14px; margin-top: 5px;">缺失 GPS 坐标图片数</div>
                </div>
              </el-card>
            </el-col>
            <el-col :span="12">
              <el-card shadow="never" style="background-color: #fffbe6;">
                <div style="text-align: center;">
                  <div style="color: #fa8c16; font-size: 24px; font-weight: bold;">{{ reportData.issues.missing_time }}</div>
                  <div style="color: #666; font-size: 14px; margin-top: 5px;">缺失拍摄时间图片数</div>
                </div>
              </el-card>
            </el-col>
          </el-row>
        </div>

        <div style="margin-top: 20px;">
          <h4>各任务执行明细</h4>
          <el-table :data="reportData.task_details" style="width: 100%" height="250" border>
            <el-table-column prop="name" label="任务名称" />
            <el-table-column prop="executor" label="执行人" />
            <el-table-column prop="status" label="任务状态" />
            <el-table-column prop="total_images" label="采集数量" />
            <el-table-column prop="completion_rate" label="数据合格率" />
          </el-table>
        </div>
      </div>
      <template #footer>
        <el-button @click="reportDialogVisible = false">关闭</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted, reactive } from 'vue'
import request from '../utils/request'
import { useUserStore } from '../store'
import { ElMessage } from 'element-plus'

const tableData = ref([])
const dialogVisible = ref(false)
const reportDialogVisible = ref(false)
const reportData = ref(null)
const isEdit = ref(false)
const currentProjectId = ref(null)
const userStore = useUserStore()
const form = reactive({
  name: '',
  client: '',
  start_time: '',
  end_time: ''
})

const handleAdd = () => {
  isEdit.value = false
  form.name = ''
  form.client = ''
  form.start_time = ''
  form.end_time = ''
  dialogVisible.value = true
}

const handleEdit = (row) => {
  isEdit.value = true
  currentProjectId.value = row.id
  form.name = row.name
  form.client = row.client
  form.start_time = row.start_time
  form.end_time = row.end_time
  dialogVisible.value = true
}

const handleDelete = async (id) => {
  try {
    await request.delete(`/projects/projects/${id}/`)
    ElMessage.success('删除成功')
    fetchProjects()
  } catch (error) {
    console.error(error)
  }
}

const fetchProjects = async () => {
  try {
    const res = await request.get('/projects/projects/')
    tableData.value = res.results || res
  } catch (error) {
    console.error(error)
  }
}

onMounted(() => {
  fetchProjects()
})

const submitProject = async () => {
  try {
    if (isEdit.value) {
      await request.patch(`/projects/projects/${currentProjectId.value}/`, form)
      ElMessage.success('更新成功')
    } else {
      await request.post('/projects/projects/', form)
      ElMessage.success('创建成功')
    }
    dialogVisible.value = false
    fetchProjects()
  } catch (error) {
    console.error(error)
  }
}

const handleExport = async (row) => {
  try {
    const res = await request.get(`/projects/projects/${row.id}/export_report/`, { responseType: 'blob' })
    const url = window.URL.createObjectURL(new Blob([res]))
    const link = document.createElement('a')
    link.href = url
    link.setAttribute('download', `project_${row.id}_report.xlsx`)
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
  } catch (error) {
    console.error(error)
  }
}

const viewReport = async (row) => {
  try {
    const res = await request.get(`/projects/projects/${row.id}/data_report/`)
    reportData.value = res
    reportDialogVisible.value = true
  } catch (error) {
    console.error(error)
    ElMessage.error('获取数据报告失败')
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
