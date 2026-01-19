import axios from 'axios'
import { useAuthStore } from '../store/authStore'
import toast from 'react-hot-toast'

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || 'http://localhost:8000/api/v1',
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
})

// Request interceptor - add auth token
api.interceptors.request.use(
  (config) => {
    const token = useAuthStore.getState().token
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// Response interceptor - handle errors
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response) {
      const { status, data } = error.response
      
      if (status === 401) {
        useAuthStore.getState().logout()
        toast.error('Session expired. Please login again.')
        window.location.href = '/login'
      } else if (status === 403) {
        toast.error('Access denied. Insufficient permissions.')
      } else if (status === 404) {
        toast.error('Resource not found.')
      } else if (status >= 500) {
        toast.error('Server error. Please try again later.')
      } else {
        toast.error(data?.detail || 'An error occurred')
      }
    } else if (error.request) {
      toast.error('Network error. Please check your connection.')
    }
    
    return Promise.reject(error)
  }
)

// API endpoints
export const authAPI = {
  login: (credentials) => api.post('/auth/login', credentials),
  getCurrentUser: () => api.get('/auth/me'),
}

export const productsAPI = {
  list: (params) => api.get('/products', { params }),
  get: (id) => api.get(`/products/${id}`),
  create: (data) => api.post('/products', data),
  update: (id, data) => api.put(`/products/${id}`, data),
  delete: (id) => api.delete(`/products/${id}`),
}

export const inventoryAPI = {
  listStock: (params) => api.get('/inventory/stock', { params }),
  createReceipt: (data) => api.post('/inventory/receipts', data),
  getAvailable: () => api.get('/inventory/stock/available'),
  getExpiring: (days = 30) => api.get(`/inventory/stock/expiring?days=${days}`),
  getLedger: (params) => api.get('/inventory/ledger', { params }),
}

export const productionAPI = {
  listOrders: (params) => api.get('/production/orders', { params }),
  createOrder: (data) => api.post('/production/orders', data),
  getOrder: (id) => api.get(`/production/orders/${id}`),
  startOrder: (id) => api.post(`/production/orders/${id}/start`),
  completeOrder: (id, data) => api.post(`/production/orders/${id}/complete`, data),
  listFinishedGoods: (params) => api.get('/production/finished-goods', { params }),
}

export const qualityAPI = {
  listChecks: (params) => api.get('/quality/checks', { params }),
  performCheck: (data) => api.post('/quality/checks', data),
  getPendingBatches: () => api.get('/quality/pending'),
  getPassRate: (days = 30) => api.get(`/quality/pass-rate?days=${days}`),
}

export const dispatchAPI = {
  listOrders: (params) => api.get('/dispatch/orders', { params }),
  createOrder: (data) => api.post('/dispatch/orders', data),
  approveOrder: (id) => api.post(`/dispatch/orders/${id}/approve`),
  dispatchOrder: (id) => api.post(`/dispatch/orders/${id}/dispatch`),
  getFEFOBatches: (productId) => api.get(`/dispatch/fefo-batches?product_id=${productId}`),
}

export const tallyAPI = {
  getQueue: (params) => api.get('/tally/queue', { params }),
  retry: (id) => api.post(`/tally/retry/${id}`),
  getStatistics: () => api.get('/tally/statistics'),
}

export const reportsAPI = {
  inventory: (params) => api.get('/reports/inventory', { params, responseType: 'blob' }),
  production: (params) => api.get('/reports/production', { params, responseType: 'blob' }),
  wastage: (params) => api.get('/reports/wastage', { params, responseType: 'blob' }),
  quality: (params) => api.get('/reports/quality', { params, responseType: 'blob' }),
  dispatch: (params) => api.get('/reports/dispatch', { params, responseType: 'blob' }),
  tallySync: (params) => api.get('/reports/tally-sync', { params, responseType: 'blob' }),
}

export default api
