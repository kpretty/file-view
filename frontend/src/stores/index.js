import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import * as api from '@/services/api'

export const useDataStore = defineStore('data', () => {
  // 状态
  const tables = ref([])
  const currentTable = ref('')
  const tableData = ref([])
  const tableColumns = ref([])
  const tableInfo = ref({})
  const loading = ref(false)
  const pagination = ref({
    current: 1,
    pageSize: 50,
    total: 0
  })

  // 计算属性
  const hasData = computed(() => tableData.value.length > 0)
  const currentTableInfo = computed(() => {
    return tables.value.find(table => table.table_name === currentTable.value) || {}
  })

  // 方法
  const loadTables = async () => {
    try {
      loading.value = true
      const response = await api.getTables()
      tables.value = response.tables || []
    } catch (error) {
      console.error('加载表列表失败:', error)
    } finally {
      loading.value = false
    }
  }

  const loadTableData = async (tableName, page = 1, pageSize = 50) => {
    if (!tableName) return
    
    try {
      loading.value = true
      const response = await api.getTableData(tableName, page, pageSize)
      
      tableData.value = response.data || []
      tableColumns.value = response.columns || []
      pagination.value = {
        current: page,
        pageSize,
        total: response.total || 0
      }
      currentTable.value = tableName
    } catch (error) {
      console.error('加载表数据失败:', error)
    } finally {
      loading.value = false
    }
  }

  const uploadFile = async (file) => {
    try {
      loading.value = true
      const response = await api.uploadFile(file)
      
      // 添加到表列表
      const newTable = {
        table_name: response.table_name,
        filename: response.filename,
        rows: response.rows,
        columns: response.columns,
        column_names: response.column_names,
        column_types: response.column_types
      }
      
      const existingIndex = tables.value.findIndex(t => t.table_name === newTable.table_name)
      if (existingIndex >= 0) {
        tables.value[existingIndex] = newTable
      } else {
        tables.value.push(newTable)
      }
      
      return response
    } catch (error) {
      console.error('文件上传失败:', error)
      throw error
    } finally {
      loading.value = false
    }
  }

  const loadFromUrl = async (url, tableName, format) => {
    try {
      loading.value = true
      const response = await api.loadFromUrl(url, tableName, format)
      
      // 添加到表列表
      const newTable = {
        table_name: response.table_name,
        filename: response.filename,
        rows: response.rows,
        columns: response.columns,
        column_names: response.column_names,
        column_types: response.column_types
      }
      
      const existingIndex = tables.value.findIndex(t => t.table_name === newTable.table_name)
      if (existingIndex >= 0) {
        tables.value[existingIndex] = newTable
      } else {
        tables.value.push(newTable)
      }
      
      return response
    } catch (error) {
      console.error('URL数据加载失败:', error)
      throw error
    } finally {
      loading.value = false
    }
  }

  const setCurrentTable = (tableName) => {
    currentTable.value = tableName
  }

  // 获取表统计信息
  const tableStats = ref({})
  const loadTableStats = async (tableName) => {
    if (!tableName) return
    
    try {
      loading.value = true
      const stats = await api.getTableStats(tableName)
      tableStats.value = stats
      return stats
    } catch (error) {
      console.error('获取表统计信息失败:', error)
      throw error
    } finally {
      loading.value = false
    }
  }
  
  // 执行SQL查询
  const queryResult = ref({ data: [], columns: [], total: 0 })
  const executeQuery = async (tableName, sql) => {
    try {
      loading.value = true
      const result = await api.queryTable({ table_name: tableName, sql })
      queryResult.value = result
      return result
    } catch (error) {
      console.error('执行查询失败:', error)
      throw error
    } finally {
      loading.value = false
    }
  }
  
  // 数据筛选
  const filteredData = ref({ data: [], columns: [], total: 0 })
  const filterData = async (tableName, filters) => {
    try {
      loading.value = true
      const result = await api.queryTable({ table_name: tableName, filters })
      filteredData.value = result
      return result
    } catch (error) {
      console.error('数据筛选失败:', error)
      throw error
    } finally {
      loading.value = false
    }
  }

  const deleteTable = async (tableName) => {
    try {
      loading.value = true
      await api.deleteTable(tableName)
      
      // 从表列表中移除
      const index = tables.value.findIndex(t => t.name === tableName)
      if (index >= 0) {
        tables.value.splice(index, 1)
      }
      
      // 如果删除的是当前表，清空当前表数据
      if (currentTable.value === tableName) {
        clearData()
      }
    } catch (error) {
      console.error('删除表失败:', error)
      throw error
    } finally {
      loading.value = false
    }
  }

  const clearData = () => {
    tableData.value = []
    tableColumns.value = []
    currentTable.value = ''
    tableStats.value = {}
    queryResult.value = { data: [], columns: [], total: 0 }
    filteredData.value = { data: [], columns: [], total: 0 }
    pagination.value = {
      current: 1,
      pageSize: 50,
      total: 0
    }
  }

  return {
    // 状态
    tables,
    currentTable,
    tableData,
    tableColumns,
    tableInfo,
    loading,
    pagination,
    tableStats,
    queryResult,
    filteredData,
    
    // 计算属性
    hasData,
    currentTableInfo,
    
    // 方法
    loadTables,
    loadTableData,
    uploadFile,
    loadFromUrl,
    setCurrentTable,
    loadTableStats,
    executeQuery,
    filterData,
    deleteTable,
    clearData
  }
})