<template>
  <div class="user-manage">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>用户管理</span>
          <el-button type="primary" size="small" @click="handleAdd">添加用户</el-button>
        </div>
      </template>
      <el-table :data="tableData" style="width: 100%">
        <el-table-column prop="username" label="用户名" />
        <el-table-column prop="email" label="邮箱" />
        <el-table-column prop="role" label="角色">
          <template #default="scope">
            {{ roleMap[scope.row.role] }}
          </template>
        </el-table-column>
        <el-table-column prop="phone" label="联系电话" />
        <el-table-column prop="is_active" label="状态">
          <template #default="scope">
            <el-tag :type="scope.row.is_active ? 'success' : 'danger'">
              {{ scope.row.is_active ? '启用' : '禁用' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="300">
          <template #default="scope">
            <el-button size="small" type="primary" @click="handleEdit(scope.row)">编辑</el-button>
            <el-button size="small" @click="handleToggleActive(scope.row)">
              {{ scope.row.is_active ? '禁用' : '启用' }}
            </el-button>
            <el-button size="small" type="warning" @click="handleResetPassword(scope.row)">重置密码</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <el-dialog v-model="dialogVisible" :title="dialogType === 'add' ? '添加用户' : '编辑用户'" width="500px">
      <el-form :model="form" label-width="80px">
        <el-form-item label="用户名">
          <el-input v-model="form.username" :disabled="dialogType === 'edit'"></el-input>
        </el-form-item>
        <el-form-item label="密码" v-if="dialogType === 'add'">
          <el-input v-model="form.password" type="password"></el-input>
        </el-form-item>
        <el-form-item label="角色">
          <el-select v-model="form.role" placeholder="请选择角色">
            <el-option label="系统管理员" value="admin"></el-option>
            <el-option label="项目经理" value="manager"></el-option>
            <el-option label="外业采集人员" value="operator"></el-option>
          </el-select>
        </el-form-item>
        <el-form-item label="邮箱">
          <el-input v-model="form.email"></el-input>
        </el-form-item>
        <el-form-item label="电话">
          <el-input v-model="form.phone"></el-input>
        </el-form-item>
      </el-form>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="dialogVisible = false">取消</el-button>
          <el-button type="primary" @click="submitForm">确定</el-button>
        </span>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted, reactive } from 'vue'
import request from '../utils/request'
import { ElMessage, ElMessageBox } from 'element-plus'

const tableData = ref([])
const dialogVisible = ref(false)
const dialogType = ref('add')
const currentEditId = ref(null)

const form = reactive({
  username: '',
  password: '',
  role: 'operator',
  email: '',
  phone: ''
})

const roleMap = {
  admin: '系统管理员',
  manager: '项目经理',
  operator: '外业采集人员'
}

const fetchUsers = async () => {
  try {
    const res = await request.get('/users/')
    tableData.value = res.results || res
  } catch (error) {
    console.error(error)
  }
}

onMounted(() => {
  fetchUsers()
})

const handleAdd = () => {
  dialogType.value = 'add'
  form.username = ''
  form.password = ''
  form.role = 'operator'
  form.email = ''
  form.phone = ''
  dialogVisible.value = true
}

const handleEdit = (row) => {
  dialogType.value = 'edit'
  currentEditId.value = row.id
  form.username = row.username
  form.role = row.role
  form.email = row.email
  form.phone = row.phone
  dialogVisible.value = true
}

const submitForm = async () => {
  try {
    if (dialogType.value === 'add') {
      await request.post('/users/', form)
      ElMessage.success('添加成功')
    } else {
      const { password, username, ...updateData } = form
      await request.patch(`/users/${currentEditId.value}/`, updateData)
      ElMessage.success('修改成功')
    }
    dialogVisible.value = false
    fetchUsers()
  } catch (error) {
    console.error(error)
  }
}

const handleToggleActive = async (row) => {
  try {
    const res = await request.post(`/users/${row.id}/toggle_active/`)
    ElMessage.success(res.detail)
    fetchUsers()
  } catch (error) {
    console.error(error)
  }
}

const handleResetPassword = (row) => {
  ElMessageBox.confirm('确定要将密码重置为123456吗？', '提示', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning',
  }).then(async () => {
    try {
      const res = await request.post(`/users/${row.id}/reset_password/`)
      ElMessage.success(res.detail)
    } catch (error) {
      console.error(error)
    }
  }).catch(() => {})
}
</script>

<style scoped>
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
</style>
