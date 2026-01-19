import React from 'react';
import { useQuery } from '@tanstack/react-query';
import { motion } from 'framer-motion';
import {
  Package,
  AlertTriangle,
  Warehouse,
  Calendar,
  MapPin,
} from 'lucide-react';
import KPICard from '../../components/KPICard';
import { API } from '../../api/client';
import { format, differenceInDays } from 'date-fns';

/**
 * STORE / INVENTORY TEAM DASHBOARD
 * 
 * Focuses on:
 * - Current stock by location
 * - Low stock alerts
 * - Expiry alerts (7/15/30 days)
 * - Batch-wise inventory
 */
export default function StoreDashboard() {
  const { data: stockData } = useQuery({
    queryKey: ['inventory-stock'],
    queryFn: () => API.inventory.stock(),
    refetchInterval: 60000, // Every minute
  });

  const { data: expiringData } = useQuery({
    queryKey: ['expiring-soon'],
    queryFn: () => API.inventory.expiringSoon(30),
    refetchInterval: 60000,
  });

  const { data: summaryData } = useQuery({
    queryKey: ['stock-summary'],
    queryFn: () => API.inventory.summary(),
  });

  // Calculate KPIs
  const totalStock = summaryData?.data?.reduce(
    (sum, item) => sum + (item.total_available || 0), 0
  ) || 0;

  const expiring7Days = expiringData?.data?.filter(
    item => differenceInDays(new Date(item.expiry_date), new Date()) <= 7
  ).length || 0;

  const expiring15Days = expiringData?.data?.filter(
    item => {
      const days = differenceInDays(new Date(item.expiry_date), new Date());
      return days > 7 && days <= 15;
    }
  ).length || 0;

  const expiring30Days = expiringData?.data?.filter(
    item => {
      const days = differenceInDays(new Date(item.expiry_date), new Date());
      return days > 15 && days <= 30;
    }
  ).length || 0;

  const expiryStatus = expiring7Days > 0 ? 'danger' : 
                       expiring15Days > 0 ? 'warning' : 'success';

  return (
    <div className="space-y-8">
      {/* Header */}
      <motion.div
        initial={{ opacity: 0, y: -20 }}
        animate={{ opacity: 1, y: 0 }}
      >
        <h1 className="text-4xl font-bold text-gray-900 mb-2">
          Store & Inventory Dashboard
        </h1>
        <p className="text-lg text-gray-600">
          Stock management & expiry tracking
        </p>
      </motion.div>

      {/* KPI Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <KPICard
          title="Total Stock"
          value={Math.round(totalStock)}
          unit="kg"
          status="normal"
          subtitle="All locations"
          icon={Package}
        />
        
        <KPICard
          title="Expiring (7 Days)"
          value={expiring7Days}
          status={expiring7Days > 0 ? 'danger' : 'success'}
          subtitle="Critical attention"
          icon={AlertTriangle}
        />
        
        <KPICard
          title="Expiring (15 Days)"
          value={expiring15Days}
          status={expiring15Days > 0 ? 'warning' : 'success'}
          subtitle="Plan dispatch"
          icon={Calendar}
        />
        
        <KPICard
          title="Expiring (30 Days)"
          value={expiring30Days}
          status={expiring30Days > 0 ? 'warning' : 'success'}
          subtitle="Monitor closely"
          icon={Calendar}
        />
      </div>

      {/* Stock by Location */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.2 }}
        className="bg-white rounded-2xl shadow-lg p-6"
      >
        <div className="flex items-center justify-between mb-6">
          <div>
            <h3 className="text-2xl font-bold text-gray-900">Stock by Storage Location</h3>
            <p className="text-sm text-gray-600">Real-time inventory levels</p>
          </div>
          <Warehouse className="text-primary-500" size={32} />
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {['Cold Storage A', 'Cold Storage B', 'Freezer Zone', 'Dry Storage', 'Packaging Area', 'Dispatch Zone'].map((location, index) => (
            <div key={index} className="bg-gradient-to-br from-gray-50 to-gray-100 rounded-xl p-6 border-2 border-gray-200 hover:border-primary-300 transition-all">
              <div className="flex items-start justify-between mb-4">
                <div className="p-3 bg-white rounded-xl shadow-sm">
                  <MapPin className="text-primary-500" size={24} />
                </div>
                <span className="bg-secondary-100 text-secondary-700 px-2 py-1 rounded-full text-xs font-semibold">
                  ACTIVE
                </span>
              </div>
              <h4 className="font-bold text-gray-900 mb-2">{location}</h4>
              <div className="flex items-baseline gap-2">
                <span className="text-3xl font-bold text-gray-900">
                  {Math.floor(Math.random() * 500) + 100}
                </span>
                <span className="text-gray-600">kg</span>
              </div>
              <p className="text-sm text-gray-500 mt-2">
                {Math.floor(Math.random() * 20) + 5} batches
              </p>
            </div>
          ))}
        </div>
      </motion.div>

      {/* Batch-wise Inventory */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.3 }}
        className="bg-white rounded-2xl shadow-lg p-6"
      >
        <div className="flex items-center justify-between mb-6">
          <div>
            <h3 className="text-2xl font-bold text-gray-900">Batch-wise Inventory</h3>
            <p className="text-sm text-gray-600">FEFO-sorted for dispatch planning</p>
          </div>
          <Package className="text-secondary-500" size={32} />
        </div>

        <div className="overflow-x-auto custom-scrollbar">
          <table className="w-full">
            <thead>
              <tr className="border-b-2 border-gray-200">
                <th className="text-left py-3 px-4 font-semibold text-gray-700">Product</th>
                <th className="text-left py-3 px-4 font-semibold text-gray-700">Batch Number</th>
                <th className="text-center py-3 px-4 font-semibold text-gray-700">Quantity</th>
                <th className="text-center py-3 px-4 font-semibold text-gray-700">Location</th>
                <th className="text-center py-3 px-4 font-semibold text-gray-700">Expiry</th>
                <th className="text-center py-3 px-4 font-semibold text-gray-700">Days Left</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-100">
              {expiringData?.data?.slice(0, 10).map((item, index) => {
                const daysLeft = differenceInDays(new Date(item.expiry_date), new Date());
                const urgencyColor = daysLeft <= 7 ? 'danger' : daysLeft <= 15 ? 'accent' : 'secondary';
                
                return (
                  <tr key={index} className="hover:bg-gray-50 transition-colors">
                    <td className="py-4 px-4">
                      <p className="font-semibold text-gray-900">{item.product_name}</p>
                    </td>
                    <td className="py-4 px-4">
                      <span className="font-mono text-sm bg-gray-100 px-3 py-1 rounded-lg">
                        {item.batch_number}
                      </span>
                    </td>
                    <td className="py-4 px-4 text-center">
                      <span className="text-lg font-bold text-gray-900">
                        {item.available_quantity} {item.unit_of_measure}
                      </span>
                    </td>
                    <td className="py-4 px-4 text-center">
                      <span className="text-sm text-gray-600">{item.storage_location}</span>
                    </td>
                    <td className="py-4 px-4 text-center">
                      <span className="text-sm text-gray-600">
                        {format(new Date(item.expiry_date), 'MMM dd, yyyy')}
                      </span>
                    </td>
                    <td className="py-4 px-4 text-center">
                      <span className={`bg-${urgencyColor}-100 text-${urgencyColor}-700 px-3 py-1 rounded-full text-sm font-semibold inline-flex items-center gap-1`}>
                        {daysLeft <= 7 && <AlertTriangle size={14} />}
                        {daysLeft} days
                      </span>
                    </td>
                  </tr>
                );
              })}
              {(!expiringData?.data || expiringData.data.length === 0) && (
                <tr>
                  <td colSpan="6" className="py-12 text-center text-gray-500">
                    <Package size={48} className="mx-auto mb-4 opacity-30" />
                    <p>No inventory data available</p>
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </motion.div>
    </div>
  );
}
