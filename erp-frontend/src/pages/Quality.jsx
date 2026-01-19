import { useState } from 'react'
import { ClipboardCheck, CheckCircle, XCircle } from 'lucide-react'
import { useAuthStore } from '../store/authStore'

const Quality = () => {
  const [showQCModal, setShowQCModal] = useState(false)
  const user = useAuthStore((state) => state.user)
  const canPerformQC = ['QC_USER', 'ADMIN'].includes(user?.role)
  
  // Mock data
  const pendingBatches = [
    {
      id: '1',
      product_name: 'Frozen Baby Corn',
      batch_number: 'BC20240119-001',
      quantity: 480,
      production_date: '2024-01-19',
    },
    {
      id: '2',
      product_name: 'Frozen Spring Rolls',
      batch_number: 'SR20240119-001',
      quantity: 200,
      production_date: '2024-01-19',
    },
  ]
  
  const qcHistory = [
    {
      id: '1',
      product_name: 'Frozen Sweet Corn',
      batch_number: 'SC20240118-001',
      result: 'PASS',
      checked_by: 'QC User',
      checked_at: '2024-01-18 14:30',
    },
    {
      id: '2',
      product_name: 'Frozen French Fries',
      batch_number: 'FF20240118-001',
      result: 'FAIL',
      remarks: 'Packaging integrity compromised',
      checked_by: 'QC User',
      checked_at: '2024-01-18 16:45',
    },
  ]
  
  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Quality Control</h1>
        <p className="text-gray-600 mt-1">QC inspection & approval</p>
      </div>
      
      {/* Stats */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <div className="card bg-warning-50 border-warning-200 border-2">
          <p className="text-sm text-warning-700 mb-1">Pending QC</p>
          <p className="text-3xl font-bold text-warning-700">{pendingBatches.length}</p>
        </div>
        <div className="card bg-success-50 border-success-200 border-2">
          <p className="text-sm text-success-700 mb-1">Pass Rate (30 Days)</p>
          <p className="text-3xl font-bold text-success-700">97.5%</p>
        </div>
        <div className="card bg-danger-50 border-danger-200 border-2">
          <p className="text-sm text-danger-700 mb-1">Failed (30 Days)</p>
          <p className="text-3xl font-bold text-danger-700">3</p>
        </div>
      </div>
      
      {/* Pending QC */}
      <div className="card">
        <h3 className="text-lg font-semibold text-gray-900 mb-4">
          Pending QC Inspections
        </h3>
        <div className="space-y-3">
          {pendingBatches.map((batch) => (
            <div key={batch.id} className="flex items-center justify-between p-4 bg-warning-50 border border-warning-200 rounded-lg">
              <div>
                <p className="font-medium text-gray-900">{batch.product_name}</p>
                <p className="text-sm text-gray-600">
                  Batch: <code className="bg-white px-2 py-0.5 rounded">{batch.batch_number}</code>
                </p>
                <p className="text-sm text-gray-600">Quantity: {batch.quantity} units</p>
              </div>
              
              {canPerformQC && (
                <button
                  onClick={() => setShowQCModal(true)}
                  className="btn btn-primary flex items-center gap-2"
                >
                  <ClipboardCheck size={18} />
                  Perform QC
                </button>
              )}
            </div>
          ))}
        </div>
      </div>
      
      {/* QC History */}
      <div className="card overflow-hidden p-0">
        <div className="p-6 border-b">
          <h3 className="text-lg font-semibold text-gray-900">QC History</h3>
        </div>
        <div className="overflow-x-auto">
          <table className="table">
            <thead>
              <tr>
                <th>Product</th>
                <th>Batch Number</th>
                <th>Result</th>
                <th>Remarks</th>
                <th>Checked By</th>
                <th>Date & Time</th>
              </tr>
            </thead>
            <tbody>
              {qcHistory.map((check) => (
                <tr key={check.id}>
                  <td className="font-medium">{check.product_name}</td>
                  <td>
                    <code className="text-sm bg-gray-100 px-2 py-1 rounded">
                      {check.batch_number}
                    </code>
                  </td>
                  <td>
                    {check.result === 'PASS' ? (
                      <span className="badge badge-success flex items-center gap-1 w-fit">
                        <CheckCircle size={14} />
                        PASS
                      </span>
                    ) : (
                      <span className="badge badge-danger flex items-center gap-1 w-fit">
                        <XCircle size={14} />
                        FAIL
                      </span>
                    )}
                  </td>
                  <td className="text-gray-600">{check.remarks || '-'}</td>
                  <td className="text-gray-600">{check.checked_by}</td>
                  <td className="text-gray-600">{check.checked_at}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
      
      {/* QC Modal (placeholder) */}
      {showQCModal && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="bg-white rounded-lg p-6 max-w-md w-full">
            <h3 className="text-lg font-semibold mb-4">Perform Quality Check</h3>
            <form className="space-y-4">
              <div>
                <label className="label">Result</label>
                <div className="flex gap-4">
                  <label className="flex items-center gap-2 cursor-pointer">
                    <input type="radio" name="result" value="PASS" className="w-4 h-4" />
                    <span className="text-success-600 font-medium">PASS</span>
                  </label>
                  <label className="flex items-center gap-2 cursor-pointer">
                    <input type="radio" name="result" value="FAIL" className="w-4 h-4" />
                    <span className="text-danger-600 font-medium">FAIL</span>
                  </label>
                </div>
              </div>
              
              <div>
                <label className="label">Remarks *</label>
                <textarea
                  className="input"
                  rows={4}
                  placeholder="Enter inspection remarks (mandatory)"
                  required
                />
              </div>
              
              <div className="flex gap-2 justify-end">
                <button
                  type="button"
                  onClick={() => setShowQCModal(false)}
                  className="btn btn-secondary"
                >
                  Cancel
                </button>
                <button type="submit" className="btn btn-primary">
                  Submit QC
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  )
}

export default Quality
