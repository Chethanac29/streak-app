import axios from 'axios'

// Dynamically set API URL based on hostname
// This allows the app to work from both localhost and mobile devices
const getAPIBaseURL = () => {
  const hostname = window.location.hostname
  const port = 5000
  const protocol = window.location.protocol
  return `${protocol}//${hostname}:${port}/api`
}

const API_BASE_URL = getAPIBaseURL()
console.log('API Base URL:', API_BASE_URL)

const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 30000, // 30 second timeout for slower networks
})

// Add token to requests
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('access_token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  console.log(`[API] ${config.method.toUpperCase()} ${config.baseURL}${config.url}`)
  return config
})

// Handle 401 errors and log all responses
api.interceptors.response.use(
  (response) => {
    console.log(`[API] Response ${response.status} from ${response.config.url}`)
    return response
  },
  (error) => {
    console.error('[API] Error:', {
      message: error.message,
      status: error.response?.status,
      data: error.response?.data,
      url: error.config?.url,
    })
    
    if (error.response?.status === 401) {
      localStorage.removeItem('access_token')
      localStorage.removeItem('user')
      window.location.href = '/login'
    }
    return Promise.reject(error)
  }
)

// Auth endpoints
export const authAPI = {
  register: (username, email, password) =>
    api.post('/auth/register', { username, email, password }),
  login: (email, password) =>
    api.post('/auth/login', { email, password }),
  getCurrentUser: () =>
    api.get('/auth/me'),
}

// Task endpoints
export const tasksAPI = {
  getTasks: () =>
    api.get('/tasks'),
  getTask: (taskId) =>
    api.get(`/tasks/${taskId}`),
  createTask: (taskData) =>
    api.post('/tasks', taskData),
  updateTask: (taskId, taskData) =>
    api.put(`/tasks/${taskId}`, taskData),
  deleteTask: (taskId) =>
    api.delete(`/tasks/${taskId}`),
  completeTask: (taskId) =>
    api.post(`/tasks/${taskId}/complete`),
  uncompleteTask: (taskId) =>
    api.post(`/tasks/${taskId}/uncomplete`),
  getTaskCompletions: (taskId) =>
    api.get(`/tasks/completions/${taskId}`),
  getTaskStats: (taskId) =>
    api.get(`/tasks/${taskId}/stats`),
}

export default api
