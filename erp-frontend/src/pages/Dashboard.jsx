import { useEffect, useState } from 'react'
import { Package, Factory, ClipboardCheck, AlertTriangle, TrendingUp, RefreshCcw } from 'lucide-react'
import { useAuthStore } from '../store/authStore'
import { getDashboardKPIs, getProductionOrders } from '../lib/supabase'

// KPI Card Component
const KPICard = ({ title, value, icon: Icon, status = 'normal', subtitle, loading }) => {
  const statusColors = {
    success: 'bg-success-50 text-success-700 border-success-200',
    warning: 'bg-warning-50 text-warning-700 border-warning-200',
    danger: 'bg-danger-50 text-danger-700 border-danger-200',
    normal: 'bg-gray-50 text-gray-700 border-gray-200',
  }
  
  return (
    <div className={`card ${statusColors[status]} border-2`}>
      <div className="flex items-start justify-between">
        <div className="flex-1">
          <p className="text-sm font-medium opacity-80 mb-1">{title}</p>
          <p className="text-3xl font-bold">
            {loading ? '...' : value}
          </p>
          {subtitle && <p className="text-sm mt-2 opacity-70">{subtitle}</p>}
        </div>
        <div className="p-3 bg-white rounded-lg">
          <Icon size={24} />
        </div>
      </div>
    </div>
  )
}

const Dashboard = () => {
  const user = useAuthStore((state) => state.user)
  const [kpis, setKpis] = useState(null)
  const [recentProduction, setRecentProduction] = useState([])
  const [loading, setLoading] = useState(true)
  
  useEffect(() => {
    loadDashboardData()
  }, [])
  
  const loadDashboardData = async () => {
    setLoading(true)
    try {
      // Load KPIs
      const kpiData = await getDashboardKPIs()
      setKpis({
        rawStock: { 
          value: `${kpiData.rawStock.toLocaleString()} kg`, 
          status: kpiData.rawStock > 1000 ? 'normal' : 'warning' 
        },
        finishedStock: { 
          value: `${kpiData.finishedStock.toLocaleString()} kg`, 
          status: kpiData.finishedStock > 500 ? 'success' : 'warning' 
        },
        expiring: { 
          value: kpiData.expiring.toString(), 
          status: kpiData.expiring > 5 ? 'warning' : 'normal' 
        },
        todayProduction: { 
          value: `${kpiData.todayProduction.toLocaleString()} kg`, 
          status: 'success' 
        },
        qcFailed: { 
          value: kpiData.qcFailed.toString(), 
          status: kpiData.qcFailed > 0 ? 'danger' : 'success' 
        },
        tallyPending: { 
          value: kpiData.tallyPending.toString(), 
          status: kpiData.tallyPending > 0 ? 'warning' : 'success' 
        },
      })
      
      // Load recent production
      const orders = await getProductionOrders()
      setRecentProduction(orders.slice(0, 3))
    } catch (error) {
      console.error('Error loading dashboard:', error)
      // Fallback to mock data
      setKpis({
        rawStock: { value: '1,370 kg', status: 'normal' },
        finishedStock: { value: '2,200 kg', status: 'success' },
        expiring: { value: '2', status: 'warning' },
        todayProduction: { value: '480 kg', status: 'success' },
        qcFailed: { value: '1', status: 'danger' },
        tallyPending: { value: '2', status: 'warning' },
      })
    } finally {
      setLoading(false)
    }
  }
  
  return (
    <div className="space-y-6">
      {/* Page Header */}
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Dashboard</h1>
        <p className="text-gray-600 mt-1">Real-time operational overview</p>
      </div>
      
      {/* KPI Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        <KPICard
          title="Total Raw Material Stock"
          value={kpis?.rawStock.value || '0 kg'}
          icon={Package}
          status={kpis?.rawStock.status || 'normal'}
          loading={loading}
        />
        
        <KPICard
          title="Finished Goods Stock"
          value={kpis?.finishedStock.value || '0 kg'}
          icon={Factory}
          status={kpis?.finishedStock.status || 'normal'}
          loading={loading}
        />
        
        <KPICard
          title="Batches Expiring (30 Days)"
          value={kpis?.expiring.value || '0'}
          icon={AlertTriangle}
          status={kpis?.expiring.status || 'normal'}
          subtitle="Attention required"
          loading={loading}
        />
        
        <KPICard
          title="Today's Production Output"
          value={kpis?.todayProduction.value || '0 kg'}
          icon={TrendingUp}
          status={kpis?.todayProduction.status || 'normal'}
          loading={loading}
        />
        
        <KPICard
          title="QC Failed / Blocked Batches"
          value={kpis?.qcFailed.value || '0'}
          icon={ClipboardCheck}
          status={kpis?.qcFailed.status || 'normal'}
          loading={loading}
        />
        
        <KPICard
          title="Pending Tally Sync Events"
          value={kpis?.tallyPending.value || '0'}
          icon={RefreshCcw}
          status={kpis?.tallyPending.status || 'normal'}
          loading={loading}
        />
      </div>
      
      {/* Role-Specific Sections */}
      {user?.role === 'MANAGER' || user?.role === 'ADMIN' ? (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {/* Recent Production */}
          <div className="card">
            <h3 className="text-lg font-semibold text-gray-900 mb-4">
              Recent Production Orders
            </h3>
            <div className="space-y-3">
              {loading ? (
                <p className="text-gray-500">Loading...</p>
              ) : recentProduction.length > 0 ? (
                recentProduction.map((order) => (
                  <div key={order.id} className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
                    <div>
                      <p className="font-medium text-gray-900">{order.products?.product_name || 'Product'}</p>
                      <p className="text-sm text-gray-600">Order: {order.order_number}</p>
                    </div>
                    <span className={`badge ${
                      order.status === 'COMPLETED' ? 'badge-success' : 
                      order.status === 'IN_PROGRESS' ? 'badge-warning' : 'badge'
                    }`}>
                      {order.status}
                    </span>
                  </div>
                ))
              ) : (
                <p className="text-gray-500">No recent orders</p>
              )}
            </div>
          </div>
          
          {/* Expiry Risk */}
          <div className="card">
            <h3 className="text-lg font-semibold text-gray-900 mb-4">
              Expiry Risk (Next 7 Days)
            </h3>
            <div className="space-y-3">
              {[1, 2, 3].map((i) => (
                <div key={i} className="flex items-center justify-between p-3 bg-danger-50 rounded-lg">
                  <div>
                    <p className="font-medium text-gray-900">Frozen Sweet Corn</p>
                    <p className="text-sm text-gray-600">Batch: SC20240115-{i}</p>
                  </div>
                  <span className="badge badge-danger">{7 - i} days</span>
                </div>
              ))}
            </div>
          </div>
        </div>
      ) : null}
    </div>
  )
}

export default Dashboard
