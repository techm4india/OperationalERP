import { create } from 'zustand';
import { persist } from 'zustand/middleware';

/**
 * Authentication Store
 * 
 * Manages user authentication state and role-based permissions
 * Persists to localStorage for session management
 */
export const useAuthStore = create(
  persist(
    (set, get) => ({
      user: null,
      token: null,
      isAuthenticated: false,
      
      login: (userData, token) => {
        set({
          user: userData,
          token: token,
          isAuthenticated: true,
        });
      },
      
      logout: () => {
        set({
          user: null,
          token: null,
          isAuthenticated: false,
        });
      },
      
      // Role check helpers
      isCEO: () => {
        const { user } = get();
        return user?.role === 'MANAGER' || user?.role === 'ADMIN';
      },
      
      isOperationsManager: () => {
        const { user } = get();
        return user?.role === 'PRODUCTION_USER' || user?.role === 'MANAGER' || user?.role === 'ADMIN';
      },
      
      isStoreUser: () => {
        const { user } = get();
        return user?.role === 'STORE_USER' || user?.role === 'ADMIN';
      },
      
      canExportReports: () => {
        const { user } = get();
        return user?.role === 'MANAGER' || user?.role === 'ADMIN';
      },
    }),
    {
      name: 'erp-auth-storage',
    }
  )
);
