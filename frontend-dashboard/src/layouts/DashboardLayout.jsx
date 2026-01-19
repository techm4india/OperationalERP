import React, { useState } from 'react';
import { Outlet, Link, useLocation, useNavigate } from 'react-router-dom';
import { motion, AnimatePresence } from 'framer-motion';
import {
  LayoutDashboard,
  Package,
  Factory,
  ClipboardCheck,
  FileText,
  Bell,
  User,
  LogOut,
  Menu,
  X,
  ChevronRight,
  Settings,
} from 'lucide-react';
import { useAuthStore } from '../store/authStore';
import { cn } from '../utils/cn';

/**
 * Dashboard Layout - Beautiful, Professional ERP Interface
 * 
 * Features:
 * - Collapsible sidebar with beautiful animations
 * - Role-based navigation
 * - Active state indicators
 * - User profile dropdown
 * - Real-time notification badge
 */
export default function DashboardLayout() {
  const [sidebarOpen, setSidebarOpen] = useState(true);
  const [profileOpen, setProfileOpen] = useState(false);
  const location = useLocation();
  const navigate = useNavigate();
  const { user, logout } = useAuthStore();

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  // Navigation items based on role
  const navigation = [
    {
      name: 'CEO Dashboard',
      href: '/ceo',
      icon: LayoutDashboard,
      roles: ['MANAGER', 'ADMIN'],
      color: 'text-primary-500',
      bgHover: 'hover:bg-primary-50',
    },
    {
      name: 'Operations',
      href: '/operations',
      icon: Factory,
      roles: ['PRODUCTION_USER', 'MANAGER', 'ADMIN'],
      color: 'text-secondary-500',
      bgHover: 'hover:bg-secondary-50',
    },
    {
      name: 'Store & Inventory',
      href: '/store',
      icon: Package,
      roles: ['STORE_USER', 'MANAGER', 'ADMIN'],
      color: 'text-accent-500',
      bgHover: 'hover:bg-accent-50',
    },
  ];

  const reports = [
    { name: 'Inventory Report', href: '/reports/inventory', icon: Package },
    { name: 'Production Report', href: '/reports/production', icon: Factory },
    { name: 'Quality Report', href: '/reports/quality', icon: ClipboardCheck },
    { name: 'Dispatch Report', href: '/reports/dispatch', icon: FileText },
    { name: 'Tally Sync Report', href: '/reports/tally-sync', icon: Settings },
  ];

  const isActive = (path) => location.pathname === path || location.pathname.startsWith(path);

  const NavItem = ({ item, isSubItem = false }) => {
    const active = isActive(item.href);
    const Icon = item.icon;

    return (
      <Link
        to={item.href}
        className={cn(
          'group flex items-center gap-3 px-4 py-3 rounded-xl transition-all duration-200',
          isSubItem ? 'pl-12 text-sm' : 'text-base',
          active
            ? 'bg-gradient-to-r from-primary-500 to-primary-600 text-white shadow-lg'
            : `text-gray-700 ${item.bgHover || 'hover:bg-gray-100'}`,
          !sidebarOpen && !isSubItem && 'justify-center px-3'
        )}
      >
        <Icon
          size={isSubItem ? 18 : 22}
          className={cn(
            'flex-shrink-0',
            active ? 'text-white' : item.color || 'text-gray-500 group-hover:text-gray-700'
          )}
        />
        {sidebarOpen && (
          <span className={cn('font-medium', active && 'font-semibold')}>
            {item.name}
          </span>
        )}
        {active && sidebarOpen && !isSubItem && (
          <motion.div
            layoutId="activeIndicator"
            className="ml-auto w-2 h-2 rounded-full bg-white"
          />
        )}
      </Link>
    );
  };

  return (
    <div className="flex h-screen bg-gray-50">
      {/* Sidebar */}
      <motion.aside
        initial={false}
        animate={{ width: sidebarOpen ? 280 : 80 }}
        className="bg-white border-r border-gray-200 flex flex-col shadow-xl"
      >
        {/* Logo & Toggle */}
        <div className="h-20 flex items-center justify-between px-4 border-b border-gray-200">
          {sidebarOpen && (
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              className="flex items-center gap-3"
            >
              <div className="w-10 h-10 bg-gradient-to-br from-primary-500 to-primary-600 rounded-xl flex items-center justify-center shadow-lg">
                <Factory className="text-white" size={24} />
              </div>
              <div>
                <h1 className="text-lg font-bold text-gray-900">OperationalERP</h1>
                <p className="text-xs text-gray-500">V H Agro Foods</p>
              </div>
            </motion.div>
          )}
          <button
            onClick={() => setSidebarOpen(!sidebarOpen)}
            className="p-2 rounded-lg hover:bg-gray-100 transition-colors"
          >
            {sidebarOpen ? <X size={20} /> : <Menu size={20} />}
          </button>
        </div>

        {/* Navigation */}
        <nav className="flex-1 overflow-y-auto p-4 space-y-2 custom-scrollbar">
          {/* Dashboards */}
          <div className="mb-6">
            {sidebarOpen && (
              <h3 className="text-xs font-semibold text-gray-500 uppercase tracking-wider px-4 mb-2">
                Dashboards
              </h3>
            )}
            {navigation
              .filter((item) => !item.roles || item.roles.includes(user?.role))
              .map((item) => (
                <NavItem key={item.name} item={item} />
              ))}
          </div>

          {/* Reports */}
          {(user?.role === 'MANAGER' || user?.role === 'ADMIN') && (
            <div className="mb-6">
              {sidebarOpen && (
                <h3 className="text-xs font-semibold text-gray-500 uppercase tracking-wider px-4 mb-2">
                  Reports
                </h3>
              )}
              {reports.map((item) => (
                <NavItem key={item.name} item={item} isSubItem />
              ))}
            </div>
          )}

          {/* Alerts */}
          <Link
            to="/alerts"
            className={cn(
              'flex items-center gap-3 px-4 py-3 rounded-xl transition-all',
              isActive('/alerts')
                ? 'bg-gradient-to-r from-danger-500 to-danger-600 text-white shadow-lg'
                : 'text-gray-700 hover:bg-gray-100',
              !sidebarOpen && 'justify-center px-3'
            )}
          >
            <div className="relative">
              <Bell size={22} />
              <span className="absolute -top-1 -right-1 w-3 h-3 bg-danger-500 rounded-full border-2 border-white animate-pulse" />
            </div>
            {sidebarOpen && <span className="font-medium">Alerts</span>}
          </Link>
        </nav>

        {/* User Profile */}
        <div className="border-t border-gray-200 p-4">
          <div
            className={cn(
              'flex items-center gap-3 p-3 rounded-xl hover:bg-gray-100 cursor-pointer transition-all',
              !sidebarOpen && 'justify-center'
            )}
            onClick={() => setProfileOpen(!profileOpen)}
          >
            <div className="w-10 h-10 bg-gradient-to-br from-secondary-500 to-secondary-600 rounded-full flex items-center justify-center text-white font-bold">
              {user?.username?.charAt(0).toUpperCase()}
            </div>
            {sidebarOpen && (
              <div className="flex-1">
                <p className="text-sm font-semibold text-gray-900">{user?.username}</p>
                <p className="text-xs text-gray-500">{user?.role}</p>
              </div>
            )}
            {sidebarOpen && (
              <ChevronRight
                size={16}
                className={cn(
                  'transition-transform text-gray-400',
                  profileOpen && 'rotate-90'
                )}
              />
            )}
          </div>

          {/* Profile Dropdown */}
          <AnimatePresence>
            {profileOpen && sidebarOpen && (
              <motion.div
                initial={{ opacity: 0, height: 0 }}
                animate={{ opacity: 1, height: 'auto' }}
                exit={{ opacity: 0, height: 0 }}
                className="mt-2 space-y-1"
              >
                <button
                  onClick={handleLogout}
                  className="w-full flex items-center gap-2 px-4 py-2 text-sm text-danger-600 hover:bg-danger-50 rounded-lg transition-colors"
                >
                  <LogOut size={16} />
                  <span>Logout</span>
                </button>
              </motion.div>
            )}
          </AnimatePresence>
        </div>
      </motion.aside>

      {/* Main Content */}
      <main className="flex-1 overflow-auto">
        {/* Top Bar */}
        <header className="h-20 bg-white border-b border-gray-200 flex items-center justify-between px-8 shadow-sm">
          <div>
            <h2 className="text-2xl font-bold text-gray-900">
              Welcome back, {user?.username}! 👋
            </h2>
            <p className="text-sm text-gray-600">
              {new Date().toLocaleDateString('en-US', {
                weekday: 'long',
                year: 'numeric',
                month: 'long',
                day: 'numeric',
              })}
            </p>
          </div>

          {/* Quick Actions */}
          <div className="flex items-center gap-4">
            <Link
              to="/alerts"
              className="relative p-3 hover:bg-gray-100 rounded-xl transition-colors"
            >
              <Bell size={24} className="text-gray-600" />
              <span className="absolute top-2 right-2 w-2 h-2 bg-danger-500 rounded-full animate-pulse" />
            </Link>
          </div>
        </header>

        {/* Page Content */}
        <div className="p-8">
          <Outlet />
        </div>
      </main>
    </div>
  );
}
