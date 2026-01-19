import { useState } from 'react'
import { FileText, Download } from 'lucide-react'

const Reports = () => {
  const [selectedReport, setSelectedReport] = useState('inventory')
  const [dateFrom, setDateFrom] = useState('')
  const [dateTo, setDateTo] = useState('')
  
  const reports = [
    {
      id: 'inventory',
      name: 'Inventory Report',
      description: 'Product-wise, Batch-wise, Expiry-wise, Location-wise views',
    },
    {
      id: 'production',
      name: 'Production Report',
      description: 'Planned vs Actual, Wastage, Yield %',
    },
    {
      id: 'wastage',
      name: 'Wastage Analysis',
      description: 'Product-wise wastage breakdown',
    },
    {
      id: 'quality',
      name: 'Quality Report',
      description: 'Pass/Fail summary, QC history',
    },
    {
      id: 'dispatch',
      name: 'Dispatch Report',
      description: 'Sales movements, customer-wise',
    },
    {
      id: 'tally-sync',
      name: 'Tally Sync Report',
      description: 'Pending/Success/Failed sync events',
    },
  ]
  
  const handleExport = (format) => {
    // Export logic here
    alert(`Exporting ${selectedReport} as ${format}`)
  }
  
  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Reports</h1>
        <p className="text-gray-600 mt-1">Audit-ready reports & analytics</p>
      </div>
      
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Report Selection */}
        <div className="card">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Select Report</h3>
          <div className="space-y-2">
            {reports.map((report) => (
              <button
                key={report.id}
                onClick={() => setSelectedReport(report.id)}
                className={`w-full text-left p-3 rounded-lg transition-colors ${
                  selectedReport === report.id
                    ? 'bg-primary-50 border-2 border-primary-500'
                    : 'bg-gray-50 hover:bg-gray-100 border border-gray-200'
                }`}
              >
                <div className="flex items-start gap-2">
                  <FileText size={18} className="mt-0.5 text-gray-600" />
                  <div>
                    <p className="font-medium text-gray-900">{report.name}</p>
                    <p className="text-xs text-gray-600 mt-1">{report.description}</p>
                  </div>
                </div>
              </button>
            ))}
          </div>
        </div>
        
        {/* Report Parameters */}
        <div className="lg:col-span-2 card">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">
            {reports.find((r) => r.id === selectedReport)?.name}
          </h3>
          
          <div className="space-y-4">
            {/* Date Range */}
            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="label">From Date</label>
                <input
                  type="date"
                  value={dateFrom}
                  onChange={(e) => setDateFrom(e.target.value)}
                  className="input"
                />
              </div>
              <div>
                <label className="label">To Date</label>
                <input
                  type="date"
                  value={dateTo}
                  onChange={(e) => setDateTo(e.target.value)}
                  className="input"
                />
              </div>
            </div>
            
            {/* Additional Filters (conditional based on report type) */}
            {selectedReport === 'inventory' && (
              <>
                <div>
                  <label className="label">Product Type</label>
                  <select className="input">
                    <option value="">All</option>
                    <option value="RAW_MATERIAL">Raw Materials</option>
                    <option value="FINISHED_GOOD">Finished Goods</option>
                  </select>
                </div>
                
                <div>
                  <label className="label">Storage Location</label>
                  <select className="input">
                    <option value="">All Locations</option>
                    <option value="cold-a">Cold Storage A</option>
                    <option value="cold-b">Cold Storage B</option>
                    <option value="freezer">Freezer Zone</option>
                    <option value="dry">Dry Storage</option>
                  </select>
                </div>
              </>
            )}
            
            {selectedReport === 'production' && (
              <div>
                <label className="label">Product</label>
                <select className="input">
                  <option value="">All Products</option>
                  <option value="baby-corn">Frozen Baby Corn</option>
                  <option value="sweet-corn">Frozen Sweet Corn</option>
                  <option value="fries">Frozen French Fries</option>
                </select>
              </div>
            )}
            
            {/* Export Buttons */}
            <div className="pt-4 border-t">
              <p className="text-sm font-medium text-gray-700 mb-3">Export Options</p>
              <div className="flex gap-3">
                <button
                  onClick={() => handleExport('excel')}
                  className="btn btn-success flex items-center gap-2 flex-1"
                >
                  <Download size={18} />
                  Export as Excel
                </button>
                <button
                  onClick={() => handleExport('pdf')}
                  className="btn btn-danger flex items-center gap-2 flex-1"
                >
                  <Download size={18} />
                  Export as PDF
                </button>
              </div>
            </div>
            
            {/* Report Preview */}
            <div className="mt-6 p-4 bg-gray-50 rounded-lg">
              <p className="text-sm text-gray-600">
                <strong>Preview:</strong> Report will include data from{' '}
                {dateFrom || 'start'} to {dateTo || 'end'} with selected filters applied.
              </p>
            </div>
          </div>
        </div>
      </div>
      
      {/* Info Card */}
      <div className="card bg-primary-50 border-primary-200 border-2">
        <div className="flex items-start gap-3">
          <FileText size={20} className="text-primary-700 mt-0.5" />
          <div>
            <h4 className="font-semibold text-primary-900 mb-1">
              Audit-Ready Reports
            </h4>
            <p className="text-sm text-primary-800">
              All reports are downloadable, filterable, and reproducible for audit compliance. 
              Historical data is preserved and can be regenerated at any time.
            </p>
          </div>
        </div>
      </div>
    </div>
  )
}

export default Reports
