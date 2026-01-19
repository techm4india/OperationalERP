import { NavLink } from 'react-router-dom'
import {
  LayoutDashboard,
  Package,
  Factory,
  ClipboardCheck,
  Truck,
  RefreshCcw,
  FileText,
  Settings,
} from 'lucide-react'
import { useAuthStore } from '../../store/authStore'
import clsx from 'clsx'

const Sidebar = () => {
  const user = useAuthStore((state) => state.user)
  
  const navItems = [
    {
      name: 'Dashboard',
      path: '/dashboard',
      icon: LayoutDashboard,
      roles: ['STORE_USER', 'PRODUCTION_USER', 'QC_USER', 'MANAGER', 'ADMIN'],
    },
    {
      name: 'Inventory',
      path: '/inventory',
      icon: Package,
      roles: ['STORE_USER', 'MANAGER', 'ADMIN'],
    },
    {
      name: 'Production',
      path: '/production',
      icon: Factory,
      roles: ['PRODUCTION_USER', 'MANAGER', 'ADMIN'],
    },
    {
      name: 'Quality',
      path: '/quality',
      icon: ClipboardCheck,
      roles: ['QC_USER', 'MANAGER', 'ADMIN'],
    },
    {
      name: 'Dispatch',
      path: '/dispatch',
      icon: Truck,
      roles: ['MANAGER', 'ADMIN'],
    },
    {
      name: 'Tally Sync',
      path: '/tally-sync',
      icon: RefreshCcw,
      roles: ['MANAGER', 'ADMIN'],
    },
    {
      name: 'Reports',
      path: '/reports',
      icon: FileText,
      roles: ['MANAGER', 'ADMIN'],
    },
  ]
  
  const filteredNavItems = navItems.filter((item) =>
    // Demo-first: if user is missing for any reason, show everything
    item.roles.includes(user?.role || 'ADMIN')
  )
  
  return (
    <aside className="w-64 bg-white border-r border-gray-200 h-screen flex flex-col">
      {/* Logo */}
      <div className="p-6 border-b border-gray-200">
        <h1 className="text-xl font-bold text-gray-900">Operational ERP</h1>
        <p className="text-xs text-gray-600 mt-1">V H Agro Foods Pvt Ltd</p>
      </div>
      
      {/* Navigation */}
      <nav className="flex-1 p-4 space-y-1 overflow-y-auto">
        {filteredNavItems.map((item) => {
          const Icon = item.icon
          return (
            <NavLink
              key={item.path}
              to={item.path}
              className={({ isActive }) =>
                clsx(
                  'flex items-center gap-3 px-4 py-3 rounded-lg transition-colors',
                  isActive
                    ? 'bg-primary-50 text-primary-700 font-medium'
                    : 'text-gray-700 hover:bg-gray-50'
                )
              }
            >
              <Icon size={20} />
              <span>{item.name}</span>
            </NavLink>
          )
        })}
      </nav>
      
      {/* Settings */}
      {user?.role === 'ADMIN' && (
        <div className="p-4 border-t border-gray-200">
          <NavLink
            to="/settings"
            className="flex items-center gap-3 px-4 py-3 rounded-lg text-gray-700 hover:bg-gray-50 transition-colors"
          >
            <Settings size={20} />
            <span>Settings</span>
          </NavLink>
        </div>
      )}
    </aside>
  )
}

export default Sidebar
