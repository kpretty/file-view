<template>
  <div class="data-analysis-container">
    <el-card class="table-selector-card">
      <template #header>
        <div class="card-header">
          <el-icon class="header-icon"><DataAnalysis /></el-icon>
          <span>数据分析</span>
        </div>
      </template>
      
      <div class="selector-content">
        <el-select
          v-model="selectedTable"
          placeholder="请选择要分析的表"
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
          @click="analyzeData"
          :loading="loading"
        >
          <el-icon><Refresh /></el-icon>
          开始分析
        </el-button>
      </div>
    </el-card>
    
    <div v-if="selectedTable" class="analysis-content">
      <!-- 基本统计信息 -->
      <el-card class="stats-card">
        <template #header>
          <div class="card-header">
            <el-icon class="header-icon"><DataBoard /></el-icon>
            <span>基本统计信息</span>
          </div>
        </template>
        
        <el-row :gutter="20">
          <el-col :span="6">
            <div class="stat-item">
              <div class="stat-value">{{ basicStats.totalRows }}</div>
              <div class="stat-label">总行数</div>
            </div>
          </el-col>
          <el-col :span="6">
            <div class="stat-item">
              <div class="stat-value">{{ basicStats.totalColumns }}</div>
              <div class="stat-label">总列数</div>
            </div>
          </el-col>
          <el-col :span="6">
            <div class="stat-item">
              <div class="stat-value">{{ basicStats.numericColumns }}</div>
              <div class="stat-label">数值列</div>
            </div>
          </el-col>
          <el-col :span="6">
            <div class="stat-item">
              <div class="stat-value">{{ basicStats.textColumns }}</div>
              <div class="stat-label">文本列</div>
            </div>
          </el-col>
        </el-row>
      </el-card>
      
      <!-- 列信息分析 -->
      <el-card class="columns-card">
        <template #header>
          <div class="card-header">
            <el-icon class="header-icon"><Grid /></el-icon>
            <span>列信息分析</span>
          </div>
        </template>
        
        <el-table :data="columnStats" style="width: 100%" border>
          <el-table-column prop="column" label="列名" min-width="150" />
          <el-table-column prop="type" label="数据类型" width="120">
            <template #default="{ row }">
              <el-tag :type="getTypeTagType(row.type)" size="small">
                {{ row.type }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="nullCount" label="空值数量" width="100" align="center" />
          <el-table-column prop="uniqueCount" label="唯一值" width="100" align="center" />
          <el-table-column prop="min" label="最小值" width="120" align="center">
            <template #default="{ row }">
              {{ formatValue(row.min) }}
            </template>
          </el-table-column>
          <el-table-column prop="max" label="最大值" width="120" align="center">
            <template #default="{ row }">
              {{ formatValue(row.max) }}
            </template>
          </el-table-column>
          <el-table-column prop="mean" label="平均值" width="120" align="center">
            <template #default="{ row }">
              {{ formatValue(row.mean) }}
            </template>
          </el-table-column>
        </el-table>
      </el-card>
      
      <!-- 数据筛选 -->
      <el-card class="filter-card">
        <template #header>
          <div class="card-header">
            <el-icon class="header-icon"><Filter /></el-icon>
            <span>数据筛选</span>
          </div>
        </template>
        
        <div class="filter-content">
          <el-form :model="filterForm" inline>
            <el-form-item label="选择列">
              <el-select v-model="filterForm.column" placeholder="请选择列" style="width: 200px;">
                <el-option
                  v-for="column in tableColumns"
                  :key="column"
                  :label="column"
                  :value="column"
                />
              </el-select>
            </el-form-item>
            
            <el-form-item label="条件">
              <el-select v-model="filterForm.operator" placeholder="选择条件" style="width: 120px;">
                <el-option label="等于" value="=" />
                <el-option label="不等于" value="!=" />
                <el-option label="大于" value=">" />
                <el-option label="小于" value="<" />
                <el-option label="包含" value="LIKE" />
              </el-select>
            </el-form-item>
            
            <el-form-item label="值">
              <el-input v-model="filterForm.value" placeholder="输入筛选值" style="width: 200px;" />
            </el-form-item>
            
            <el-form-item>
              <el-button type="primary" @click="applyFilter" :loading="loading">
                应用筛选
              </el-button>
              <el-button @click="clearFilter">
                清除筛选
              </el-button>
            </el-form-item>
          </el-form>
        </div>
      </el-card>
      
      <!-- 筛选结果 -->
      <el-card v-if="filteredData.length > 0" class="filtered-data-card">
        <template #header>
          <div class="card-header">
            <el-icon class="header-icon"><Document /></el-icon>
            <span>筛选结果 ({{ filteredData.length }} 条记录)</span>
          </div>
        </template>
        
        <el-table :data="filteredData.slice(0, 100)" style="width: 100%" border stripe max-height="400">
          <el-table-column
            v-for="column in tableColumns"
            :key="column"
            :prop="column"
            :label="column"
            :min-width="120"
            show-overflow-tooltip
          >
            <template #default="{ row }">
              {{ formatValue(row[column]) }}
            </template>
          </el-table-column>
        </el-table>
        
        <div v-if="filteredData.length > 100" class="result-note">
          <el-alert
            title="显示前100条记录"
            :description="`共筛选出 ${filteredData.length} 条记录，当前仅显示前100条`"
            type="info"
            show-icon
            :closable="false"
          />
        </div>
      </el-card>
    </div>
    
    <el-empty v-else description="请选择表开始数据分析" />
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import { ElMessage } from 'element-plus'
import { DataAnalysis, Refresh, DataBoard, Grid, Filter, Document } from '@element-plus/icons-vue'
import { useDataStore } from '@/stores'
import * as api from '@/services/api'

const dataStore = useDataStore()

const selectedTable = ref('')
const loading = ref(false)
const basicStats = ref({
  totalRows: 0,
  totalColumns: 0,
  numericColumns: 0,
  textColumns: 0
})
const columnStats = ref([])
const filteredData = ref([])
const filterForm = ref({
  column: '',
  operator: '=',
  value: ''
})

const tables = computed(() => dataStore.tables.map(t => t.table_name))
const tableColumns = computed(() => dataStore.tableColumns)

// 监听当前表变化
watch(() => dataStore.currentTable, (newTable) => {
  if (newTable && newTable !== selectedTable.value) {
    selectedTable.value = newTable
    analyzeData()
  }
})

// 表选择变化
const handleTableChange = (tableName) => {
  dataStore.setCurrentTable(tableName)
  analyzeData()
}

// 分析数据
const analyzeData = async () => {
  if (!selectedTable.value) return
  
  try {
    loading.value = true
    
    // 加载表数据用于分析
    await dataStore.loadTableData(selectedTable.value, 1, 1000)
    
    // 计算基本统计信息
    calculateBasicStats()
    
    // 计算列统计信息
    calculateColumnStats()
    
    ElMessage.success('数据分析完成')
  } catch (error) {
    console.error('数据分析失败:', error)
    ElMessage.error('数据分析失败')
  } finally {
    loading.value = false
  }
}

// 计算基本统计信息
const calculateBasicStats = () => {
  const data = dataStore.tableData
  const columns = dataStore.tableColumns
  
  if (!data.length || !columns.length) return
  
  let numericCount = 0
  let textCount = 0
  
  columns.forEach(column => {
    const sampleValue = data[0][column]
    if (typeof sampleValue === 'number') {
      numericCount++
    } else {
      textCount++
    }
  })
  
  basicStats.value = {
    totalRows: data.length,
    totalColumns: columns.length,
    numericColumns: numericCount,
    textColumns: textCount
  }
}

// 计算列统计信息
const calculateColumnStats = () => {
  const data = dataStore.tableData
  const columns = dataStore.tableColumns
  
  if (!data.length || !columns.length) return
  
  columnStats.value = columns.map(column => {
    const values = data.map(row => row[column]).filter(val => val !== null && val !== undefined)
    const nullCount = data.length - values.length
    const uniqueValues = [...new Set(values)]
    
    let min = null, max = null, mean = null
    
    if (values.length > 0) {
      const numericValues = values.filter(val => typeof val === 'number')
      
      if (numericValues.length > 0) {
        min = Math.min(...numericValues)
        max = Math.max(...numericValues)
        mean = numericValues.reduce((sum, val) => sum + val, 0) / numericValues.length
      } else {
        // 对于文本类型，显示最短和最长的值
        const sortedValues = values.sort((a, b) => String(a).length - String(b).length)
        min = sortedValues[0]
        max = sortedValues[sortedValues.length - 1]
      }
    }
    
    return {
      column,
      type: typeof data[0][column] === 'number' ? 'number' : 'string',
      nullCount,
      uniqueCount: uniqueValues.length,
      min,
      max,
      mean: typeof mean === 'number' ? Math.round(mean * 100) / 100 : null
    }
  })
}

// 应用筛选
const applyFilter = () => {
  if (!filterForm.value.column || !filterForm.value.value) {
    ElMessage.warning('请选择列和输入筛选值')
    return
  }
  
  const data = dataStore.tableData
  const { column, operator, value } = filterForm.value
  
  filteredData.value = data.filter(row => {
    const cellValue = row[column]
    
    switch (operator) {
      case '=':
        return String(cellValue) === String(value)
      case '!=':
        return String(cellValue) !== String(value)
      case '>':
        return Number(cellValue) > Number(value)
      case '<':
        return Number(cellValue) < Number(value)
      case 'LIKE':
        return String(cellValue).toLowerCase().includes(String(value).toLowerCase())
      default:
        return false
    }
  })
  
  ElMessage.success(`筛选完成，找到 ${filteredData.value.length} 条记录`)
}

// 清除筛选
const clearFilter = () => {
  filterForm.value = {
    column: '',
    operator: '=',
    value: ''
  }
  filteredData.value = []
}

// 获取类型标签样式
const getTypeTagType = (type) => {
  return type === 'number' ? 'success' : 'info'
}

// 格式化值
const formatValue = (value) => {
  if (value === null || value === undefined) {
    return 'NULL'
  }
  if (typeof value === 'number') {
    return value.toLocaleString()
  }
  return String(value)
}

// 组件挂载时加载表列表
onMounted(() => {
  dataStore.loadTables()
  
  // 如果有当前表，自动选择并分析
  if (dataStore.currentTable) {
    selectedTable.value = dataStore.currentTable
    analyzeData()
  }
})
</script>

<style scoped>
.data-analysis-container {
  max-width: 1400px;
  margin: 0 auto;
}

.table-selector-card,
.stats-card,
.columns-card,
.filter-card,
.filtered-data-card {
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

.stat-item {
  text-align: center;
  padding: 20px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-radius: 8px;
  color: white;
}

.stat-value {
  font-size: 32px;
  font-weight: bold;
  margin-bottom: 8px;
}

.stat-label {
  font-size: 14px;
  opacity: 0.9;
}

.filter-content {
  background: #f8f9fa;
  padding: 20px;
  border-radius: 8px;
}

.result-note {
  margin-top: 16px;
}

:deep(.el-table .el-table__header-wrapper th) {
  background-color: #f5f7fa;
  color: #606266;
  font-weight: 600;
}
</style>