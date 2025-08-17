import axios from 'axios'

const API_BASE_URL = 'http://localhost:8000/api'

const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 30000,
})

export const uploadFile = async (file) => {
  const formData = new FormData()
  formData.append('file', file)
  
  const response = await api.post('/upload', formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
  })
  
  return response.data
}

export const loadFromUrl = async (url, tableName = null, format = null) => {
  const response = await api.post('/load-url', {
    url,
    table_name: tableName,
    format
  })
  return response.data
}

export const getTables = async () => {
  const response = await api.get('/tables')
  return response.data
}

export const getTableData = async (tableName, page = 1, pageSize = 100, orderBy = null, orderDesc = false) => {
  const response = await api.get(`/tables/${tableName}/data`, {
    params: { 
      page, 
      page_size: pageSize,
      order_by: orderBy,
      order_desc: orderDesc
    }
  })
  return response.data
}

export const getTableStats = async (tableName) => {
  const response = await api.get(`/tables/${tableName}/stats`)
  return response.data
}

export const queryTable = async (request) => {
  const response = await api.post('/tables/query', request)
  return response.data
}

export const deleteTable = async (tableName) => {
  const response = await api.delete(`/tables/${tableName}`)
  return response.data
}

export const healthCheck = async () => {
  const response = await api.get('/health')
  return response.data
}