import { useState } from 'react'
import { Factory, Plus, Play, CheckCircle } from 'lucide-react'
import { useAuthStore } from '../store/authStore'

const Production = () => {
  const [showCreateModal, setShowCreateModal] = useState(false)
  const user = useAuthStore((state) => state.user)
  const canCreate = ['PRODUCTION_USER', 'MANAGER', 'ADMIN'].includes(user?.role)
  
  // Mock data
  const orders = [
    {
      id: '1',
      order_number: 'PO20240119-001',
      product_name: 'Frozen Baby Corn',
      planned_quantity: 500,
      actual_quantity: 480,
      wastage: 20,
      status: 'COMPLETED',
      production_date: '2024-01-19',
    },
    {
      id: '2',
      order_number: 'PO20240119-002',
      product_name: 'Frozen Sweet Corn',
      planned_quantity: 300,
      status: 'IN_PROGRESS',
      production_date: '2024-01-19',
    },
    {
      id: '3',
      order_number: 'PO20240119-003',
      product_name: 'Frozen French Fries',
      planned_quantity: 400,
      status: 'DRAFT',
      production_date: '2024-01-20',
    },
  ]
  
  const getStatusBadge = (status) => {
    const badges = {
      DRAFT: 'badge bg-gray-100 text-gray-700',
      IN_PROGRESS: 'badge badge-warning',
      COMPLETED: 'badge badge-success',
      CANCELLED: 'badge badge-danger',
    }
    return badges[status] || 'badge'
  }
  
  const calculateYield = (planned, actual) => {
    if (!actual) return null
    const yield_pct = ((actual / planned) * 100).toFixed(1)
    const color = yield_pct >= 95 ? 'text-success-600' : yield_pct >= 90 ? 'text-warning-600' : 'text-danger-600'
    return <span className={`font-bold ${color}`}>{yield_pct}%</span>
  }
  
  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Production Orders</h1>
          <p className="text-gray-600 mt-1">Manufacturing & production tracking</p>
        </div>
        
        {canCreate && (
          <button
            onClick={() => setShowCreateModal(true)}
            className="btn btn-primary flex items-center gap-2"
          >
            <Plus size={20} />
            Create Order
          </button>
        )}
      </div>
      
      {/* Stats */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
        <div className="card bg-warning-50 border-warning-200 border-2">
          <p className="text-sm text-warning-700 mb-1">In Progress</p>
          <p className="text-3xl font-bold text-warning-700">1</p>
        </div>
        <div className="card bg-success-50 border-success-200 border-2">
          <p className="text-sm text-success-700 mb-1">Completed Today</p>
          <p className="text-3xl font-bold text-success-700">1</p>
        </div>
        <div className="card bg-primary-50 border-primary-200 border-2">
          <p className="text-sm text-primary-700 mb-1">Average Yield</p>
          <p className="text-3xl font-bold text-primary-700">96%</p>
        </div>
        <div className="card bg-gray-50 border-gray-200 border-2">
          <p className="text-sm text-gray-700 mb-1">Total Wastage</p>
          <p className="text-3xl font-bold text-gray-700">20 kg</p>
        </div>
      </div>
      
      {/* Orders Table */}
      <div className="card overflow-hidden p-0">
        <div className="overflow-x-auto">
          <table className="table">
            <thead>
              <tr>
                <th>Order Number</th>
                <th>Product</th>
                <th>Planned</th>
                <th>Actual</th>
                <th>Wastage</th>
                <th>Yield %</th>
                <th>Status</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {orders.map((order) => (
                <tr key={order.id}>
                  <td>
                    <code className="text-sm bg-gray-100 px-2 py-1 rounded">
                      {order.order_number}
                    </code>
                  </td>
                  <td className="font-medium">{order.product_name}</td>
                  <td>{order.planned_quantity} kg</td>
                  <td>{order.actual_quantity ? `${order.actual_quantity} kg` : '-'}</td>
                  <td>{order.wastage ? `${order.wastage} kg` : '-'}</td>
                  <td>{calculateYield(order.planned_quantity, order.actual_quantity) || '-'}</td>
                  <td>
                    <span className={getStatusBadge(order.status)}>
                      {order.status}
                    </span>
                  </td>
                  <td>
                    {order.status === 'DRAFT' && (
                      <button className="text-primary-600 hover:text-primary-700 text-sm font-medium flex items-center gap-1">
                        <Play size={16} />
                        Start
                      </button>
                    )}
                    {order.status === 'IN_PROGRESS' && (
                      <button className="text-success-600 hover:text-success-700 text-sm font-medium flex items-center gap-1">
                        <CheckCircle size={16} />
                        Complete
                      </button>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  )
}

export default Production
