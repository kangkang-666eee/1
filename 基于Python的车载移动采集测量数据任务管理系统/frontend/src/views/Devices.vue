<template>
  <div class="devices">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>设备管理</span>
          <div>
            <el-button type="success" size="small" @click="handleExport" v-if="userStore.userInfo.role === 'admin'">导出设备清单</el-button>
            <el-button type="primary" size="small" @click="handleAdd" v-if="userStore.userInfo.role === 'admin'">添加设备</el-button>
            <el-button type="info" size="small" @click="viewBorrowRecords" v-if="userStore.userInfo.role !== 'manager'">
              {{ userStore.userInfo.role === 'admin' ? '借用审批' : '我的借用记录' }}
            </el-button>
          </div>
        </div>
      </template>
      <el-table :data="tableData" style="width: 100%">
        <el-table-column prop="name" label="设备名称" />
        <el-table-column prop="model" label="型号" />
        <el-table-column prop="serial_number" label="编号" />
        <el-table-column prop="status" label="状态">
          <template #default="scope">
            <el-tag :type="getStatusType(scope.row.status)">{{ getStatusLabel(scope.row.status) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="200">
          <template #default="scope">
            <el-button size="small" type="success" @click="handleBorrow(scope.row)" v-if="scope.row.status === 'available' && userStore.userInfo.role === 'operator'">借用</el-button>
            <el-button size="small" type="primary" @click="handleEdit(scope.row)" v-if="userStore.userInfo.role === 'admin'">编辑</el-button>
            <el-popconfirm title="确定要删除该设备吗？" @confirm="handleDelete(scope.row.id)" v-if="userStore.userInfo.role === 'admin'">
              <template #reference>
                <el-button size="small" type="danger">删除</el-button>
              </template>
            </el-popconfirm>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <el-dialog v-model="borrowDialogVisible" title="申请借用" width="500px">
      <el-form :model="borrowForm" label-width="100px">
        <el-form-item label="计划借用时间">
          <el-date-picker
            v-model="borrowForm.timeRange"
            type="datetimerange"
            range-separator="至"
            start-placeholder="开始时间"
            end-placeholder="结束时间"
            value-format="YYYY-MM-DD HH:mm:ss"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="borrowDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitBorrow">确定</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="recordsDialogVisible" title="借用记录" width="800px">
      <el-table :data="recordsData" style="width: 100%">
        <el-table-column prop="device_detail.name" label="设备" />
        <el-table-column prop="user_detail.username" label="借用人" v-if="userStore.userInfo.role === 'admin'" />
        <el-table-column prop="start_time" label="开始时间" width="160">
          <template #default="scope">{{ scope.row.start_time ? scope.row.start_time.substring(0, 16).replace('T', ' ') : '' }}</template>
        </el-table-column>
        <el-table-column prop="end_time" label="结束时间" width="160">
          <template #default="scope">{{ scope.row.end_time ? scope.row.end_time.substring(0, 16).replace('T', ' ') : '' }}</template>
        </el-table-column>
        <el-table-column prop="status" label="状态">
          <template #default="scope">
            <el-tag :type="getRecordStatusType(scope.row.status)">{{ getRecordStatusLabel(scope.row.status) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="150">
          <template #default="scope">
            <div v-if="userStore.userInfo.role === 'admin' && scope.row.status === 'pending'">
              <el-button size="small" type="success" @click="handleApprove(scope.row.id, 'approve')">批准</el-button>
              <el-button size="small" type="danger" @click="handleApprove(scope.row.id, 'reject')">拒绝</el-button>
            </div>
            <div v-if="scope.row.status === 'approved' && userStore.userInfo.role === 'operator'">
              <el-button size="small" type="warning" @click="handleReturn(scope.row.id)">归还设备</el-button>
            </div>
          </template>
        </el-table-column>
      </el-table>
    </el-dialog>

    <el-dialog v-model="deviceDialogVisible" :title="isEdit ? '编辑设备' : '添加设备'" width="500px">
      <el-form :model="deviceForm" label-width="80px">
        <el-form-item label="设备名称">
          <el-input v-model="deviceForm.name"></el-input>
        </el-form-item>
        <el-form-item label="型号">
          <el-input v-model="deviceForm.model"></el-input>
        </el-form-item>
        <el-form-item label="编号">
          <el-input v-model="deviceForm.serial_number"></el-input>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="deviceDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitDevice">确定</el-button>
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
const recordsData = ref([])
const userStore = useUserStore()
const borrowDialogVisible = ref(false)
const recordsDialogVisible = ref(false)
const deviceDialogVisible = ref(false)
const currentDeviceId = ref(null)
const isEdit = ref(false)
const currentEditDeviceId = ref(null)

const borrowForm = reactive({
  timeRange: []
})

const deviceForm = reactive({
  name: '',
  model: '',
  serial_number: ''
})

const handleAdd = () => {
  isEdit.value = false
  deviceForm.name = ''
  deviceForm.model = ''
  deviceForm.serial_number = ''
  deviceDialogVisible.value = true
}

const handleEdit = (row) => {
  isEdit.value = true
  currentEditDeviceId.value = row.id
  deviceForm.name = row.name
  deviceForm.model = row.model
  deviceForm.serial_number = row.serial_number
  deviceDialogVisible.value = true
}

const handleDelete = async (id) => {
  try {
    await request.delete(`/devices/devices/${id}/`)
    ElMessage.success('删除成功')
    fetchDevices()
  } catch (error) {
    console.error(error)
  }
}

const submitDevice = async () => {
  try {
    if (isEdit.value) {
      await request.patch(`/devices/devices/${currentEditDeviceId.value}/`, deviceForm)
      ElMessage.success('更新成功')
    } else {
      await request.post('/devices/devices/', deviceForm)
      ElMessage.success('添加成功')
    }
    deviceDialogVisible.value = false
    fetchDevices()
  } catch (error) {
    console.error(error)
  }
}

const fetchDevices = async () => {
  try {
    const res = await request.get('/devices/devices/')
    tableData.value = res.results || res
  } catch (error) {
    console.error(error)
  }
}

onMounted(() => {
  fetchDevices()
})

const getStatusType = (status) => {
  const map = {
    available: 'success',
    borrowed: 'danger',
    maintenance: 'warning'
  }
  return map[status] || 'info'
}

const getStatusLabel = (status) => {
  const map = {
    available: '可用',
    borrowed: '借出',
    maintenance: '维护中'
  }
  return map[status] || '未知'
}

const getRecordStatusType = (status) => {
  const map = {
    pending: 'warning',
    approved: 'success',
    rejected: 'danger',
    returned: 'info'
  }
  return map[status] || 'info'
}

const getRecordStatusLabel = (status) => {
  const map = {
    pending: '待审批',
    approved: '已批准',
    rejected: '已拒绝',
    returned: '已归还'
  }
  return map[status] || '未知'
}

const handleBorrow = (row) => {
  currentDeviceId.value = row.id
  borrowForm.timeRange = []
  borrowDialogVisible.value = true
}

const submitBorrow = async () => {
  if (!borrowForm.timeRange || borrowForm.timeRange.length !== 2) {
    ElMessage.warning('请选择借用时间')
    return
  }
  try {
    await request.post('/devices/borrow-records/', {
      device: currentDeviceId.value,
      start_time: borrowForm.timeRange[0],
      end_time: borrowForm.timeRange[1]
    })
    ElMessage.success('申请已提交，等待审批')
    borrowDialogVisible.value = false
  } catch (error) {
    console.error(error)
  }
}

const viewBorrowRecords = async () => {
  try {
    const res = await request.get('/devices/borrow-records/')
    recordsData.value = res.results || res
    recordsDialogVisible.value = true
  } catch (error) {
    console.error(error)
  }
}

const handleApprove = async (id, action) => {
  try {
    await request.post(`/devices/borrow-records/${id}/${action}/`)
    ElMessage.success('操作成功')
    viewBorrowRecords()
    fetchDevices()
  } catch (error) {
    console.error(error)
  }
}

const handleReturn = async (id) => {
  try {
    await request.post(`/devices/borrow-records/${id}/return_device/`)
    ElMessage.success('归还成功')
    viewBorrowRecords()
    fetchDevices()
  } catch (error) {
    console.error(error)
  }
}

const handleExport = async () => {
  try {
    const res = await request.get('/devices/devices/export/', { responseType: 'blob' })
    const url = window.URL.createObjectURL(new Blob([res]))
    const link = document.createElement('a')
    link.href = url
    link.setAttribute('download', 'devices.xlsx')
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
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
</style>
