<template>
  <div class="data-view-container">
    <el-card class="table-selector-card">
      <template #header>
        <div class="card-header">
          <el-icon class="header-icon"><Grid /></el-icon>
          <span>数据查看</span>
        </div>
      </template>
      
      <div class="selector-content">
        <el-select
          v-model="selectedTable"
          placeholder="请选择要查看的表"
          @change="handleTableChange"
          style="width: 300px; margin-right: 20px;"
        >
          <el-option
            v-for="table in tables"
            :key="table"
            :label="table"
            :value="table"
          />
        </el-select>
        
        <el-button 
          type="primary" 
          :disabled="!selectedTable"
          @click="loadData"
          :loading="loading"
        >
          <el-icon><Refresh /></el-icon>
          刷新数据
        </el-button>
      </div>
    </el-card>
    
    <el-card v-if="hasData" class="data-table-card">
      <template #header>
        <div class="table-header">
          <div class="table-info">
            <span class="table-name">{{ selectedTable }}</span>
            <el-tag type="info" size="small">
              共 {{ pagination.total }} 行，{{ tableColumns.length }} 列
            </el-tag>
          </div>
          
          <div class="table-actions">
            <el-button size="small" @click="exportData">
              <el-icon><Download /></el-icon>
              导出数据
            </el-button>
          </div>
        </div>
      </template>
      
      <div class="table-content">
        <el-table
          :data="tableData"
          style="width: 100%"
          height="500"
          border
          stripe
          v-loading="loading"
        >
          <el-table-column
            v-for="column in tableColumns"
            :key="column"
            :prop="column"
            :label="column"
            :min-width="120"
            show-overflow-tooltip
          >
            <template #default="{ row }">
              <span :class="getColumnClass(row[column])">
                {{ formatCellValue(row[column]) }}
              </span>
            </template>
          </el-table-column>
        </el-table>
        
        <div class="pagination-container">
          <el-pagination
            v-model:current-page="pagination.current"
            v-model:page-size="pagination.pageSize"
            :page-sizes="[20, 50, 100, 200]"
            :total="pagination.total"
            layout="total, sizes, prev, pager, next, jumper"
            @size-change="handleSizeChange"
            @current-change="handleCurrentChange"
          />
        </div>
      </div>
    </el-card>
    
    <el-empty v-else-if="!loading" description="请选择表并加载数据" />
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import { ElMessage } from 'element-plus'
import { Grid, Refresh, Download } from '@element-plus/icons-vue'
import { useDataStore } from '@/stores'

const dataStore = useDataStore()

const selectedTable = ref('')

const loading = computed(() => dataStore.loading)
const tables = computed(() => dataStore.tables.map(t => t.table_name))
const tableData = computed(() => dataStore.tableData)
const tableColumns = computed(() => dataStore.tableColumns)
const pagination = computed(() => dataStore.pagination)
const hasData = computed(() => dataStore.hasData)

// 监听当前表变化
watch(() => dataStore.currentTable, (newTable) => {
  if (newTable && newTable !== selectedTable.value) {
    selectedTable.value = newTable
  }
})

// 表选择变化
const handleTableChange = (tableName) => {
  dataStore.setCurrentTable(tableName)
  loadData()
}

// 加载数据
const loadData = () => {
  if (!selectedTable.value) {
    ElMessage.warning('请先选择表')
    return
  }
  dataStore.loadTableData(selectedTable.value, pagination.value.current, pagination.value.pageSize)
}

// 分页大小变化
const handleSizeChange = (size) => {
  dataStore.loadTableData(selectedTable.value, 1, size)
}

// 当前页变化
const handleCurrentChange = (page) => {
  dataStore.loadTableData(selectedTable.value, page, pagination.value.pageSize)
}

// 格式化单元格值
const formatCellValue = (value) => {
  if (value === null || value === undefined) {
    return 'NULL'
  }
  if (typeof value === 'number') {
    return value.toLocaleString()
  }
  return String(value)
}

// 获取列样式类
const getColumnClass = (value) => {
  if (value === null || value === undefined) {
    return 'null-value'
  }
  if (typeof value === 'number') {
    return 'number-value'
  }
  return 'text-value'
}

// 导出数据
const exportData = () => {
  ElMessage.info('导出功能开发中...')
}

// 组件挂载时加载表列表
onMounted(() => {
  dataStore.loadTables()
  
  // 如果有当前表，自动选择并加载
  if (dataStore.currentTable) {
    selectedTable.value = dataStore.currentTable
    loadData()
  }
})
</script>

<style scoped>
.data-view-container {
  max-width: 1400px;
  margin: 0 auto;
}

.table-selector-card {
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

.selector-content {
  display: flex;
  align-items: center;
}

.table-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.table-info {
  display: flex;
  align-items: center;
  gap: 12px;
}

.table-name {
  font-size: 16px;
  font-weight: 600;
  color: #303133;
}

.table-content {
  margin-top: 16px;
}

.pagination-container {
  margin-top: 20px;
  display: flex;
  justify-content: center;
}

.null-value {
  color: #909399;
  font-style: italic;
}

.number-value {
  color: #67c23a;
  font-weight: 500;
}

.text-value {
  color: #303133;
}

:deep(.el-table .el-table__cell) {
  padding: 8px 0;
}

:deep(.el-table .el-table__header-wrapper th) {
  background-color: #f5f7fa;
  color: #606266;
  font-weight: 600;
}
</style>