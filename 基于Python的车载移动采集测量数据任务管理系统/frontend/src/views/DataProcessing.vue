<template>
  <div class="data-processing">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>数据处理工作台</span>
          <el-button type="primary" size="small" @click="handleAutoProcess" :loading="processing">自动化数据清洗与逆地理编码</el-button>
        </div>
      </template>
      
      <div style="margin-bottom: 20px;">
        <el-alert
          title="功能说明：此工作台用于对系统内带有经纬度的图片进行批量处理。点击右上角按钮，系统将自动纠偏异常坐标，并根据坐标自动补全/修正对应任务的中文地理位置。"
          type="info"
          show-icon
          :closable="false"
        />
      </div>

      <el-table :data="tableData" style="width: 100%" v-loading="loading">
        <el-table-column label="图片预览" width="120">
          <template #default="scope">
            <div class="image-wrapper">
              <el-image 
                :src="scope.row.thumbnail || scope.row.image_file" 
                style="width: 60px; height: 60px;" 
                fit="cover" 
                :preview-src-list="[scope.row.image_file]"
                preview-teleported
                hide-on-click-modal
              />
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="task_name" label="所属任务" />
        <el-table-column label="当前坐标 (经度, 纬度)" width="200">
          <template #default="scope">
            <span v-if="scope.row.longitude && scope.row.latitude">
              {{ Number(scope.row.longitude).toFixed(5) }}, {{ Number(scope.row.latitude).toFixed(5) }}
            </span>
            <el-tag type="danger" size="small" v-else>无坐标</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="capture_time" label="拍摄时间" width="160">
          <template #default="scope">
            {{ scope.row.capture_time ? scope.row.capture_time.substring(0, 16).replace('T', ' ') : '-' }}
          </template>
        </el-table-column>
        <el-table-column label="解析地址" prop="resolved_address">
          <template #default="scope">
            {{ scope.row.resolved_address || '待解析' }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="180">
          <template #default="scope">
            <el-button size="small" type="primary" @click="handleEdit(scope.row)">编辑</el-button>
            <el-popconfirm title="确定要删除该图像数据吗？" @confirm="handleDelete(scope.row.id)">
              <template #reference>
                <el-button size="small" type="danger">删除</el-button>
              </template>
            </el-popconfirm>
          </template>
        </el-table-column>
      </el-table>
      
      <div style="display: flex; justify-content: center; margin-top: 20px;">
        <el-pagination
          v-model:current-page="currentPage"
          :page-size="10"
          layout="total, prev, pager, next"
          :total="total"
          @current-change="handlePageChange"
        />
      </div>
    </el-card>

    <!-- 编辑图像信息弹窗 -->
    <el-dialog v-model="editDialogVisible" title="编辑图像信息" width="500px">
      <el-form :model="editForm" label-width="80px">
        <el-form-item label="经度">
          <el-input v-model="editForm.longitude"></el-input>
        </el-form-item>
        <el-form-item label="纬度">
          <el-input v-model="editForm.latitude"></el-input>
        </el-form-item>
        <el-form-item label="解析地址">
          <el-input v-model="editForm.resolved_address"></el-input>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="editDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitEdit">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import request from '../utils/request'
import { ElMessage } from 'element-plus'

const tableData = ref([])
const loading = ref(false)
const processing = ref(false)
const currentPage = ref(1)
const total = ref(0)

const editDialogVisible = ref(false)
const currentEditId = ref(null)
const editForm = reactive({
  longitude: '',
  latitude: '',
  resolved_address: ''
})

const fetchImages = async () => {
  loading.value = true
  try {
    const res = await request.get(`/projects/images/?page=${currentPage.value}&page_size=10`)
    // Map task name for display
    const imagesWithTaskName = await Promise.all((res.results || res).map(async (img) => {
      try {
        const taskRes = await request.get(`/projects/tasks/${img.task}/`)
        return { ...img, task_name: taskRes.name }
      } catch (e) {
        return { ...img, task_name: `Task ${img.task}` }
      }
    }))
    tableData.value = imagesWithTaskName
    total.value = res.count || (res.length || 0)
  } catch (error) {
    console.error(error)
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  fetchImages()
})

const handlePageChange = (val) => {
  currentPage.value = val
  fetchImages()
}

const handleAutoProcess = async () => {
  processing.value = true
  try {
    const res = await request.post('/projects/images/auto_process/')
    ElMessage.success(res.detail || '处理完成')
    fetchImages()
  } catch (error) {
    console.error(error)
    ElMessage.error('处理失败，请稍后再试')
  } finally {
    processing.value = false
  }
}

const handleEdit = (row) => {
  currentEditId.value = row.id
  editForm.longitude = row.longitude || ''
  editForm.latitude = row.latitude || ''
  editForm.resolved_address = row.resolved_address || ''
  editDialogVisible.value = true
}

const handleDelete = async (id) => {
  try {
    await request.delete(`/projects/images/${id}/`)
    ElMessage.success('删除成功')
    fetchImages()
  } catch (error) {
    console.error(error)
  }
}

const submitEdit = async () => {
  try {
    await request.patch(`/projects/images/${currentEditId.value}/`, {
      longitude: editForm.longitude ? parseFloat(editForm.longitude) : null,
      latitude: editForm.latitude ? parseFloat(editForm.latitude) : null,
      resolved_address: editForm.resolved_address
    })
    ElMessage.success('更新成功')
    editDialogVisible.value = false
    fetchImages()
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

.image-wrapper {
  display: inline-block;
  background-color: #f5f5f5;
  border: 1px solid #dcdfe6;
  border-radius: 4px;
  padding: 2px;
}

.image-wrapper :deep(.el-image) {
  display: block;
}
</style>

<style>
/* 图片预览遮罩层背景色 - 全局样式 */
.el-image-viewer__wrapper {
  position: fixed !important;
  top: 0 !important;
  right: 0 !important;
  bottom: 0 !important;
  left: 0 !important;
}

.el-image-viewer__mask {
  position: absolute !important;
  top: 0 !important;
  left: 0 !important;
  width: 100% !important;
  height: 100% !important;
  background-color: rgba(0, 0, 0, 0.9) !important;
  opacity: 1 !important;
}

.el-image-viewer__canvas {
  position: relative !important;
  z-index: 1 !important;
}

.el-image-viewer__btn {
  z-index: 2 !important;
}
</style>
