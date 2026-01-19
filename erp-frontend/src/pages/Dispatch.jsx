import { useState } from 'react'
import { Truck, Plus, CheckCircle } from 'lucide-react'
import { useAuthStore } from '../store/authStore'

const Dispatch = () => {
  const [showCreateModal, setShowCreateModal] = useState(false)
  const user = useAuthStore((state) => state.user)
  const canApprove = ['MANAGER', 'ADMIN'].includes(user?.role)
  
  // Mock data
  const orders = [
    {
      id: '1',
      dispatch_number: 'DO20240119-001',
      customer_name: 'ABC Supermarket',
      dispatch_date: '2024-01-19',
      status: 'DISPATCHED',
      items: 3,
    },
    {
      id: '2',
      dispatch_number: 'DO20240119-002',
      customer_name: 'XYZ Retail',
      dispatch_date: '2024-01-19',
      status: 'APPROVED',
      items: 2,
    },
    {
      id: '3',
      dispatch_number: 'DO20240120-001',
      customer_name: 'PQR Mart',
      dispatch_date: '2024-01-20',
      status: 'DRAFT',
      items: 4,
    },
  ]
  
  const getStatusBadge = (status) => {
    const badges = {
      DRAFT: 'badge bg-gray-100 text-gray-700',
      APPROVED: 'badge badge-warning',
      DISPATCHED: 'badge badge-success',
      CANCELLED: 'badge badge-danger',
    }
    return badges[status] || 'badge'
  }
  
  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Dispatch Orders</h1>
          <p className="text-gray-600 mt-1">Customer shipments & FEFO management</p>
        </div>
        
        {canApprove && (
          <button
            onClick={() => setShowCreateModal(true)}
            className="btn btn-primary flex items-center gap-2"
          >
            <Plus size={20} />
            Create Dispatch
          </button>
        )}
      </div>
      
      {/* Stats */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <div className="card bg-warning-50 border-warning-200 border-2">
          <p className="text-sm text-warning-700 mb-1">Pending Approval</p>
          <p className="text-3xl font-bold text-warning-700">1</p>
        </div>
        <div className="card bg-success-50 border-success-200 border-2">
          <p className="text-sm text-success-700 mb-1">Dispatched Today</p>
          <p className="text-3xl font-bold text-success-700">1</p>
        </div>
        <div className="card bg-primary-50 border-primary-200 border-2">
          <p className="text-sm text-primary-700 mb-1">Total Volume</p>
          <p className="text-3xl font-bold text-primary-700">850 kg</p>
        </div>
      </div>
      
      {/* Orders Table */}
      <div className="card overflow-hidden p-0">
        <div className="overflow-x-auto">
          <table className="table">
            <thead>
              <tr>
                <th>Dispatch Number</th>
                <th>Customer</th>
                <th>Items</th>
                <th>Dispatch Date</th>
                <th>Status</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {orders.map((order) => (
                <tr key={order.id}>
                  <td>
                    <code className="text-sm bg-gray-100 px-2 py-1 rounded">
                      {order.dispatch_number}
                    </code>
                  </td>
                  <td className="font-medium">{order.customer_name}</td>
                  <td>{order.items} items</td>
                  <td>{order.dispatch_date}</td>
                  <td>
                    <span className={getStatusBadge(order.status)}>
                      {order.status}
                    </span>
                  </td>
                  <td>
                    {order.status === 'DRAFT' && canApprove && (
                      <button className="text-warning-600 hover:text-warning-700 text-sm font-medium">
                        Approve
                      </button>
                    )}
                    {order.status === 'APPROVED' && canApprove && (
                      <button className="text-success-600 hover:text-success-700 text-sm font-medium flex items-center gap-1">
                        <CheckCircle size={16} />
                        Dispatch
                      </button>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
      
      {/* FEFO Batch Suggestions */}
      <div className="card">
        <h3 className="text-lg font-semibold text-gray-900 mb-4">
          FEFO Batch Suggestions
        </h3>
        <p className="text-sm text-gray-600 mb-4">
          Batches recommended for dispatch (First Expiry First Out)
        </p>
        <div className="space-y-2">
          {[1, 2, 3].map((i) => (
            <div key={i} className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
              <div>
                <p className="font-medium text-gray-900">Frozen Baby Corn</p>
                <p className="text-sm text-gray-600">
                  Batch: BC20240115-00{i} • Expires in {10 - i} days
                </p>
              </div>
              <span className="text-sm font-semibold text-gray-900">320 units</span>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}

export default Dispatch
