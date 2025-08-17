<template>
  <div id="app">
    <el-container>
      <!-- 头部 -->
      <el-header class="app-header">
        <div class="header-content">
          <h1 class="app-title">
            <el-icon><Document /></el-icon>
            文件查看与分析系统
          </h1>
          <div class="header-actions">
            <!-- URL输入对话框触发按钮 -->
            <el-button type="success" :icon="Link" @click="showUrlDialog = true">
              从URL加载
            </el-button>
            
            <!-- 文件上传 -->
            <el-upload
              ref="uploadRef"
              :show-file-list="false"
              :before-upload="handleFileUpload"
              accept=".csv,.xlsx,.xls,.json,.parquet,.avro"
              action="#"
            >
              <el-button type="primary" :icon="Upload">
                上传文件
              </el-button>
            </el-upload>
          </div>
        </div>
      </el-header>

      <el-container>
        <!-- 侧边栏 -->
        <el-aside width="280px" class="app-sidebar">
          <div class="sidebar-content">
            <!-- 功能导航 -->
            <div class="nav-section">
              <h3>功能导航</h3>
              <el-menu
                :default-active="$route.path"
                router
                class="nav-menu"
              >
                <el-menu-item index="/">
                  <el-icon><Upload /></el-icon>
                  <span>文件上传</span>
                </el-menu-item>
                <el-menu-item index="/data">
                  <el-icon><Grid /></el-icon>
                  <span>数据查看</span>
                </el-menu-item>
                <el-menu-item index="/analysis">
                  <el-icon><DataAnalysis /></el-icon>
                  <span>数据分析</span>
                </el-menu-item>
                <el-menu-item index="/visualization">
                  <el-icon><PieChart /></el-icon>
                  <span>可视化分析</span>
                </el-menu-item>
              </el-menu>
            </div>
            
            <!-- 数据表列表 -->
            <div class="tables-section">
              <h3>数据表</h3>
              <el-menu
                :default-active="currentTable"
                @select="handleTableSelect"
                class="table-menu"
              >
                <el-menu-item
                  v-for="table in tables"
                  :key="table.name"
                  :index="table.name"
                >
                  <el-icon><Grid /></el-icon>
                  <div class="table-item">
                    <span class="table-name">{{ table.file_info.filename }}</span>
                    <div class="table-meta">
                      <el-tag size="small" type="info">{{ table.row_count }} 行</el-tag>
                      <el-tag size="small" :type="getSourceType(table.file_info.source)">{{ getSourceLabel(table.file_info.source) }}</el-tag>
                    </div>
                  </div>
                  <el-button
                    type="danger"
                    size="small"
                    :icon="Delete"
                    @click.stop="handleDeleteTable(table.name)"
                    class="delete-btn"
                  />
                </el-menu-item>
              </el-menu>
              
              <div v-if="tables.length === 0" class="empty-state">
                <el-icon><Document /></el-icon>
                <p>暂无数据表</p>
                <p class="empty-hint">请上传文件或从URL加载数据</p>
              </div>
            </div>
          </div>
        </el-aside>

        <!-- 主内容区 -->
        <el-main class="app-main">
          <router-view />
        </el-main>
      </el-container>
    </el-container>
    
    <!-- URL加载对话框 -->
    <el-dialog
      v-model="showUrlDialog"
      title="从URL加载数据"
      width="600px"
      :before-close="handleCloseUrlDialog"
    >
      <el-form :model="urlForm" :rules="urlRules" ref="urlFormRef" label-width="100px">
        <el-form-item label="数据URL" prop="url">
          <el-input
            v-model="urlForm.url"
            placeholder="请输入数据文件的URL地址"
            clearable
          />
        </el-form-item>
        
        <el-form-item label="表名" prop="tableName">
          <el-input
            v-model="urlForm.tableName"
            placeholder="可选：自定义表名"
            clearable
          />
        </el-form-item>
        
        <el-form-item label="文件格式" prop="format">
          <el-select v-model="urlForm.format" placeholder="自动检测" clearable>
            <el-option label="CSV" value="csv" />
            <el-option label="JSON" value="json" />
            <el-option label="Parquet" value="parquet" />
            <el-option label="Excel" value="excel" />
            <el-option label="Avro" value="avro" />
          </el-select>
        </el-form-item>
      </el-form>
      
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="handleCloseUrlDialog">取消</el-button>
          <el-button type="primary" @click="handleUrlLoad" :loading="loading">
            加载数据
          </el-button>
        </span>
      </template>
    </el-dialog>
    
    <!-- 全局加载状态 -->
    <el-loading
      v-loading="loading"
      element-loading-text="处理中..."
      element-loading-background="rgba(0, 0, 0, 0.1)"
    />
  </div>
</template>

<script>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Document, Upload, Grid, Link, Delete, DataAnalysis, PieChart } from '@element-plus/icons-vue'
import { useDataStore } from './stores/index.js'

export default {
  name: 'App',
  components: {
    Document,
    Upload,
    Grid,
    Link,
    Delete,
    DataAnalysis,
    PieChart
  },
  setup() {
    const store = useDataStore()
    const router = useRouter()
    
    // 响应式数据
    const showUrlDialog = ref(false)
    const urlFormRef = ref(null)
    const urlForm = ref({
      url: '',
      tableName: '',
      format: ''
    })
    
    // 表单验证规则
    const urlRules = {
      url: [
        { required: true, message: '请输入URL地址', trigger: 'blur' },
        { type: 'url', message: '请输入有效的URL地址', trigger: 'blur' }
      ]
    }
    
    // 计算属性
    const tables = computed(() => store.tables)
    const currentTable = computed(() => store.currentTable)
    const loading = computed(() => store.loading)
    
    // 方法
    const handleFileUpload = async (file) => {
      try {
        await store.uploadFile(file)
        ElMessage.success('文件上传成功！')
      } catch (error) {
        ElMessage.error('文件上传失败：' + error.message)
      }
      return false // 阻止默认上传行为
    }
    
    const handleUrlLoad = async () => {
      if (!urlFormRef.value) return
      
      try {
        await urlFormRef.value.validate()
        
        await store.loadFromUrl(
          urlForm.value.url,
          urlForm.value.tableName || null,
          urlForm.value.format || null
        )
        
        ElMessage.success('数据加载成功！')
        handleCloseUrlDialog()
      } catch (error) {
        if (error.message) {
          ElMessage.error('数据加载失败：' + error.message)
        }
      }
    }
    
    const handleCloseUrlDialog = () => {
      showUrlDialog.value = false
      urlForm.value = {
        url: '',
        tableName: '',
        format: ''
      }
      if (urlFormRef.value) {
        urlFormRef.value.resetFields()
      }
    }
    
    const handleTableSelect = (tableName) => {
      store.setCurrentTable(tableName)
      router.push('/data')
    }
    
    const handleDeleteTable = async (tableName) => {
      try {
        await ElMessageBox.confirm(
          `确定要删除表 "${tableName}" 吗？此操作不可恢复。`,
          '确认删除',
          {
            confirmButtonText: '删除',
            cancelButtonText: '取消',
            type: 'warning'
          }
        )
        
        await store.deleteTable(tableName)
        ElMessage.success('表删除成功！')
      } catch (error) {
        if (error !== 'cancel') {
          ElMessage.error('删除失败：' + error.message)
        }
      }
    }
    
    const getSourceType = (source) => {
      return source === 'upload' ? 'primary' : 'success'
    }
    
    const getSourceLabel = (source) => {
      return source === 'upload' ? '上传' : 'URL'
    }
    
    // 生命周期
    onMounted(() => {
      store.loadTables()
    })
    
    return {
      showUrlDialog,
      urlFormRef,
      urlForm,
      urlRules,
      tables,
      currentTable,
      loading,
      handleFileUpload,
      handleUrlLoad,
      handleCloseUrlDialog,
      handleTableSelect,
      handleDeleteTable,
      getSourceType,
      getSourceLabel
    }
  }
}
</script>

<style scoped>
#app {
  height: 100vh;
  background: #ffffff;
  font-family: 'Helvetica Neue', Helvetica, 'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', '微软雅黑', Arial, sans-serif;
}

.app-header {
  background: #ffffff;
  border-bottom: 1px solid #e4e7ed;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
}

.header-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
  height: 100%;
  padding: 0 24px;
}

.app-title {
  margin: 0;
  font-size: 24px;
  font-weight: 600;
  color: #303133;
  display: flex;
  align-items: center;
  gap: 12px;
}

.header-actions {
  display: flex;
  gap: 12px;
  align-items: center;
}

.app-sidebar {
  background: #ffffff;
  border-right: 1px solid #e4e7ed;
  box-shadow: 2px 0 4px rgba(0, 0, 0, 0.02);
}

.sidebar-content {
  padding: 20px;
  height: 100%;
  overflow-y: auto;
}

.sidebar-content h3 {
  margin: 0 0 15px 0;
  color: #303133;
  font-size: 16px;
  font-weight: 600;
}

.nav-section {
  margin-bottom: 30px;
  padding-bottom: 20px;
  border-bottom: 1px solid #e4e7ed;
}

.nav-menu {
  border: none;
}

.nav-menu .el-menu-item {
  height: 45px;
  line-height: 45px;
  margin-bottom: 5px;
  border-radius: 6px;
}

.nav-menu .el-menu-item:hover {
  background-color: #f5f7fa;
}

.nav-menu .el-menu-item.is-active {
  background-color: #409eff;
  color: white;
}

.nav-menu .el-menu-item.is-active .el-icon {
  color: white;
}

.tables-section {
  margin-top: 10px;
}

.table-menu {
  border: none;
  background: transparent;
}

.table-menu .el-menu-item {
  border-radius: 8px;
  margin-bottom: 8px;
  padding: 12px 16px;
  height: auto;
  line-height: 1.4;
  position: relative;
  background: #f8f9fa;
  border: 1px solid #e9ecef;
  transition: all 0.2s ease;
}

.table-menu .el-menu-item:hover {
  background: #e3f2fd;
  border-color: #2196f3;
  transform: translateY(-1px);
  box-shadow: 0 2px 8px rgba(33, 150, 243, 0.15);
}

.table-menu .el-menu-item.is-active {
  background: #e3f2fd;
  border-color: #2196f3;
  color: #2196f3;
}

.table-item {
  flex: 1;
  margin-left: 8px;
}

.table-name {
  display: block;
  font-weight: 500;
  color: #303133;
  margin-bottom: 4px;
  font-size: 14px;
}

.table-meta {
  display: flex;
  gap: 6px;
  flex-wrap: wrap;
}

.delete-btn {
  opacity: 0;
  transition: opacity 0.2s ease;
}

.table-menu .el-menu-item:hover .delete-btn {
  opacity: 1;
}

.empty-state {
  text-align: center;
  padding: 40px 20px;
  color: #909399;
}

.empty-state .el-icon {
  font-size: 48px;
  margin-bottom: 16px;
  color: #c0c4cc;
}

.empty-state p {
  margin: 8px 0;
  font-size: 14px;
}

.empty-hint {
  font-size: 12px;
  color: #c0c4cc;
}

.app-main {
  background: #ffffff;
  padding: 24px;
  min-height: calc(100vh - 60px);
}

/* 对话框样式 */
.dialog-footer {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
}

/* 全局按钮样式优化 */
:deep(.el-button) {
  border-radius: 8px;
  font-weight: 500;
  transition: all 0.2s ease;
}

:deep(.el-button:hover) {
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

:deep(.el-button--primary) {
  background: #2196f3;
  border-color: #2196f3;
}

:deep(.el-button--primary:hover) {
  background: #1976d2;
  border-color: #1976d2;
}

:deep(.el-button--success) {
  background: #4caf50;
  border-color: #4caf50;
}

:deep(.el-button--success:hover) {
  background: #388e3c;
  border-color: #388e3c;
}

:deep(.el-button--danger) {
  background: #f44336;
  border-color: #f44336;
}

:deep(.el-button--danger:hover) {
  background: #d32f2f;
  border-color: #d32f2f;
}

/* 标签样式优化 */
:deep(.el-tag) {
  border-radius: 6px;
  font-size: 11px;
  padding: 2px 6px;
  font-weight: 500;
}

/* 输入框样式优化 */
:deep(.el-input__wrapper) {
  border-radius: 8px;
  box-shadow: 0 0 0 1px #dcdfe6;
  transition: all 0.2s ease;
}

:deep(.el-input__wrapper:hover) {
  box-shadow: 0 0 0 1px #c0c4cc;
}

:deep(.el-input__wrapper.is-focus) {
  box-shadow: 0 0 0 1px #2196f3;
}

/* 选择器样式优化 */
:deep(.el-select .el-input__wrapper) {
  border-radius: 8px;
}

/* 对话框样式优化 */
:deep(.el-dialog) {
  border-radius: 12px;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
}

:deep(.el-dialog__header) {
  padding: 24px 24px 16px;
  border-bottom: 1px solid #e4e7ed;
}

:deep(.el-dialog__body) {
  padding: 24px;
}

:deep(.el-dialog__footer) {
  padding: 16px 24px 24px;
  border-top: 1px solid #e4e7ed;
}
</style>