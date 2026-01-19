import { create } from 'zustand'

export const useAuthStore = create((set, get) => ({
  user: null,
  token: null,
  isAuthenticated: false,
  
  login: (userData, token) => {
    set({
      user: userData,
      token: token,
      isAuthenticated: true,
    })
    // Save to localStorage
    localStorage.setItem('erp-auth', JSON.stringify({ user: userData, token, isAuthenticated: true }))
  },
  
  logout: () => {
    set({
      user: null,
      token: null,
      isAuthenticated: false,
    })
    // Clear localStorage
    localStorage.removeItem('erp-auth')
  },
  
  // Initialize from localStorage
  hydrate: () => {
    const saved = localStorage.getItem('erp-auth')
    if (saved) {
      try {
        const { user, token, isAuthenticated } = JSON.parse(saved)
        set({ user, token, isAuthenticated })
      } catch (e) {
        console.error('Failed to parse saved auth:', e)
      }
    }
  },
  
  hasRole: (role) => {
    const state = get()
    return state.user?.role === role
  },
  
  canModifyInventory: () => {
    const state = get()
    return ['STORE_USER', 'ADMIN'].includes(state.user?.role)
  },
  
  canCreateProduction: () => {
    const state = get()
    return ['PRODUCTION_USER', 'MANAGER', 'ADMIN'].includes(state.user?.role)
  },
  
  canPerformQC: () => {
    const state = get()
    return ['QC_USER', 'ADMIN'].includes(state.user?.role)
  },
  
  canApproveDispatch: () => {
    const state = get()
    return ['MANAGER', 'ADMIN'].includes(state.user?.role)
  },
}))

// Hydrate on app start
if (typeof window !== 'undefined') {
  useAuthStore.getState().hydrate()
}
