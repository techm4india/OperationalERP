import { useState, useEffect } from 'react'
import { Package, Plus, Search, Download } from 'lucide-react'
import { format, differenceInDays } from 'date-fns'
import { useAuthStore } from '../store/authStore'
import { getInventoryStock } from '../lib/supabase'

const Inventory = () => {
  const [activeTab, setActiveTab] = useState('RAW_MATERIAL')  // RAW_MATERIAL, FINISHED_GOOD
  const [searchTerm, setSearchTerm] = useState('')
  const [showAddModal, setShowAddModal] = useState(false)
  const [stock, setStock] = useState([])
  const [loading, setLoading] = useState(true)
  const user = useAuthStore((state) => state.user)
  const canModify = user?.role === 'STORE_USER' || user?.role === 'ADMIN'
  
  useEffect(() => {
    loadInventory()
  }, [activeTab])
  
  const loadInventory = async () => {
    setLoading(true)
    try {
      const data = await getInventoryStock(activeTab)
      setStock(data)
    } catch (error) {
      console.error('Error loading inventory:', error)
    } finally {
      setLoading(false)
    }
  }
  
  // Fallback mock data if database not connected
  const mockStock = [
    {
      id: '1',
      product_name: 'Fresh Corn',
      batch_number: 'FC20240119-001',
      available_quantity: 450,
      unit_of_measure: 'kg',
      expiry_date: '2024-02-15',
      storage_location: 'Cold Storage A',
      status: 'AVAILABLE',
    },
    {
      id: '2',
      product_name: 'Frozen Baby Corn',
      batch_number: 'BC20240115-001',
      available_quantity: 280,
      unit_of_measure: 'units',
      expiry_date: '2024-01-25',
      storage_location: 'Freezer Zone 1',
      status: 'AVAILABLE',
    },
    {
      id: '3',
      product_name: 'Packaging Material',
      batch_number: 'PKG20240110-001',
      available_quantity: 1000,
      unit_of_measure: 'units',
      expiry_date: null,
      storage_location: 'Dry Storage',
      status: 'AVAILABLE',
    },
  ]
  
  const getExpiryStatus = (expiryDate) => {
    if (!expiryDate) return { text: 'N/A', color: 'text-gray-600' }
    
    const days = differenceInDays(new Date(expiryDate), new Date())
    
    if (days <= 7) {
      return { text: `${days} days`, color: 'text-danger-600 font-bold' }
    } else if (days <= 30) {
      return { text: `${days} days`, color: 'text-warning-600 font-semibold' }
    } else {
      return { text: `${days} days`, color: 'text-success-600' }
    }
  }
  
  const getStatusBadge = (status) => {
    const badges = {
      AVAILABLE: 'badge badge-success',
      RESERVED: 'badge badge-warning',
      EXPIRED: 'badge badge-danger',
      BLOCKED: 'badge badge-danger',
    }
    return badges[status] || 'badge'
  }
  
  const stockData = stock.length > 0 ? stock : mockStock
  
  const filteredStock = stockData.filter((item) => {
    const productName = item.products?.product_name || item.product_name || ''
    const batchNumber = item.batch_number || ''
    return (
      productName.toLowerCase().includes(searchTerm.toLowerCase()) ||
      batchNumber.toLowerCase().includes(searchTerm.toLowerCase())
    )
  })
  
  return (
    <div className="space-y-6">
      {/* Page Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Inventory Management</h1>
          <p className="text-gray-600 mt-1">Batch-wise stock tracking</p>
        </div>
        
        {canModify && (
          <button
            onClick={() => setShowAddModal(true)}
            className="btn btn-primary flex items-center gap-2"
          >
            <Plus size={20} />
            Add Receipt
          </button>
        )}
      </div>
      
      {/* Filters & Search */}
      <div className="card">
        <div className="flex items-center gap-4">
          {/* Search */}
          <div className="flex-1 relative">
            <Search size={20} className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" />
            <input
              type="text"
              placeholder="Search by product or batch number..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              className="input pl-10"
            />
          </div>
          
          {/* Tabs */}
          <div className="flex border border-gray-300 rounded-lg overflow-hidden">
            <button
              onClick={() => setActiveTab('RAW_MATERIAL')}
              className={`px-4 py-2 ${
                activeTab === 'RAW_MATERIAL'
                  ? 'bg-primary-600 text-white'
                  : 'bg-white text-gray-700 hover:bg-gray-50'
              }`}
            >
              Raw Materials
            </button>
            <button
              onClick={() => setActiveTab('FINISHED_GOOD')}
              className={`px-4 py-2 border-l border-gray-300 ${
                activeTab === 'FINISHED_GOOD'
                  ? 'bg-primary-600 text-white'
                  : 'bg-white text-gray-700 hover:bg-gray-50'
              }`}
            >
              Finished Goods
            </button>
          </div>
          
          <button className="btn btn-secondary flex items-center gap-2">
            <Download size={20} />
            Export
          </button>
        </div>
      </div>
      
      {/* Stock Table */}
      <div className="card overflow-hidden p-0">
        <div className="overflow-x-auto">
          <table className="table">
            <thead>
              <tr>
                <th>Product</th>
                <th>Batch Number</th>
                <th>Quantity</th>
                <th>Expiry Date</th>
                <th>Days to Expiry</th>
                <th>Location</th>
                <th>Status</th>
              </tr>
            </thead>
            <tbody>
              {loading ? (
                <tr>
                  <td colSpan="7" className="text-center py-8 text-gray-500">
                    Loading inventory...
                  </td>
                </tr>
              ) : filteredStock.length === 0 ? (
                <tr>
                  <td colSpan="7" className="text-center py-8 text-gray-500">
                    No items found
                  </td>
                </tr>
              ) : (
                filteredStock.map((item) => {
                  const expiryStatus = getExpiryStatus(item.expiry_date)
                  const productName = item.products?.product_name || item.product_name
                  return (
                    <tr key={item.id}>
                      <td>
                        <div className="flex items-center gap-2">
                          <Package size={16} className="text-gray-400" />
                          <span className="font-medium">{productName}</span>
                        </div>
                      </td>
                      <td>
                        <code className="text-sm bg-gray-100 px-2 py-1 rounded">
                          {item.batch_number}
                        </code>
                      </td>
                      <td>
                        <span className="font-semibold">
                          {parseFloat(item.available_quantity || 0).toFixed(1)} {item.unit_of_measure}
                        </span>
                      </td>
                      <td>
                        {item.expiry_date
                          ? format(new Date(item.expiry_date), 'dd MMM yyyy')
                          : 'N/A'}
                      </td>
                      <td>
                        <span className={expiryStatus.color}>{expiryStatus.text}</span>
                      </td>
                      <td className="text-gray-600">{item.storage_location}</td>
                      <td>
                        <span className={getStatusBadge(item.status)}>
                          {item.status}
                        </span>
                      </td>
                    </tr>
                  )
                })
              )}
            </tbody>
          </table>
        </div>
      </div>
      
      {/* Add Receipt Modal (placeholder) */}
      {showAddModal && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="bg-white rounded-lg p-6 max-w-md w-full">
            <h3 className="text-lg font-semibold mb-4">Add Raw Material Receipt</h3>
            <form className="space-y-4">
              <div>
                <label className="label">Product</label>
                <select className="input">
                  <option>Select product...</option>
                  <option>Fresh Corn</option>
                  <option>Fresh Vegetables</option>
                </select>
              </div>
              
              <div>
                <label className="label">Batch Number</label>
                <input type="text" className="input" placeholder="e.g. FC20240119-001" />
              </div>
              
              <div>
                <label className="label">Quantity</label>
                <input type="number" className="input" placeholder="Enter quantity" />
              </div>
              
              <div>
                <label className="label">Expiry Date</label>
                <input type="date" className="input" />
              </div>
              
              <div className="flex gap-2 justify-end">
                <button
                  type="button"
                  onClick={() => setShowAddModal(false)}
                  className="btn btn-secondary"
                >
                  Cancel
                </button>
                <button type="submit" className="btn btn-primary">
                  Add Receipt
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  )
}

export default Inventory
