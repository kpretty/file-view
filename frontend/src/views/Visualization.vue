<template>
  <div class="visualization-container">
    <el-card class="table-selector-card">
      <template #header>
        <div class="card-header">
          <el-icon class="header-icon"><PieChart /></el-icon>
          <span>可视化分析</span>
        </div>
      </template>
      
      <div class="selector-content">
        <el-select
          v-model="selectedTable"
          placeholder="请选择要可视化的表"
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
          @click="loadVisualizationData"
          :loading="loading"
        >
          <el-icon><Refresh /></el-icon>
          加载数据
        </el-button>
      </div>
    </el-card>
    
    <div v-if="selectedTable && hasData" class="visualization-content">
      <!-- 图表配置 -->
      <el-card class="chart-config-card">
        <template #header>
          <div class="card-header">
            <el-icon class="header-icon"><Setting /></el-icon>
            <span>图表配置</span>
          </div>
        </template>
        
        <el-row :gutter="20">
          <el-col :span="6">
            <el-form-item label="图表类型">
              <el-select v-model="chartConfig.type" @change="updateChart" style="width: 100%;">
                <el-option label="柱状图" value="bar" />
                <el-option label="折线图" value="line" />
                <el-option label="散点图" value="scatter" />
                <el-option label="饼图" value="pie" />
              </el-select>
            </el-form-item>
          </el-col>
          
          <el-col :span="6">
            <el-form-item label="X轴字段">
              <el-select v-model="chartConfig.xAxis" @change="updateChart" style="width: 100%;">
                <el-option
                  v-for="column in tableColumns"
                  :key="column"
                  :label="column"
                  :value="column"
                />
              </el-select>
            </el-form-item>
          </el-col>
          
          <el-col :span="6">
            <el-form-item label="Y轴字段">
              <el-select v-model="chartConfig.yAxis" @change="updateChart" style="width: 100%;">
                <el-option
                  v-for="column in numericColumns"
                  :key="column"
                  :label="column"
                  :value="column"
                />
              </el-select>
            </el-form-item>
          </el-col>
          
          <el-col :span="6">
            <el-form-item label="聚合方式">
              <el-select v-model="chartConfig.aggregation" @change="updateChart" style="width: 100%;">
                <el-option label="求和" value="sum" />
                <el-option label="平均值" value="avg" />
                <el-option label="计数" value="count" />
                <el-option label="最大值" value="max" />
                <el-option label="最小值" value="min" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>
      </el-card>
      
      <!-- 图表展示 -->
      <el-card class="chart-display-card">
        <template #header>
          <div class="chart-header">
            <div class="chart-title">
              <el-icon class="header-icon"><TrendCharts /></el-icon>
              <span>{{ chartTitle }}</span>
            </div>
            <div class="chart-actions">
              <el-button size="small" @click="downloadChart">
                <el-icon><Download /></el-icon>
                下载图表
              </el-button>
              <el-button size="small" @click="resetChart">
                <el-icon><RefreshLeft /></el-icon>
                重置
              </el-button>
            </div>
          </div>
        </template>
        
        <div class="chart-container">
          <v-chart
            ref="chartRef"
            :option="chartOption"
            :style="{ width: '100%', height: '500px' }"
            @click="handleChartClick"
          />
        </div>
      </el-card>
      
      <!-- 拖拽配置区域 -->
      <el-card class="drag-config-card">
        <template #header>
          <div class="card-header">
            <el-icon class="header-icon"><Rank /></el-icon>
            <span>拖拽配置</span>
          </div>
        </template>
        
        <el-row :gutter="20">
          <el-col :span="8">
            <div class="drag-area">
              <h4>可用字段</h4>
              <div class="field-list">
                <div
                  v-for="column in tableColumns"
                  :key="column"
                  class="field-item"
                  draggable="true"
                  @dragstart="handleDragStart($event, column)"
                >
                  <el-tag :type="isNumericColumn(column) ? 'success' : 'info'" size="small">
                    {{ column }}
                  </el-tag>
                </div>
              </div>
            </div>
          </el-col>
          
          <el-col :span="8">
            <div class="drop-area" @drop="handleDrop($event, 'x')" @dragover.prevent>
              <h4>X轴 (拖拽字段到此处)</h4>
              <div class="drop-zone">
                <el-tag v-if="chartConfig.xAxis" type="primary" closable @close="removeAxis('x')">
                  {{ chartConfig.xAxis }}
                </el-tag>
                <div v-else class="drop-placeholder">拖拽字段到此处设置X轴</div>
              </div>
            </div>
          </el-col>
          
          <el-col :span="8">
            <div class="drop-area" @drop="handleDrop($event, 'y')" @dragover.prevent>
              <h4>Y轴 (拖拽字段到此处)</h4>
              <div class="drop-zone">
                <el-tag v-if="chartConfig.yAxis" type="success" closable @close="removeAxis('y')">
                  {{ chartConfig.yAxis }}
                </el-tag>
                <div v-else class="drop-placeholder">拖拽字段到此处设置Y轴</div>
              </div>
            </div>
          </el-col>
        </el-row>
      </el-card>
    </div>
    
    <el-empty v-else-if="!loading" description="请选择表并加载数据开始可视化分析" />
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import { ElMessage } from 'element-plus'
import { PieChart, Refresh, Setting, TrendCharts, Download, RefreshLeft, Rank } from '@element-plus/icons-vue'
import { useDataStore } from '@/stores'

const dataStore = useDataStore()

const selectedTable = ref('')
const chartRef = ref()
const draggedField = ref('')

const chartConfig = ref({
  type: 'bar',
  xAxis: '',
  yAxis: '',
  aggregation: 'sum'
})

const loading = computed(() => dataStore.loading)
const tables = computed(() => dataStore.tables.map(t => t.table_name))
const tableData = computed(() => dataStore.tableData)
const tableColumns = computed(() => dataStore.tableColumns)
const hasData = computed(() => dataStore.hasData)

// 数值列
const numericColumns = computed(() => {
  if (!tableData.value.length) return []
  return tableColumns.value.filter(column => {
    const sampleValue = tableData.value[0][column]
    return typeof sampleValue === 'number'
  })
})

// 图表标题
const chartTitle = computed(() => {
  const { type, xAxis, yAxis, aggregation } = chartConfig.value
  if (!xAxis || !yAxis) return '请配置图表参数'
  
  const typeNames = {
    bar: '柱状图',
    line: '折线图',
    scatter: '散点图',
    pie: '饼图'
  }
  
  const aggNames = {
    sum: '求和',
    avg: '平均值',
    count: '计数',
    max: '最大值',
    min: '最小值'
  }
  
  return `${typeNames[type]} - ${xAxis} vs ${yAxis} (${aggNames[aggregation]})`
})

// 图表配置
const chartOption = computed(() => {
  if (!chartConfig.value.xAxis || !chartConfig.value.yAxis || !tableData.value.length) {
    return {
      title: {
        text: '请配置图表参数',
        left: 'center',
        top: 'center'
      }
    }
  }
  
  const processedData = processChartData()
  
  const baseOption = {
    title: {
      text: chartTitle.value,
      left: 'center'
    },
    tooltip: {
      trigger: 'item',
      formatter: function(params) {
        return `${params.name}: ${params.value}`
      }
    },
    legend: {
      top: 'bottom'
    }
  }
  
  switch (chartConfig.value.type) {
    case 'bar':
      return {
        ...baseOption,
        xAxis: {
          type: 'category',
          data: processedData.map(item => item.name)
        },
        yAxis: {
          type: 'value'
        },
        series: [{
          type: 'bar',
          data: processedData.map(item => item.value),
          itemStyle: {
            color: '#409eff'
          }
        }]
      }
      
    case 'line':
      return {
        ...baseOption,
        xAxis: {
          type: 'category',
          data: processedData.map(item => item.name)
        },
        yAxis: {
          type: 'value'
        },
        series: [{
          type: 'line',
          data: processedData.map(item => item.value),
          smooth: true,
          lineStyle: {
            color: '#67c23a'
          }
        }]
      }
      
    case 'scatter':
      return {
        ...baseOption,
        xAxis: {
          type: 'value',
          name: chartConfig.value.xAxis
        },
        yAxis: {
          type: 'value',
          name: chartConfig.value.yAxis
        },
        series: [{
          type: 'scatter',
          data: tableData.value.map(row => [row[chartConfig.value.xAxis], row[chartConfig.value.yAxis]]),
          itemStyle: {
            color: '#e6a23c'
          }
        }]
      }
      
    case 'pie':
      return {
        ...baseOption,
        series: [{
          type: 'pie',
          radius: '60%',
          data: processedData,
          emphasis: {
            itemStyle: {
              shadowBlur: 10,
              shadowOffsetX: 0,
              shadowColor: 'rgba(0, 0, 0, 0.5)'
            }
          }
        }]
      }
      
    default:
      return baseOption
  }
})

// 监听当前表变化
watch(() => dataStore.currentTable, (newTable) => {
  if (newTable && newTable !== selectedTable.value) {
    selectedTable.value = newTable
    loadVisualizationData()
  }
})

// 表选择变化
const handleTableChange = (tableName) => {
  dataStore.setCurrentTable(tableName)
  loadVisualizationData()
}

// 加载可视化数据
const loadVisualizationData = async () => {
  if (!selectedTable.value) return
  
  try {
    await dataStore.loadTableData(selectedTable.value, 1, 1000)
    
    // 自动设置默认的X轴和Y轴
    if (tableColumns.value.length > 0 && !chartConfig.value.xAxis) {
      chartConfig.value.xAxis = tableColumns.value[0]
    }
    
    if (numericColumns.value.length > 0 && !chartConfig.value.yAxis) {
      chartConfig.value.yAxis = numericColumns.value[0]
    }
    
    updateChart()
  } catch (error) {
    console.error('加载可视化数据失败:', error)
  }
}

// 处理图表数据
const processChartData = () => {
  const { xAxis, yAxis, aggregation } = chartConfig.value
  const data = tableData.value
  
  if (!data.length) return []
  
  // 按X轴字段分组
  const grouped = data.reduce((acc, row) => {
    const key = String(row[xAxis])
    if (!acc[key]) {
      acc[key] = []
    }
    acc[key].push(row[yAxis])
    return acc
  }, {})
  
  // 根据聚合方式计算值
  return Object.entries(grouped).map(([name, values]) => {
    let value
    const numericValues = values.filter(v => typeof v === 'number')
    
    switch (aggregation) {
      case 'sum':
        value = numericValues.reduce((sum, v) => sum + v, 0)
        break
      case 'avg':
        value = numericValues.length > 0 ? numericValues.reduce((sum, v) => sum + v, 0) / numericValues.length : 0
        break
      case 'count':
        value = values.length
        break
      case 'max':
        value = numericValues.length > 0 ? Math.max(...numericValues) : 0
        break
      case 'min':
        value = numericValues.length > 0 ? Math.min(...numericValues) : 0
        break
      default:
        value = 0
    }
    
    return { name, value: Math.round(value * 100) / 100 }
  })
}

// 更新图表
const updateChart = () => {
  // 图表会自动响应chartOption的变化
}

// 判断是否为数值列
const isNumericColumn = (column) => {
  return numericColumns.value.includes(column)
}

// 拖拽开始
const handleDragStart = (event, field) => {
  draggedField.value = field
  event.dataTransfer.setData('text/plain', field)
}

// 拖拽放置
const handleDrop = (event, axis) => {
  event.preventDefault()
  const field = event.dataTransfer.getData('text/plain')
  
  if (axis === 'x') {
    chartConfig.value.xAxis = field
  } else if (axis === 'y') {
    if (isNumericColumn(field)) {
      chartConfig.value.yAxis = field
    } else {
      ElMessage.warning('Y轴只能选择数值类型的字段')
      return
    }
  }
  
  updateChart()
}

// 移除轴配置
const removeAxis = (axis) => {
  if (axis === 'x') {
    chartConfig.value.xAxis = ''
  } else if (axis === 'y') {
    chartConfig.value.yAxis = ''
  }
  updateChart()
}

// 图表点击事件
const handleChartClick = (params) => {
  console.log('图表点击:', params)
}

// 下载图表
const downloadChart = () => {
  if (chartRef.value) {
    const url = chartRef.value.getDataURL({
      type: 'png',
      pixelRatio: 2,
      backgroundColor: '#fff'
    })
    
    const link = document.createElement('a')
    link.download = `${chartTitle.value}.png`
    link.href = url
    link.click()
  }
}

// 重置图表
const resetChart = () => {
  chartConfig.value = {
    type: 'bar',
    xAxis: '',
    yAxis: '',
    aggregation: 'sum'
  }
}

// 组件挂载时加载表列表
onMounted(() => {
  dataStore.loadTables()
  
  // 如果有当前表，自动选择并加载
  if (dataStore.currentTable) {
    selectedTable.value = dataStore.currentTable
    loadVisualizationData()
  }
})
</script>

<style scoped>
.visualization-container {
  max-width: 1400px;
  margin: 0 auto;
}

.table-selector-card,
.chart-config-card,
.chart-display-card,
.drag-config-card {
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

.chart-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.chart-title {
  display: flex;
  align-items: center;
  gap: 8px;
}

.chart-container {
  margin-top: 16px;
}

.drag-area, .drop-area {
  border: 2px dashed #dcdfe6;
  border-radius: 8px;
  padding: 16px;
  min-height: 200px;
}

.drag-area h4, .drop-area h4 {
  margin: 0 0 12px 0;
  color: #606266;
  font-size: 14px;
}

.field-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.field-item {
  cursor: move;
  transition: transform 0.2s;
}

.field-item:hover {
  transform: translateX(4px);
}

.drop-zone {
  min-height: 120px;
  display: flex;
  align-items: center;
  justify-content: center;
  border: 2px dashed #e4e7ed;
  border-radius: 6px;
  background: #fafafa;
}

.drop-placeholder {
  color: #909399;
  font-size: 14px;
  text-align: center;
}

.drop-area:hover {
  border-color: #409eff;
  background: #f0f9ff;
}
</style>