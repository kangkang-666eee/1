<template>
  <div class="tasks">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>任务管理</span>
          <el-button type="primary" size="small" v-if="userStore.userInfo.role !== 'operator'" @click="handleCreate">创建任务</el-button>
        </div>
      </template>
      <el-table :data="tableData" style="width: 100%" :row-class-name="tableRowClassName">
        <el-table-column prop="name" label="任务名称" />
        <el-table-column prop="location" label="采集地点" />
        <el-table-column prop="deadline" label="截止日期" />
        <el-table-column prop="status" label="状态">
          <template #default="scope">
            <el-tag :type="getStatusType(scope.row.status)">{{ getStatusLabel(scope.row.status) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="300">
          <template #default="scope">
            <el-button size="small" @click="handleView(scope.row)">查看</el-button>
            <el-button size="small" type="primary" @click="handleEdit(scope.row)" v-if="userStore.userInfo.role !== 'operator'">编辑</el-button>
            <el-popconfirm title="确定要删除该任务吗？" @confirm="handleDelete(scope.row.id)" v-if="userStore.userInfo.role !== 'operator'">
              <template #reference>
                <el-button size="small" type="danger">删除</el-button>
              </template>
            </el-popconfirm>
            <el-button size="small" type="primary" @click="handleUpload(scope.row)" v-if="userStore.userInfo.role === 'operator'">上传数据</el-button>
            <el-dropdown v-if="userStore.userInfo.role === 'operator'" @command="(cmd) => handleUpdateStatus(scope.row, cmd)" style="margin-left: 10px;">
              <el-button size="small" type="success">
                更新状态<el-icon class="el-icon--right"><arrow-down /></el-icon>
              </el-button>
              <template #dropdown>
                <el-dropdown-menu>
                  <el-dropdown-item command="in_progress" :disabled="scope.row.status === 'in_progress'">设为进行中</el-dropdown-item>
                  <el-dropdown-item command="completed" :disabled="scope.row.status === 'completed'">设为已完成</el-dropdown-item>
                </el-dropdown-menu>
              </template>
            </el-dropdown>
            <el-button size="small" type="warning" @click="handleReview(scope.row)" v-if="userStore.userInfo.role !== 'operator'">审核</el-button>
            <el-button size="small" type="success" @click="openAiChat(scope.row)">AI 助手</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <!-- 图像审核弹窗 -->
    <el-dialog v-model="reviewDialogVisible" title="图像审核" width="800px">
      <div v-if="currentImages.length > 0">
        <el-row :gutter="10">
          <el-col :span="6" v-for="img in currentImages" :key="img.id" style="margin-bottom: 10px;">
            <el-card :body-style="{ padding: '0px' }">
              <el-image :src="img.thumbnail || img.image_file" fit="cover" style="width: 100%; height: 100px;"></el-image>
              <div style="padding: 10px; font-size: 12px;">
                <p>状态: <el-tag size="small" :type="img.status === 'approved' ? 'success' : (img.status === 'rejected' ? 'danger' : 'info')">{{ img.status }}</el-tag></p>
                <div style="margin-top: 5px;">
                  <el-button size="small" type="success" text @click="submitReview(img.id, 'approved')">通过</el-button>
                  <el-button size="small" type="danger" text @click="submitReview(img.id, 'rejected')">拒绝</el-button>
                </div>
              </div>
            </el-card>
          </el-col>
        </el-row>
      </div>
      <div v-else>暂无图像数据</div>
      <template #footer>
        <el-button @click="reviewDialogVisible = false">关闭</el-button>
      </template>
    </el-dialog>

    <!-- 创建/编辑任务弹窗 -->
    <el-dialog v-model="taskDialogVisible" :title="isEdit ? '编辑任务' : '创建任务'" width="500px">
      <el-form :model="taskForm" label-width="80px">
        <el-form-item label="任务名称">
          <el-input v-model="taskForm.name"></el-input>
        </el-form-item>
        <el-form-item label="所属项目">
          <el-select v-model="taskForm.project" placeholder="请选择项目" style="width: 100%">
            <el-option v-for="item in projectOptions" :key="item.id" :label="item.name" :value="item.id"></el-option>
          </el-select>
        </el-form-item>
        <el-form-item label="执行人">
          <el-select v-model="taskForm.executor" placeholder="请选择执行人" style="width: 100%">
            <el-option v-for="item in userOptions" :key="item.id" :label="item.username" :value="item.id"></el-option>
          </el-select>
        </el-form-item>
        <el-form-item label="采集地点">
          <el-input v-model="taskForm.location"></el-input>
        </el-form-item>
        <el-form-item label="截止日期">
          <el-date-picker v-model="taskForm.deadline" type="date" value-format="YYYY-MM-DD" style="width: 100%"></el-date-picker>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="taskDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitTask">确定</el-button>
      </template>
    </el-dialog>

    <!-- 图像上传弹窗 -->
    <el-dialog v-model="uploadDialogVisible" title="上传图像" width="500px">
      <el-upload
        class="upload-demo"
        drag
        action="http://localhost:8000/api/projects/images/"
        :headers="uploadHeaders"
        :data="{ task: currentUploadTaskId }"
        name="image_file"
        multiple
        :on-success="handleUploadSuccess"
        :on-error="handleUploadError"
        :before-upload="beforeUpload"
      >
        <el-icon class="el-icon--upload"><upload-filled /></el-icon>
        <div class="el-upload__text">
          将文件拖到此处，或 <em>点击上传</em>
        </div>
        <template #tip>
          <div class="el-upload__tip">
            支持 jpg/png 文件，后台将自动提取 GPS 信息
          </div>
        </template>
      </el-upload>
    </el-dialog>

    <!-- 手动输入坐标弹窗 -->
    <el-dialog v-model="gpsDialogVisible" title="补充 GPS 坐标" width="400px" :close-on-click-modal="false" :show-close="false">
      <div style="margin-bottom: 20px;">系统未在图片 <strong>{{ currentMissingGpsImageName }}</strong> 中提取到 GPS 信息，请手动补充坐标：</div>
      <el-form :model="gpsForm" label-width="80px">
        <el-form-item label="经度">
          <el-input v-model="gpsForm.longitude" placeholder="例如: 116.397128"></el-input>
        </el-form-item>
        <el-form-item label="纬度">
          <el-input v-model="gpsForm.latitude" placeholder="例如: 39.916527"></el-input>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="skipGps">跳过</el-button>
        <el-button type="primary" @click="submitGps">确定</el-button>
      </template>
    </el-dialog>
    <!-- 任务详情弹窗 -->
    <el-dialog v-model="viewDialogVisible" title="任务详情" width="600px">
      <div v-if="currentTask">
        <el-descriptions :column="1" border>
          <el-descriptions-item label="任务名称">{{ currentTask.name }}</el-descriptions-item>
          <el-descriptions-item label="所属项目">
            {{ projectOptions.find(p => p.id === currentTask.project)?.name || currentTask.project }}
          </el-descriptions-item>
          <el-descriptions-item label="执行人">{{ currentTask.executor_detail?.username }}</el-descriptions-item>
          <el-descriptions-item label="采集地点">{{ currentTask.location }}</el-descriptions-item>
          <el-descriptions-item label="截止日期">{{ currentTask.deadline }}</el-descriptions-item>
          <el-descriptions-item label="当前状态">
            <el-tag :type="getStatusType(currentTask.status)">{{ getStatusLabel(currentTask.status) }}</el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="已上传图像数">{{ currentTask.images?.length || 0 }} 张</el-descriptions-item>
        </el-descriptions>
        
        <div style="margin-top: 20px;" v-if="currentTask.images && currentTask.images.length > 0">
          <h4 style="margin-bottom: 10px;">已上传图像预览:</h4>
          <el-row :gutter="10">
            <el-col :span="6" v-for="img in currentTask.images" :key="img.id" style="margin-bottom: 10px;">
              <el-card :body-style="{ padding: '0px' }">
                <el-image :src="img.thumbnail || img.image_file" fit="cover" style="width: 100%; height: 80px;" :preview-src-list="[img.image_file]"></el-image>
                <div style="padding: 5px; font-size: 12px; text-align: center;">
                  <div style="margin-bottom: 3px; font-size: 10px; color: #909399;" v-if="img.capture_time">
                    <el-icon><Clock /></el-icon> {{ img.capture_time.substring(0, 16).replace('T', ' ') }}
                  </div>
                  <div style="margin-bottom: 3px; font-size: 10px; color: #909399;" v-if="img.longitude && img.latitude">
                    <el-icon><Location /></el-icon> {{ Number(img.longitude).toFixed(4) }}, {{ Number(img.latitude).toFixed(4) }}
                  </div>
                  <el-tag size="small" :type="img.status === 'approved' ? 'success' : (img.status === 'rejected' ? 'danger' : 'info')">{{ img.status === 'approved' ? '通过' : (img.status === 'rejected' ? '拒绝' : '待审核') }}</el-tag>
                </div>
              </el-card>
            </el-col>
          </el-row>
        </div>
      </div>
      <template #footer>
        <el-button @click="viewDialogVisible = false">关闭</el-button>
      </template>
    </el-dialog>

    <!-- AI 聊天助手弹窗 -->
    <el-dialog v-model="aiChatVisible" title="AI 智能采集助手" width="600px" custom-class="ai-chat-dialog">
      <div class="chat-container" ref="chatScrollRef">
        <div v-for="(msg, index) in chatHistory" :key="index" :class="['chat-msg', msg.role]">
          <div class="msg-avatar">
            <el-icon v-if="msg.role === 'assistant'"><Cpu /></el-icon>
            <el-icon v-else><User /></el-icon>
          </div>
          <div class="msg-content">
            <div class="msg-bubble">{{ msg.content }}</div>
          </div>
        </div>
        <div v-if="aiLoading" class="chat-msg assistant">
          <div class="msg-avatar"><el-icon class="is-loading"><Loading /></el-icon></div>
          <div class="msg-content">
            <div class="msg-bubble">正在思考中...</div>
          </div>
        </div>
      </div>
      <template #footer>
        <div class="chat-input-area">
          <el-input
            v-model="userMsg"
            placeholder="询问关于此任务的进度、质量或建议..."
            @keyup.enter="sendAiMsg"
            :disabled="aiLoading"
          >
            <template #append>
              <el-button @click="sendAiMsg" :loading="aiLoading">发送</el-button>
            </template>
          </el-input>
        </div>
      </template>
    </el-dialog>

  </div>
</template>

<script setup>
import { ref, onMounted, computed, reactive, nextTick } from 'vue'
import request from '../utils/request'
import { useUserStore } from '../store'
import { ElMessage } from 'element-plus'
import { UploadFilled, ArrowDown, Location, Clock, Cpu, User, Loading } from '@element-plus/icons-vue'

const tableData = ref([])
const userStore = useUserStore()
const reviewDialogVisible = ref(false)
const uploadDialogVisible = ref(false)
const taskDialogVisible = ref(false)
const isEdit = ref(false)
const currentTaskId = ref(null)
const viewDialogVisible = ref(false)
const currentUploadTaskId = ref(null)
const currentImages = ref([])
const currentTask = ref(null)
const analyzingId = ref(null)

const aiChatVisible = ref(false)
const chatHistory = ref([])
const userMsg = ref('')
const aiLoading = ref(false)
const currentAiTaskId = ref(null)
const chatScrollRef = ref(null)

const projectOptions = ref([])
const userOptions = ref([])
const taskForm = reactive({
  name: '',
  project: '',
  executor: '',
  location: '',
  deadline: ''
})

const handleUpdateStatus = async (row, newStatus) => {
  try {
    await request.post(`/projects/tasks/${row.id}/update_status/`, { status: newStatus })
    ElMessage.success('状态更新成功')
    fetchTasks()
  } catch (error) {
    console.error(error)
  }
}

const handleCreate = async () => {
  isEdit.value = false
  taskForm.name = ''
  taskForm.project = ''
  taskForm.executor = ''
  taskForm.location = ''
  taskForm.deadline = ''
  try {
    const pRes = await request.get('/projects/projects/')
    projectOptions.value = pRes.results || pRes
    const uRes = await request.get('/users/')
    userOptions.value = (uRes.results || uRes).filter(u => u.role === 'operator')
    taskDialogVisible.value = true
  } catch (error) {
    console.error(error)
  }
}

const handleEdit = async (row) => {
  isEdit.value = true
  currentTaskId.value = row.id
  taskForm.name = row.name
  taskForm.project = row.project
  taskForm.executor = row.executor
  taskForm.location = row.location
  taskForm.deadline = row.deadline
  try {
    const pRes = await request.get('/projects/projects/')
    projectOptions.value = pRes.results || pRes
    const uRes = await request.get('/users/')
    userOptions.value = (uRes.results || uRes).filter(u => u.role === 'operator')
    taskDialogVisible.value = true
  } catch (error) {
    console.error(error)
  }
}

const handleDelete = async (id) => {
  try {
    await request.delete(`/projects/tasks/${id}/`)
    ElMessage.success('删除成功')
    fetchTasks()
  } catch (error) {
    console.error(error)
  }
}

const submitTask = async () => {
  try {
    if (isEdit.value) {
      await request.patch(`/projects/tasks/${currentTaskId.value}/`, taskForm)
      ElMessage.success('更新成功')
    } else {
      await request.post('/projects/tasks/', taskForm)
      ElMessage.success('创建成功')
    }
    taskDialogVisible.value = false
    fetchTasks()
  } catch (error) {
    console.error(error)
  }
}

const uploadHeaders = computed(() => {
  return {
    Authorization: `Bearer ${userStore.token}`
  }
})

const gpsDialogVisible = ref(false)
const currentMissingGpsImageId = ref(null)
const currentMissingGpsImageName = ref('')
const gpsForm = reactive({
  longitude: '',
  latitude: ''
})

const beforeUpload = (file) => {
  const isImage = file.type === 'image/jpeg' || file.type === 'image/png'
  if (!isImage) {
    ElMessage.error('上传头像图片只能是 JPG/PNG 格式!')
  }
  return isImage
}

const handleUploadSuccess = (response, uploadFile) => {
  ElMessage.success('上传成功')
  fetchTasks()
  
  // 检查是否提取到了 GPS 信息
  if (!response.longitude || !response.latitude) {
    currentMissingGpsImageId.value = response.id
    currentMissingGpsImageName.value = uploadFile.name
    gpsForm.longitude = ''
    gpsForm.latitude = ''
    gpsDialogVisible.value = true
  }
}

const handleUploadError = (error) => {
  console.error(error)
  ElMessage.error('上传失败，请检查网络或联系管理员')
}

const skipGps = () => {
  gpsDialogVisible.value = false
  currentMissingGpsImageId.value = null
}

const submitGps = async () => {
  if (!gpsForm.longitude || !gpsForm.latitude) {
    ElMessage.warning('请填写完整的经纬度信息')
    return
  }
  try {
    await request.patch(`/projects/images/${currentMissingGpsImageId.value}/`, {
      longitude: parseFloat(gpsForm.longitude),
      latitude: parseFloat(gpsForm.latitude)
    })
    ElMessage.success('坐标补充成功')
    gpsDialogVisible.value = false
    fetchTasks()
  } catch (error) {
    console.error(error)
  }
}

const fetchTasks = async () => {
  try {
    const res = await request.get('/projects/tasks/')
    tableData.value = res.results || res
  } catch (error) {
    console.error(error)
  }
}

const openAiChat = (row) => {
  currentAiTaskId.value = row.id
  chatHistory.value = [
    { role: 'assistant', content: `你好！我是当前任务“${row.name}”的智能采集助手。请问你需要了解什么信息或有什么问题？` }
  ]
  userMsg.value = ''
  aiChatVisible.value = true
}

const sendAiMsg = async () => {
  if (!userMsg.value.trim() || aiLoading.value) return
  
  const msgText = userMsg.value.trim()
  chatHistory.value.push({ role: 'user', content: msgText })
  userMsg.value = ''
  aiLoading.value = true
  scrollToBottom()

  try {
    const res = await request.post(`/projects/tasks/${currentAiTaskId.value}/ai_chat/`, {
      message: msgText,
      history: chatHistory.value.slice(0, -1) // 发送历史但不包含刚刚推入的 user 消息
    })
    
    chatHistory.value.push({ role: 'assistant', content: res.response })
  } catch (error) {
    console.error(error)
    chatHistory.value.push({ role: 'assistant', content: '抱歉，系统出现错误，请稍后再试。' })
  } finally {
    aiLoading.value = false
    scrollToBottom()
  }
}

const scrollToBottom = () => {
  nextTick(() => {
    if (chatScrollRef.value) {
      chatScrollRef.value.scrollTop = chatScrollRef.value.scrollHeight
    }
  })
}

const handleAiAnalyze = async (row) => {
  analyzingId.value = row.id
  try {
    const res = await request.get(`/projects/tasks/${row.id}/ai_analyze/`)
    ElMessage({
      message: res.analysis,
      type: 'success',
      duration: 5000,
      showClose: true
    })
  } catch (error) {
    console.error(error)
  } finally {
    analyzingId.value = null
  }
}

onMounted(() => {
  fetchTasks()
})

const getStatusType = (status) => {
  const map = {
    pending: 'info',
    in_progress: 'warning',
    completed: 'success'
  }
  return map[status] || 'info'
}

const getStatusLabel = (status) => {
  const map = {
    pending: '未开始',
    in_progress: '进行中',
    completed: '已完成'
  }
  return map[status] || '未知'
}

// 延期任务高亮
const tableRowClassName = ({ row }) => {
  if (row.status !== 'completed' && row.deadline) {
    const today = new Date()
    const deadline = new Date(row.deadline)
    const diffTime = deadline - today
    const diffDays = Math.ceil(diffTime / (1000 * 60 * 60 * 24))
    if (diffDays < 0) {
      return 'overdue-row'
    } else if (diffDays <= 2) {
      return 'warning-row'
    }
  }
  return ''
}

const handleView = async (row) => {
  currentTask.value = row
  // 如果当前项目列表为空，尝试获取一下项目列表以便在详情中显示项目名称
  if (projectOptions.value.length === 0) {
    try {
      const pRes = await request.get('/projects/projects/')
      projectOptions.value = pRes.results || pRes
    } catch (e) {
      console.error(e)
    }
  }
  viewDialogVisible.value = true
}

const handleUpload = (row) => {
  currentUploadTaskId.value = row.id
  uploadDialogVisible.value = true
}

const handleReview = (row) => {
  currentImages.value = row.images || []
  reviewDialogVisible.value = true
}

const submitReview = async (imageId, status) => {
  try {
    await request.post(`/projects/images/${imageId}/review/`, { status })
    ElMessage.success('审核完成')
    fetchTasks()
    // 重新加载当前弹窗的图像状态
    const task = tableData.value.find(t => t.images.some(i => i.id === imageId))
    if (task) {
      const updatedTask = await request.get(`/projects/tasks/${task.id}/`)
      currentImages.value = updatedTask.images
    }
  } catch (error) {
    console.error(error)
  }
}
</script>

<style scoped>
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
:deep(.el-table .warning-row) {
  --el-table-tr-bg-color: var(--el-color-warning-light-9);
}
:deep(.el-table .overdue-row) {
  --el-table-tr-bg-color: var(--el-color-danger-light-9);
}

/* AI 聊天弹窗样式 */
:deep(.ai-chat-dialog .el-dialog__body) {
  padding: 0 !important;
}
.chat-container {
  height: 400px;
  overflow-y: auto;
  padding: 20px;
  background-color: #f5f7fa;
}
.chat-msg {
  display: flex;
  margin-bottom: 20px;
  align-items: flex-start;
}
.chat-msg.user {
  flex-direction: row-reverse;
}
.msg-avatar {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  display: flex;
  justify-content: center;
  align-items: center;
  font-size: 24px;
  flex-shrink: 0;
}
.chat-msg.assistant .msg-avatar {
  background-color: #67c23a;
  color: white;
  margin-right: 15px;
}
.chat-msg.user .msg-avatar {
  background-color: #409eff;
  color: white;
  margin-left: 15px;
}
.msg-bubble {
  max-width: 400px;
  padding: 12px 16px;
  border-radius: 8px;
  font-size: 14px;
  line-height: 1.5;
  word-wrap: break-word;
  white-space: pre-wrap;
}
.chat-msg.assistant .msg-bubble {
  background-color: white;
  color: #303133;
  box-shadow: 0 2px 4px rgba(0,0,0,0.05);
  border-top-left-radius: 0;
}
.chat-msg.user .msg-bubble {
  background-color: #409eff;
  color: white;
  border-top-right-radius: 0;
}
.chat-input-area {
  padding: 10px;
}
</style>
