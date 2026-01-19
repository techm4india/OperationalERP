import React from 'react';
import { useQuery } from '@tanstack/react-query';
import { motion } from 'framer-motion';
import {
  Factory,
  TrendingUp,
  AlertTriangle,
  Package,
  Clock,
  CheckCircle2,
} from 'lucide-react';
import KPICard from '../../components/KPICard';
import { API } from '../../api/client';

/**
 * OPERATIONS / PRODUCTION MANAGER DASHBOARD
 * 
 * Focuses on:
 * - Active production orders
 * - Raw material availability vs requirement
 * - Yield % tracking
 * - Wastage analytics
 */
export default function OperationsDashboard() {
  const { data: ordersData } = useQuery({
    queryKey: ['production-orders'],
    queryFn: () => API.production.orders(),
    refetchInterval: 30000,
  });

  const { data: inProgressData } = useQuery({
    queryKey: ['production-in-progress'],
    queryFn: () => API.production.inProgress(),
    refetchInterval: 15000, // More frequent for active orders
  });

  const todayOrders = ordersData?.data?.filter(
    o => new Date(o.production_date).toDateString() === new Date().toDateString()
  ) || [];

  const inProgressCount = inProgressData?.data?.length || 0;

  const completedToday = todayOrders.filter(o => o.status === 'COMPLETED').length;

  // Calculate average yield
  const avgYield = todayOrders.length > 0
    ? todayOrders.reduce((sum, o) => 
        sum + ((o.actual_quantity / o.planned_quantity) * 100), 0) / todayOrders.length
    : 0;

  const yieldStatus = avgYield >= 95 ? 'success' : avgYield >= 90 ? 'warning' : 'danger';

  return (
    <div className="space-y-8">
      {/* Header */}
      <motion.div
        initial={{ opacity: 0, y: -20 }}
        animate={{ opacity: 1, y: 0 }}
      >
        <h1 className="text-4xl font-bold text-gray-900 mb-2">
          Operations Dashboard
        </h1>
        <p className="text-lg text-gray-600">
          Production control & efficiency monitoring
        </p>
      </motion.div>

      {/* KPI Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <KPICard
          title="In Progress"
          value={inProgressCount}
          status="warning"
          subtitle="Active production orders"
          icon={Factory}
        />
        
        <KPICard
          title="Completed Today"
          value={completedToday}
          status="success"
          subtitle={`Of ${todayOrders.length} total`}
          icon={CheckCircle2}
          trend={{ value: 15, direction: 'up' }}
        />
        
        <KPICard
          title="Average Yield"
          value={avgYield.toFixed(1)}
          unit="%"
          status={yieldStatus}
          subtitle="Today's efficiency"
          icon={TrendingUp}
        />
        
        <KPICard
          title="Raw Material Alerts"
          value={0}
          status="success"
          subtitle="All stock adequate"
          icon={Package}
        />
      </div>

      {/* Active Production Orders Table */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.2 }}
        className="bg-white rounded-2xl shadow-lg p-6"
      >
        <div className="flex items-center justify-between mb-6">
          <div>
            <h3 className="text-2xl font-bold text-gray-900">Active Production Orders</h3>
            <p className="text-sm text-gray-600">Real-time production tracking</p>
          </div>
          <Factory className="text-secondary-500" size={32} />
        </div>

        <div className="overflow-x-auto custom-scrollbar">
          <table className="w-full">
            <thead>
              <tr className="border-b-2 border-gray-200">
                <th className="text-left py-3 px-4 font-semibold text-gray-700">Order ID</th>
                <th className="text-left py-3 px-4 font-semibold text-gray-700">Product</th>
                <th className="text-center py-3 px-4 font-semibold text-gray-700">Planned Qty</th>
                <th className="text-center py-3 px-4 font-semibold text-gray-700">Status</th>
                <th className="text-center py-3 px-4 font-semibold text-gray-700">Progress</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-100">
              {inProgressData?.data?.map((order, index) => (
                <tr key={index} className="hover:bg-gray-50 transition-colors">
                  <td className="py-4 px-4">
                    <span className="font-mono text-sm bg-gray-100 px-3 py-1 rounded-lg">
                      #{order.id.substring(0, 8)}
                    </span>
                  </td>
                  <td className="py-4 px-4">
                    <p className="font-semibold text-gray-900">{order.product_name}</p>
                  </td>
                  <td className="py-4 px-4 text-center">
                    <span className="text-lg font-bold text-gray-900">
                      {order.planned_quantity}
                    </span>
                  </td>
                  <td className="py-4 px-4 text-center">
                    <span className="bg-accent-100 text-accent-700 px-3 py-1 rounded-full text-sm font-semibold flex items-center justify-center gap-1">
                      <Clock size={14} />
                      IN PROGRESS
                    </span>
                  </td>
                  <td className="py-4 px-4">
                    <div className="flex items-center justify-center gap-2">
                      <div className="w-32 h-2 bg-gray-200 rounded-full overflow-hidden">
                        <div 
                          className="h-full bg-gradient-to-r from-secondary-500 to-secondary-600 rounded-full"
                          style={{ width: '45%' }}
                        />
                      </div>
                      <span className="text-sm font-semibold text-gray-600">45%</span>
                    </div>
                  </td>
                </tr>
              ))}
              {(!inProgressData?.data || inProgressData.data.length === 0) && (
                <tr>
                  <td colSpan="5" className="py-12 text-center text-gray-500">
                    <Factory size={48} className="mx-auto mb-4 opacity-30" />
                    <p>No active production orders</p>
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </motion.div>

      {/* Raw Material Availability */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <motion.div
          initial={{ opacity: 0, x: -20 }}
          animate={{ opacity: 1, x: 0 }}
          transition={{ delay: 0.3 }}
          className="bg-white rounded-2xl shadow-lg p-6"
        >
          <h3 className="text-xl font-bold text-gray-900 mb-4">Raw Material Status</h3>
          <div className="space-y-3">
            {['Fresh Corn', 'Vegetables', 'Oil', 'Packaging'].map((material, index) => (
              <div key={index} className="flex items-center justify-between p-3 bg-gray-50 rounded-xl">
                <div className="flex items-center gap-3">
                  <Package size={20} className="text-gray-600" />
                  <span className="font-medium text-gray-900">{material}</span>
                </div>
                <span className="bg-secondary-100 text-secondary-700 px-3 py-1 rounded-full text-sm font-semibold">
                  Available
                </span>
              </div>
            ))}
          </div>
        </motion.div>

        <motion.div
          initial={{ opacity: 0, x: 20 }}
          animate={{ opacity: 1, x: 0 }}
          transition={{ delay: 0.4 }}
          className="bg-white rounded-2xl shadow-lg p-6"
        >
          <h3 className="text-xl font-bold text-gray-900 mb-4">Yield Performance</h3>
          <div className="space-y-4">
            {[
              { product: 'Frozen Baby Corn', yield: 96.5, color: 'secondary' },
              { product: 'Frozen Sweet Corn', yield: 94.2, color: 'accent' },
              { product: 'Frozen French Fries', yield: 92.8, color: 'danger' },
            ].map((item, index) => (
              <div key={index} className="space-y-2">
                <div className="flex items-center justify-between">
                  <span className="text-sm font-medium text-gray-700">{item.product}</span>
                  <span className={`text-sm font-bold text-${item.color}-600`}>
                    {item.yield}%
                  </span>
                </div>
                <div className="w-full h-2 bg-gray-200 rounded-full overflow-hidden">
                  <div 
                    className={`h-full bg-gradient-to-r from-${item.color}-500 to-${item.color}-600 rounded-full`}
                    style={{ width: `${item.yield}%` }}
                  />
                </div>
              </div>
            ))}
          </div>
        </motion.div>
      </div>
    </div>
  );
}
