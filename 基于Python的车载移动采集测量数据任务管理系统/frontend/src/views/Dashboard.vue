<template>
  <div class="dashboard">
    <div class="header-section">
      <h2>欢迎来到车载移动采集测量数据任务管理系统</h2>
      <p class="subtitle">在这里您可以快速了解项目进度、设备状态及预警信息</p>
    </div>

    <!-- 数据总览卡片 -->
    <el-row :gutter="20" class="overview-cards">
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card clickable" @click="handleViewAllTasks">
          <div class="stat-icon" style="background-color: #e6f7ff; color: #1890ff;">
            <el-icon><List /></el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-title">总任务数</div>
            <div class="stat-value">{{ stats.tasks.total }}</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card clickable" @click="handleViewAllImages">
          <div class="stat-icon" style="background-color: #f6ffed; color: #52c41a;">
            <el-icon><Picture /></el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-title">已采集图像</div>
            <div class="stat-value">{{ stats.images.total }}</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card clickable" @click="handleViewAllDevices">
          <div class="stat-icon" style="background-color: #fffb8f; color: #fadb14;">
            <el-icon><Monitor /></el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-title">可用设备</div>
            <div class="stat-value">{{ stats.devices.available }} / {{ stats.devices.total }}</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card clickable" @click="warningsDialogVisible = true">
          <div class="stat-icon" style="background-color: #fff1f0; color: #f5222d;">
            <el-icon><Warning /></el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-title">延期预警任务</div>
            <div class="stat-value text-danger">{{ stats.warnings.length }}</div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 系统自动化审核结果报告模块 -->
    <el-row :gutter="20" style="margin-top: 20px;" v-if="stats.quality_report">
      <el-col :span="24">
        <el-card shadow="hover" class="quality-report-card">
          <template #header>
            <div class="card-header">
              <span>系统自动化审核结果如下：</span>
              <el-tag type="success" size="small">实时数据</el-tag>
            </div>
          </template>
          
          <el-row :gutter="40">
            <el-col :span="8">
              <div class="report-overview">
                <div class="report-title">整体数据合格率</div>
                <div class="report-value success">{{ stats.quality_report.pass_rate }}</div>
                <div class="report-desc">已通过 {{ stats.quality_report.approved_images }} / 总计 {{ stats.quality_report.total_images }}</div>
              </div>
            </el-col>
            <el-col :span="16">
              <div class="report-issues">
                <div class="report-title">常见数据质量问题统计（未通过原因）</div>
                <el-row :gutter="20" style="margin-top: 15px;">
                  <el-col :span="12">
                    <div class="issue-item danger-bg">
                      <div class="issue-count">{{ stats.quality_report.issues.missing_gps }}</div>
                      <div class="issue-label">缺失 GPS 坐标图片数</div>
                    </div>
                  </el-col>
                  <el-col :span="12">
                    <div class="issue-item warning-bg">
                      <div class="issue-count">{{ stats.quality_report.issues.missing_time }}</div>
                      <div class="issue-label">缺失拍摄时间图片数</div>
                    </div>
                  </el-col>
                </el-row>
              </div>
            </el-col>
          </el-row>

          <el-divider border-style="dashed" />
          
          <div class="task-details-section">
            <div class="report-title" style="margin-bottom: 15px;">各任务执行与数据质量明细</div>
            <el-table :data="stats.quality_report.task_details" style="width: 100%" height="250" border size="small">
              <el-table-column prop="name" label="任务名称" width="150" show-overflow-tooltip />
              <el-table-column prop="project" label="所属项目" width="150" show-overflow-tooltip />
              <el-table-column prop="executor" label="执行人" width="100" />
              <el-table-column prop="status" label="任务状态" width="100" />
              <el-table-column prop="total_images" label="采集数量" align="center" />
              <el-table-column prop="approved" label="自动通过数" align="center" />
              <el-table-column prop="completion_rate" label="数据合格率" align="center">
                <template #default="scope">
                  <el-tag :type="parseFloat(scope.row.completion_rate) > 80 ? 'success' : 'warning'" size="small">
                    {{ scope.row.completion_rate }}
                  </el-tag>
                </template>
              </el-table-column>
            </el-table>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" style="margin-top: 20px;">
      <!-- 图表区域 1：任务与图像状态分布 -->
      <el-col :span="12">
        <el-card shadow="hover" class="chart-card">
          <template #header>
            <div class="card-header">
              <span>任务与审核状态分布</span>
            </div>
          </template>
          <div style="display: flex; height: 300px;">
            <v-chart class="chart" :option="taskPieOption" style="flex: 1;" />
            <v-chart class="chart" :option="imagePieOption" style="flex: 1;" />
          </div>
        </el-card>
      </el-col>

      <!-- 图表区域 2：近7天数据采集趋势 -->
      <el-col :span="12">
        <el-card shadow="hover" class="chart-card">
          <template #header>
            <div class="card-header">
              <span>近7天图像上传趋势</span>
            </div>
          </template>
          <v-chart class="chart" :option="trendLineOption" style="height: 300px;" />
        </el-card>
      </el-col>
    </el-row>

    <!-- 延期预警列表 -->
    <el-row :gutter="20" style="margin-top: 20px;">
      <el-col :span="24">
        <el-card shadow="hover">
          <template #header>
            <div class="card-header">
              <span style="color: #f56c6c; font-weight: bold;"><el-icon><Bell /></el-icon> 任务延期预警通知</span>
            </div>
          </template>
          <el-table :data="stats.warnings" style="width: 100%" v-if="stats.warnings.length > 0">
            <el-table-column prop="name" label="任务名称" />
            <el-table-column prop="executor" label="执行人" width="150" />
            <el-table-column prop="deadline" label="截止日期" width="150" />
            <el-table-column label="状态" width="150">
              <template #default="scope">
                <el-tag :type="scope.row.is_overdue ? 'danger' : 'warning'">
                  {{ scope.row.is_overdue ? '已延期' : '即将延期' }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column label="操作" width="120">
              <template #default="scope">
                <el-button size="small" type="primary" plain @click="$router.push('/tasks')">去处理</el-button>
              </template>
            </el-table-column>
          </el-table>
          <el-empty description="当前没有任何预警任务，大家做得很棒！" :image-size="80" v-else></el-empty>
        </el-card>
      </el-col>
    </el-row>

    <!-- 全部图像预览弹窗 -->
    <el-dialog v-model="imagesDialogVisible" title="已采集图像预览" width="800px">
      <div v-if="allImages && allImages.length > 0">
        <el-row :gutter="10">
          <el-col :span="6" v-for="img in allImages" :key="img.id" style="margin-bottom: 10px;">
            <el-card :body-style="{ padding: '0px' }">
              <el-image :src="img.thumbnail || img.image_file" fit="cover" style="width: 100%; height: 100px;" :preview-src-list="[img.image_file]"></el-image>
              <div style="padding: 10px; font-size: 12px; text-align: center;">
                <div style="margin-bottom: 5px;">
                  <el-tag size="small" type="info" v-if="img.longitude && img.latitude">
                    <el-icon><Location /></el-icon> {{ Number(img.longitude).toFixed(4) }}, {{ Number(img.latitude).toFixed(4) }}
                  </el-tag>
                  <el-tag size="small" type="danger" v-else>无坐标</el-tag>
                </div>
                <el-tag size="small" :type="img.status === 'approved' ? 'success' : (img.status === 'rejected' ? 'danger' : 'info')">{{ img.status === 'approved' ? '已通过' : (img.status === 'rejected' ? '已拒绝' : '待审核') }}</el-tag>
              </div>
            </el-card>
          </el-col>
        </el-row>
        
        <!-- 简单分页 -->
        <div style="display: flex; justify-content: center; margin-top: 20px;">
          <el-pagination
            v-model:current-page="imagePage"
            :page-size="12"
            layout="prev, pager, next"
            :total="totalImages"
            @current-change="handlePageChange"
          />
        </div>
      </div>
      <el-empty description="暂无图像数据" v-else></el-empty>
      <template #footer>
        <el-button @click="imagesDialogVisible = false">关闭</el-button>
      </template>
    </el-dialog>

    <!-- 全部任务列表弹窗 -->
    <el-dialog v-model="tasksDialogVisible" title="所有任务一览" width="900px">
      <el-table :data="allTasks" style="width: 100%" height="400">
        <el-table-column prop="name" label="任务名称" />
        <el-table-column prop="location" label="采集地点" />
        <el-table-column prop="deadline" label="截止日期" />
        <el-table-column prop="status" label="状态">
          <template #default="scope">
            <el-tag :type="getTaskStatusType(scope.row.status)">{{ getTaskStatusLabel(scope.row.status) }}</el-tag>
          </template>
        </el-table-column>
      </el-table>
      <template #footer>
        <el-button @click="tasksDialogVisible = false">关闭</el-button>
      </template>
    </el-dialog>

    <!-- 全部设备列表弹窗 -->
    <el-dialog v-model="devicesDialogVisible" title="所有设备一览" width="800px">
      <el-table :data="allDevices" style="width: 100%" height="400">
        <el-table-column prop="name" label="设备名称" />
        <el-table-column prop="model" label="型号" />
        <el-table-column prop="serial_number" label="编号" />
        <el-table-column prop="status" label="状态">
          <template #default="scope">
            <el-tag :type="getDeviceStatusType(scope.row.status)">{{ getDeviceStatusLabel(scope.row.status) }}</el-tag>
          </template>
        </el-table-column>
      </el-table>
      <template #footer>
        <el-button @click="devicesDialogVisible = false">关闭</el-button>
      </template>
    </el-dialog>

    <!-- 延期预警任务弹窗 -->
    <el-dialog v-model="warningsDialogVisible" title="延期预警任务" width="900px">
      <el-table :data="stats.warnings" style="width: 100%" height="400" v-if="stats.warnings.length > 0">
        <el-table-column prop="name" label="任务名称" />
        <el-table-column prop="executor" label="执行人" width="150" />
        <el-table-column prop="deadline" label="截止日期" width="150" />
        <el-table-column label="状态" width="150">
          <template #default="scope">
            <el-tag :type="scope.row.is_overdue ? 'danger' : 'warning'">
              {{ scope.row.is_overdue ? '已延期' : '即将延期' }}
            </el-tag>
          </template>
        </el-table-column>
      </el-table>
      <el-empty description="当前没有任何预警任务，大家做得很棒！" :image-size="80" v-else></el-empty>
      <template #footer>
        <el-button @click="warningsDialogVisible = false">关闭</el-button>
      </template>
    </el-dialog>

  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import request from '../utils/request'
import { List, Picture, Monitor, Warning, Bell, Location } from '@element-plus/icons-vue'
import { useUserStore } from '../store'

// 引入 ECharts
import { use } from 'echarts/core'
import { CanvasRenderer } from 'echarts/renderers'
import { PieChart, LineChart } from 'echarts/charts'
import {
  TitleComponent,
  TooltipComponent,
  LegendComponent,
  GridComponent,
} from 'echarts/components'
import VChart from 'vue-echarts'

use([
  CanvasRenderer,
  PieChart,
  LineChart,
  TitleComponent,
  TooltipComponent,
  LegendComponent,
  GridComponent
])

const userStore = useUserStore()

const stats = ref({
  tasks: { total: 0, pending: 0, in_progress: 0, completed: 0 },
  images: { total: 0, approved: 0, rejected: 0, pending: 0 },
  devices: { total: 0, available: 0, borrowed: 0, maintenance: 0 },
  trend: [],
  warnings: []
})

const imagesDialogVisible = ref(false)
const tasksDialogVisible = ref(false)
const devicesDialogVisible = ref(false)
const warningsDialogVisible = ref(false)
const allImages = ref([])
const allTasks = ref([])
const allDevices = ref([])
const imagePage = ref(1)
const totalImages = ref(0)

const fetchStats = async () => {
  try {
    const res = await request.get('/projects/dashboard/stats/')
    stats.value = res
  } catch (error) {
    console.error('Failed to fetch dashboard stats', error)
  }
}

const handleViewAllTasks = async () => {
  try {
    const res = await request.get('/projects/tasks/')
    allTasks.value = res.results || res
    tasksDialogVisible.value = true
  } catch (error) {
    console.error('Failed to fetch tasks', error)
  }
}

const getTaskStatusType = (status) => {
  const map = { pending: 'info', in_progress: 'warning', completed: 'success' }
  return map[status] || 'info'
}

const getTaskStatusLabel = (status) => {
  const map = { pending: '未开始', in_progress: '进行中', completed: '已完成' }
  return map[status] || '未知'
}

const handleViewAllDevices = async () => {
  try {
    const res = await request.get('/devices/devices/')
    allDevices.value = res.results || res
    devicesDialogVisible.value = true
  } catch (error) {
    console.error('Failed to fetch devices', error)
  }
}

const getDeviceStatusType = (status) => {
  const map = { available: 'success', borrowed: 'danger', maintenance: 'warning' }
  return map[status] || 'info'
}

const getDeviceStatusLabel = (status) => {
  const map = { available: '可用', borrowed: '借出', maintenance: '维护中' }
  return map[status] || '未知'
}

const handleViewAllImages = async () => {
  imagesDialogVisible.value = true
  fetchImages()
}

const fetchImages = async () => {
  try {
    const res = await request.get(`/projects/images/?page=${imagePage.value}&page_size=12`)
    allImages.value = res.results || res
    totalImages.value = res.count || (res.length || 0)
  } catch (error) {
    console.error('Failed to fetch images', error)
  }
}

const handlePageChange = (page) => {
  imagePage.value = page
  fetchImages()
}

onMounted(() => {
  fetchStats()
})

// ECharts Options
const taskPieOption = computed(() => ({
  title: { text: '任务状态', left: 'center', top: 'bottom', textStyle: { fontSize: 14 } },
  tooltip: { trigger: 'item' },
  legend: { top: '5%', left: 'center', itemWidth: 10, itemHeight: 10 },
  series: [
    {
      name: '任务状态',
      type: 'pie',
      radius: ['40%', '70%'],
      avoidLabelOverlap: false,
      itemStyle: {
        borderRadius: 5,
        borderColor: '#fff',
        borderWidth: 2
      },
      label: { show: false, position: 'center' },
      emphasis: {
        label: { show: true, fontSize: 16, fontWeight: 'bold' }
      },
      labelLine: { show: false },
      data: [
        { value: stats.value.tasks.pending, name: '未开始', itemStyle: { color: '#909399' } },
        { value: stats.value.tasks.in_progress, name: '进行中', itemStyle: { color: '#e6a23c' } },
        { value: stats.value.tasks.completed, name: '已完成', itemStyle: { color: '#67c23a' } }
      ]
    }
  ]
}))

const imagePieOption = computed(() => ({
  title: { text: '图像审核', left: 'center', top: 'bottom', textStyle: { fontSize: 14 } },
  tooltip: { trigger: 'item' },
  legend: { top: '5%', left: 'center', itemWidth: 10, itemHeight: 10 },
  series: [
    {
      name: '审核状态',
      type: 'pie',
      radius: ['40%', '70%'],
      avoidLabelOverlap: false,
      itemStyle: {
        borderRadius: 5,
        borderColor: '#fff',
        borderWidth: 2
      },
      label: { show: false, position: 'center' },
      emphasis: {
        label: { show: true, fontSize: 16, fontWeight: 'bold' }
      },
      labelLine: { show: false },
      data: [
        { value: stats.value.images.pending, name: '待审核', itemStyle: { color: '#909399' } },
        { value: stats.value.images.approved, name: '已通过', itemStyle: { color: '#67c23a' } },
        { value: stats.value.images.rejected, name: '已拒绝', itemStyle: { color: '#f56c6c' } }
      ]
    }
  ]
}))

const trendLineOption = computed(() => ({
  tooltip: {
    trigger: 'axis'
  },
  grid: {
    left: '3%',
    right: '4%',
    bottom: '3%',
    containLabel: true
  },
  xAxis: {
    type: 'category',
    boundaryGap: false,
    data: stats.value.trend.map(item => item.date)
  },
  yAxis: {
    type: 'value'
  },
  series: [
    {
      name: '上传图像数',
      type: 'line',
      smooth: true,
      areaStyle: {
        color: {
          type: 'linear',
          x: 0, y: 0, x2: 0, y2: 1,
          colorStops: [{
            offset: 0, color: 'rgba(64,158,255,0.5)' // 0% 处的颜色
          }, {
            offset: 1, color: 'rgba(64,158,255,0.1)' // 100% 处的颜色
          }],
          global: false // 缺省为 false
        }
      },
      itemStyle: { color: '#409EFF' },
      data: stats.value.trend.map(item => item.count)
    }
  ]
}))
</script>

<style scoped>
.dashboard {
  padding: 10px 20px 40px;
}
.header-section {
  margin-bottom: 25px;
}
.header-section h2 {
  margin: 0 0 10px 0;
  font-size: 24px;
  color: #303133;
}
.subtitle {
  margin: 0;
  color: #909399;
  font-size: 14px;
}

.stat-card {
  height: 100px;
  transition: all 0.3s;
}
.stat-card.clickable {
  cursor: pointer;
}
.stat-card.clickable:hover {
  transform: translateY(-5px);
  box-shadow: 0 4px 12px rgba(0,0,0,0.1);
}
:deep(.stat-card .el-card__body) {
  display: flex;
  align-items: center;
  padding: 20px;
  height: 100%;
  box-sizing: border-box;
}
.stat-icon {
  width: 50px;
  height: 50px;
  border-radius: 8px;
  display: flex;
  justify-content: center;
  align-items: center;
  font-size: 24px;
  margin-right: 15px;
}
.stat-info {
  flex: 1;
}
.stat-title {
  font-size: 14px;
  color: #909399;
  margin-bottom: 5px;
}
.stat-value {
  font-size: 24px;
  font-weight: bold;
  color: #303133;
}
.text-danger {
  color: #f56c6c;
}

.chart-card {
  height: 100%;
}
.card-header {
  font-weight: bold;
  display: flex;
  align-items: center;
}

.quality-report-card {
  border-left: 4px solid #67c23a;
}
.report-title {
  font-size: 16px;
  font-weight: bold;
  color: #303133;
  margin-bottom: 10px;
}
.report-value.success {
  font-size: 48px;
  font-weight: bold;
  color: #67c23a;
}
.report-desc {
  font-size: 14px;
  color: #909399;
  margin-top: 5px;
}
.issue-item {
  padding: 20px;
  border-radius: 8px;
  text-align: center;
}
.issue-item.danger-bg {
  background-color: #fef0f0;
}
.issue-item.warning-bg {
  background-color: #fdf6ec;
}
.issue-count {
  font-size: 32px;
  font-weight: bold;
}
.danger-bg .issue-count {
  color: #f56c6c;
}
.warning-bg .issue-count {
  color: #e6a23c;
}
.issue-label {
  font-size: 14px;
  color: #606266;
  margin-top: 8px;
}
</style>
