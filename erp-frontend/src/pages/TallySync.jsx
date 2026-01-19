import { RefreshCcw, CheckCircle, XCircle, Clock, RotateCcw } from 'lucide-react'
import { useAuthStore } from '../store/authStore'

const TallySync = () => {
  const user = useAuthStore((state) => state.user)
  const canRetry = user?.role === 'ADMIN'
  
  // Mock data
  const syncQueue = [
    {
      id: '1',
      event_type: 'PURCHASE',
      erp_reference: 'RM20240119-001',
      status: 'SUCCESS',
      synced_at: '2024-01-19 10:30:15',
      tally_voucher: 'TVN-2024-001',
    },
    {
      id: '2',
      event_type: 'SALES',
      erp_reference: 'DO20240119-001',
      status: 'SUCCESS',
      synced_at: '2024-01-19 14:15:22',
      tally_voucher: 'TVN-2024-002',
    },
    {
      id: '3',
      event_type: 'PURCHASE',
      erp_reference: 'RM20240119-002',
      status: 'FAILED',
      error: 'Connection timeout',
      retry_count: 2,
    },
    {
      id: '4',
      event_type: 'SALES',
      erp_reference: 'DO20240120-001',
      status: 'PENDING',
    },
  ]
  
  const getStatusIcon = (status) => {
    switch (status) {
      case 'SUCCESS':
        return <CheckCircle size={18} className="text-success-600" />
      case 'FAILED':
        return <XCircle size={18} className="text-danger-600" />
      case 'PENDING':
        return <Clock size={18} className="text-warning-600" />
      default:
        return null
    }
  }
  
  const getStatusBadge = (status) => {
    const badges = {
      SUCCESS: 'badge badge-success',
      FAILED: 'badge badge-danger',
      PENDING: 'badge badge-warning',
      IN_PROGRESS: 'badge badge-info',
    }
    return badges[status] || 'badge'
  }
  
  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Tally Sync</h1>
          <p className="text-gray-600 mt-1">Finance system integration status</p>
        </div>
        
        {canRetry && (
          <button className="btn btn-primary flex items-center gap-2">
            <RotateCcw size={20} />
            Retry Failed
          </button>
        )}
      </div>
      
      {/* Stats */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
        <div className="card bg-warning-50 border-warning-200 border-2">
          <p className="text-sm text-warning-700 mb-1">Pending</p>
          <p className="text-3xl font-bold text-warning-700">1</p>
        </div>
        <div className="card bg-success-50 border-success-200 border-2">
          <p className="text-sm text-success-700 mb-1">Success</p>
          <p className="text-3xl font-bold text-success-700">2</p>
        </div>
        <div className="card bg-danger-50 border-danger-200 border-2">
          <p className="text-sm text-danger-700 mb-1">Failed</p>
          <p className="text-3xl font-bold text-danger-700">1</p>
        </div>
        <div className="card bg-primary-50 border-primary-200 border-2">
          <p className="text-sm text-primary-700 mb-1">Success Rate</p>
          <p className="text-3xl font-bold text-primary-700">66%</p>
        </div>
      </div>
      
      {/* Sync Queue */}
      <div className="card overflow-hidden p-0">
        <div className="p-6 border-b">
          <h3 className="text-lg font-semibold text-gray-900">Sync Queue</h3>
        </div>
        <div className="overflow-x-auto">
          <table className="table">
            <thead>
              <tr>
                <th>Event Type</th>
                <th>ERP Reference</th>
                <th>Status</th>
                <th>Tally Voucher</th>
                <th>Error</th>
                <th>Retry Count</th>
                <th>Synced At</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {syncQueue.map((sync) => (
                <tr key={sync.id}>
                  <td>
                    <span className="badge badge-info">{sync.event_type}</span>
                  </td>
                  <td>
                    <code className="text-sm bg-gray-100 px-2 py-1 rounded">
                      {sync.erp_reference}
                    </code>
                  </td>
                  <td>
                    <div className="flex items-center gap-2">
                      {getStatusIcon(sync.status)}
                      <span className={getStatusBadge(sync.status)}>
                        {sync.status}
                      </span>
                    </div>
                  </td>
                  <td className="text-gray-600">
                    {sync.tally_voucher || '-'}
                  </td>
                  <td className="text-danger-600 text-sm">
                    {sync.error || '-'}
                  </td>
                  <td className="text-center">{sync.retry_count || 0}</td>
                  <td className="text-gray-600">
                    {sync.synced_at || '-'}
                  </td>
                  <td>
                    {sync.status === 'FAILED' && canRetry && (
                      <button className="text-primary-600 hover:text-primary-700 text-sm font-medium flex items-center gap-1">
                        <RotateCcw size={14} />
                        Retry
                      </button>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
      
      {/* Important Notice */}
      <div className="card bg-primary-50 border-primary-200 border-2">
        <div className="flex items-start gap-3">
          <RefreshCcw size={20} className="text-primary-700 mt-0.5" />
          <div>
            <h4 className="font-semibold text-primary-900 mb-1">
              Non-Blocking Integration
            </h4>
            <p className="text-sm text-primary-800">
              ERP operations continue even if Tally is offline. Failed syncs are automatically retried. 
              Administrators can manually trigger retry if needed.
            </p>
          </div>
        </div>
      </div>
    </div>
  )
}

export default TallySync
