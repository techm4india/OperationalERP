import axios from 'axios';
import toast from 'react-hot-toast';
import { useAuthStore } from '../store/authStore';

/**
 * Axios API Client
 * 
 * Configured to communicate with Django REST Backend
 * Handles authentication tokens automatically
 */
const apiClient = axios.create({
  baseURL: import.meta.env.VITE_API_URL || 'http://localhost:8000/api',
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor - Add auth token
apiClient.interceptors.request.use(
  (config) => {
    const token = useAuthStore.getState().token;
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor - Handle errors
apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response) {
      // Server responded with error
      const { status, data } = error.response;
      
      if (status === 401) {
        // Unauthorized - logout user
        useAuthStore.getState().logout();
        toast.error('Session expired. Please login again.');
        window.location.href = '/login';
      } else if (status === 403) {
        toast.error('You don\'t have permission to perform this action.');
      } else if (status === 404) {
        toast.error('Resource not found.');
      } else if (status >= 500) {
        toast.error('Server error. Please try again later.');
      } else {
        // Other errors
        const errorMessage = data?.error || data?.detail || 'An error occurred';
        toast.error(errorMessage);
      }
    } else if (error.request) {
      // Network error
      toast.error('Network error. Please check your connection.');
    }
    
    return Promise.reject(error);
  }
);

export default apiClient;

/**
 * API Endpoints
 * 
 * Organized by domain for easy access
 */
export const API = {
  // Authentication
  auth: {
    login: (credentials) => apiClient.post('/auth/token/', credentials),
    refresh: (refreshToken) => apiClient.post('/auth/token/refresh/', { refresh: refreshToken }),
  },
  
  // Products
  products: {
    list: (params) => apiClient.get('/products/products/', { params }),
    get: (id) => apiClient.get(`/products/products/${id}/`),
    lowStock: () => apiClient.get('/products/products/low_stock/'),
  },
  
  // Inventory
  inventory: {
    stock: (params) => apiClient.get('/inventory/stock/', { params }),
    available: () => apiClient.get('/inventory/stock/available/'),
    expired: () => apiClient.get('/inventory/stock/expired/'),
    expiringSoon: (days = 30) => apiClient.get(`/inventory/stock/expiring_soon/?days=${days}`),
    summary: () => apiClient.get('/inventory/stock/stock_summary/'),
  },
  
  // Production
  production: {
    orders: (params) => apiClient.get('/production/orders/', { params }),
    inProgress: () => apiClient.get('/production/orders/in_progress/'),
    finishedGoods: (params) => apiClient.get('/production/finished-goods/', { params }),
    pendingQC: () => apiClient.get('/production/finished-goods/pending_qc/'),
  },
  
  // Quality
  quality: {
    checks: (params) => apiClient.get('/quality/checks/', { params }),
    passRate: (days = 30) => apiClient.get(`/quality/checks/pass_rate/?days=${days}`),
    byProduct: () => apiClient.get('/quality/checks/by_product/'),
  },
  
  // Workflows
  workflows: {
    dispatches: (params) => apiClient.get('/workflows/dispatches/', { params }),
    tallySyncStats: () => apiClient.get('/workflows/tally-sync/statistics/'),
    tallySyncQueue: (params) => apiClient.get('/workflows/tally-sync/', { params }),
    stockMovements: (params) => apiClient.get('/workflows/stock-movements/', { params }),
    traceability: (batchNumber) => 
      apiClient.get(`/workflows/stock-movements/traceability_report/?finished_batch_number=${batchNumber}`),
  },
  
  // Dashboard-specific endpoints
  dashboard: {
    ceoKPIs: () => apiClient.get('/dashboard/ceo-kpis/'),
    operationsKPIs: () => apiClient.get('/dashboard/operations-kpis/'),
    storeKPIs: () => apiClient.get('/dashboard/store-kpis/'),
    productionVsWastage: (days = 7) => apiClient.get(`/dashboard/production-wastage/?days=${days}`),
    stockByCategory: () => apiClient.get('/dashboard/stock-by-category/'),
  },
};
