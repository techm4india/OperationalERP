import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useAuthStore } from '../store/authStore'
import { authAPI } from '../services/api'
import toast from 'react-hot-toast'
import { Factory, Lock, User } from 'lucide-react'

const Login = () => {
  const [username, setUsername] = useState('')
  const [password, setPassword] = useState('')
  const [loading, setLoading] = useState(false)
  const navigate = useNavigate()
  const login = useAuthStore((state) => state.login)
  
  const handleSubmit = async (e) => {
    e.preventDefault()
    setLoading(true)
    
    try {
      const response = await authAPI.login({ username, password })
      const { access_token, user } = response.data
      
      login(user, access_token)
      toast.success(`Welcome, ${user.full_name || user.username}!`)
      navigate('/dashboard')
    } catch (error) {
      toast.error('Invalid credentials. Please try again.')
    } finally {
      setLoading(false)
    }
  }
  
  // Demo credentials
  const demoAccounts = [
    { username: 'admin', password: 'admin123', role: 'Admin' },
    { username: 'production', password: 'production123', role: 'Production' },
    { username: 'store', password: 'store123', role: 'Store' },
  ]
  
  const fillDemo = (account) => {
    setUsername(account.username)
    setPassword(account.password)
    toast.success(`Demo credentials loaded: ${account.role}`)
  }
  
  return (
    <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-primary-600 to-primary-800 p-6">
      <div className="w-full max-w-md">
        <div className="bg-white rounded-lg shadow-xl p-8">
          {/* Logo */}
          <div className="flex justify-center mb-8">
            <div className="w-16 h-16 bg-primary-600 rounded-full flex items-center justify-center">
              <Factory size={32} className="text-white" />
            </div>
          </div>
          
          {/* Title */}
          <div className="text-center mb-8">
            <h1 className="text-2xl font-bold text-gray-900 mb-2">
              Operational ERP
            </h1>
            <p className="text-gray-600">V H Agro Foods Pvt Ltd</p>
          </div>
          
          {/* Login Form */}
          <form onSubmit={handleSubmit} className="space-y-6">
            <div>
              <label className="label">Username</label>
              <div className="relative">
                <User size={20} className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" />
                <input
                  type="text"
                  value={username}
                  onChange={(e) => setUsername(e.target.value)}
                  className="input pl-10"
                  placeholder="Enter your username"
                  required
                  autoFocus
                />
              </div>
            </div>
            
            <div>
              <label className="label">Password</label>
              <div className="relative">
                <Lock size={20} className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" />
                <input
                  type="password"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  className="input pl-10"
                  placeholder="Enter your password"
                  required
                />
              </div>
            </div>
            
            <button
              type="submit"
              disabled={loading}
              className="btn btn-primary w-full text-lg py-3"
            >
              {loading ? 'Logging in...' : 'Login'}
            </button>
          </form>
          
          {/* Demo Accounts */}
          <div className="mt-8 pt-8 border-t border-gray-200">
            <p className="text-sm text-gray-600 text-center mb-4 font-medium">
              Quick Demo Access
            </p>
            <div className="grid grid-cols-3 gap-2">
              {demoAccounts.map((account) => (
                <button
                  key={account.username}
                  onClick={() => fillDemo(account)}
                  className="px-3 py-2 text-xs bg-gray-100 hover:bg-gray-200 rounded-lg transition-colors font-medium"
                >
                  {account.role}
                </button>
              ))}
            </div>
          </div>
        </div>
        
        <p className="text-center text-white text-sm mt-6">
          © 2026 V H Agro Foods Pvt Ltd. All rights reserved.
        </p>
      </div>
    </div>
  )
}

export default Login
