import React from 'react';
import { Routes, Route, Navigate } from 'react-router-dom';
import { Toaster } from 'react-hot-toast';
import { useAuthStore } from './store/authStore';

// Layouts
import DashboardLayout from './layouts/DashboardLayout';

// Pages - Dashboards
import CEODashboard from './pages/dashboards/CEODashboard';
import OperationsDashboard from './pages/dashboards/OperationsDashboard';
import StoreDashboard from './pages/dashboards/StoreDashboard';

// Pages - Reports
import InventoryReport from './pages/reports/InventoryReport';
import ProductionReport from './pages/reports/ProductionReport';
import QualityReport from './pages/reports/QualityReport';
import DispatchReport from './pages/reports/DispatchReport';
import TallySyncReport from './pages/reports/TallySyncReport';

// Pages - Alerts
import AlertsPage from './pages/AlertsPage';

// Pages - Auth
import LoginPage from './pages/LoginPage';

// Protected Route Component
const ProtectedRoute = ({ children }) => {
  const { isAuthenticated } = useAuthStore();
  
  if (!isAuthenticated) {
    return <Navigate to="/login" replace />;
  }
  
  return children;
};

function App() {
  return (
    <>
      <Toaster
        position="top-right"
        toastOptions={{
          duration: 4000,
          style: {
            background: '#fff',
            color: '#363636',
            boxShadow: '0 4px 12px rgba(0,0,0,0.15)',
          },
          success: {
            iconTheme: {
              primary: '#2FBF71',
              secondary: '#fff',
            },
          },
          error: {
            iconTheme: {
              primary: '#EF4444',
              secondary: '#fff',
            },
          },
        }}
      />
      
      <Routes>
        <Route path="/login" element={<LoginPage />} />
        
        <Route
          path="/"
          element={
            <ProtectedRoute>
              <DashboardLayout />
            </ProtectedRoute>
          }
        >
          {/* Dashboards */}
          <Route index element={<CEODashboard />} />
          <Route path="ceo" element={<CEODashboard />} />
          <Route path="operations" element={<OperationsDashboard />} />
          <Route path="store" element={<StoreDashboard />} />
          
          {/* Reports */}
          <Route path="reports/inventory" element={<InventoryReport />} />
          <Route path="reports/production" element={<ProductionReport />} />
          <Route path="reports/quality" element={<QualityReport />} />
          <Route path="reports/dispatch" element={<DispatchReport />} />
          <Route path="reports/tally-sync" element={<TallySyncReport />} />
          
          {/* Alerts */}
          <Route path="alerts" element={<AlertsPage />} />
        </Route>
      </Routes>
    </>
  );
}

export default App;
