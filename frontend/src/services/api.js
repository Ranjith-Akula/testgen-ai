import axios from 'axios'

const API_BASE = '/api'

const api = axios.create({
  baseURL: API_BASE,
  headers: {
    'Content-Type': 'application/json'
  }
})

// Document endpoints
export const uploadDocument = async (file) => {
  const formData = new FormData()
  formData.append('file', file)

  const response = await api.post('/documents/upload', formData, {
    headers: { 'Content-Type': 'multipart/form-data' }
  })
  return response.data
}

export const listDocuments = async () => {
  const response = await api.get('/documents/list')
  return response.data
}

export const deleteDocument = async (filename) => {
  const response = await api.delete(`/documents/delete/${filename}`)
  return response.data
}

export const searchDocuments = async (query, nResults = 5) => {
  const response = await api.get('/documents/search', {
    params: { query, n_results: nResults }
  })
  return response.data
}

// Chat endpoints
export const chat = async ({ message, history = [], provider, useRag = true }) => {
  const response = await api.post('/chat/chat', {
    message,
    history,
    provider,
    use_rag: useRag,
    temperature: 0.7
  })
  return response.data
}

export const generateTestCases = async ({
  query,
  num_questions = 5,
  difficulty = 'medium',
  question_type = 'multiple_choice',
  provider
}) => {
  const response = await api.post('/chat/generate-test-cases', {
    query,
    num_questions,
    difficulty,
    question_type,
    provider
  })
  return response.data
}

// Export endpoints
export const exportTestCases = async (testCases, format = 'json') => {
  const response = await api.post('/export/export', {
    test_cases: testCases,
    format
  }, {
    responseType: 'blob'
  })
  return response.data
}

export const previewExport = async (testCases) => {
  const response = await api.post('/export/preview', {
    test_cases: testCases,
    format: 'json'
  })
  return response.data
}

// Provider endpoints
export const getProviders = async () => {
  const response = await api.get('/chat/providers')
  return response.data
}

// Health check
export const healthCheck = async () => {
  const response = await api.get('/health')
  return response.data
}

export default {
  uploadDocument,
  listDocuments,
  deleteDocument,
  searchDocuments,
  chat,
  generateTestCases,
  exportTestCases,
  previewExport,
  getProviders,
  healthCheck
}
