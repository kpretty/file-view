<template>
  <div class="file-upload-container">
    <el-card class="upload-card">
      <template #header>
        <div class="card-header">
          <el-icon class="header-icon"><Upload /></el-icon>
          <span>文件上传</span>
        </div>
      </template>
      
      <div class="upload-content">
        <el-upload
          ref="uploadRef"
          class="upload-dragger"
          drag
          :auto-upload="false"
          :on-change="handleFileChange"
          :before-upload="beforeUpload"
          accept=".csv,.xlsx,.xls,.json"
          :limit="1"
        >
          <el-icon class="el-icon--upload"><upload-filled /></el-icon>
          <div class="el-upload__text">
            将文件拖到此处，或<em>点击上传</em>
          </div>
          <template #tip>
            <div class="el-upload__tip">
              支持 CSV、Excel (.xlsx/.xls)、JSON 格式文件，文件大小不超过 50MB
            </div>
          </template>
        </el-upload>
        
        <div v-if="selectedFile" class="file-info">
          <el-descriptions title="文件信息" :column="2" border>
            <el-descriptions-item label="文件名">
              {{ selectedFile.name }}
            </el-descriptions-item>
            <el-descriptions-item label="文件大小">
              {{ formatFileSize(selectedFile.size) }}
            </el-descriptions-item>
            <el-descriptions-item label="文件类型">
              {{ selectedFile.type || '未知' }}
            </el-descriptions-item>
            <el-descriptions-item label="最后修改">
              {{ formatDate(selectedFile.lastModified) }}
            </el-descriptions-item>
          </el-descriptions>
          
          <div class="upload-actions">
            <el-button 
              type="primary" 
              size="large"
              :loading="loading"
              @click="handleUpload"
            >
              <el-icon><Upload /></el-icon>
              {{ loading ? '上传中...' : '开始上传' }}
            </el-button>
            <el-button size="large" @click="clearFile">
              <el-icon><Delete /></el-icon>
              清除文件
            </el-button>
          </div>
        </div>
      </div>
    </el-card>
    
    <!-- 已上传文件列表 -->
    <el-card v-if="tables.length > 0" class="tables-card">
      <template #header>
        <div class="card-header">
          <el-icon class="header-icon"><Grid /></el-icon>
          <span>已上传文件</span>
        </div>
      </template>
      
      <el-table :data="tables" style="width: 100%">
        <el-table-column prop="filename" label="文件名" min-width="200" />
        <el-table-column prop="table_name" label="表名" min-width="150" />
        <el-table-column prop="rows" label="行数" width="100" align="center" />
        <el-table-column prop="columns" label="列数" width="100" align="center" />
        <el-table-column label="操作" width="200" align="center">
          <template #default="{ row }">
            <el-button 
              type="primary" 
              size="small" 
              @click="viewData(row.table_name)"
            >
              查看数据
            </el-button>
            <el-button 
              type="success" 
              size="small" 
              @click="analyzeData(row.table_name)"
            >
              分析数据
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Upload, UploadFilled, Delete, Grid } from '@element-plus/icons-vue'
import { useDataStore } from '@/stores'

const router = useRouter()
const dataStore = useDataStore()

const uploadRef = ref()
const selectedFile = ref(null)

const loading = computed(() => dataStore.loading)
const tables = computed(() => dataStore.tables)

// 文件选择处理
const handleFileChange = (file) => {
  selectedFile.value = file.raw
}

// 上传前验证
const beforeUpload = (file) => {
  const isValidType = ['text/csv', 'application/vnd.ms-excel', 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet', 'application/json'].includes(file.type) ||
    file.name.endsWith('.csv') || file.name.endsWith('.xlsx') || file.name.endsWith('.xls') || file.name.endsWith('.json')
  
  if (!isValidType) {
    ElMessage.error('只支持 CSV、Excel、JSON 格式文件！')
    return false
  }
  
  const isLt50M = file.size / 1024 / 1024 < 50
  if (!isLt50M) {
    ElMessage.error('文件大小不能超过 50MB！')
    return false
  }
  
  return false // 阻止自动上传
}

// 上传文件
const handleUpload = async () => {
  if (!selectedFile.value) {
    ElMessage.warning('请先选择文件')
    return
  }
  
  try {
    const result = await dataStore.uploadFile(selectedFile.value)
    ElMessage.success(`文件上传成功！共 ${result.rows} 行，${result.columns} 列`)
    clearFile()
  } catch (error) {
    console.error('上传失败:', error)
  }
}

// 清除文件
const clearFile = () => {
  selectedFile.value = null
  uploadRef.value?.clearFiles()
}

// 查看数据
const viewData = (tableName) => {
  dataStore.setCurrentTable(tableName)
  router.push('/data')
}

// 分析数据
const analyzeData = (tableName) => {
  dataStore.setCurrentTable(tableName)
  router.push('/analysis')
}

// 格式化文件大小
const formatFileSize = (bytes) => {
  if (bytes === 0) return '0 Bytes'
  const k = 1024
  const sizes = ['Bytes', 'KB', 'MB', 'GB']
  const i = Math.floor(Math.log(bytes) / Math.log(k))
  return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i]
}

// 格式化日期
const formatDate = (timestamp) => {
  return new Date(timestamp).toLocaleString('zh-CN')
}

// 组件挂载时加载表列表
onMounted(() => {
  dataStore.loadTables()
})
</script>

<style scoped>
.file-upload-container {
  max-width: 1200px;
  margin: 0 auto;
}

.upload-card, .tables-card {
  margin-bottom: 20px;
}

.card-header {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 16px;
  font-weight: 600;
}

.header-icon {
  font-size: 18px;
  color: #409eff;
}

.upload-content {
  text-align: center;
}

.upload-dragger {
  margin-bottom: 20px;
}

.file-info {
  margin-top: 20px;
  text-align: left;
}

.upload-actions {
  margin-top: 20px;
  text-align: center;
  display: flex;
  gap: 12px;
  justify-content: center;
}

.el-upload__tip {
  color: #606266;
  font-size: 12px;
  margin-top: 8px;
}
</style>