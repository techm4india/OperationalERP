import React from 'react';
import { useQuery } from '@tanstack/react-query';
import { motion } from 'framer-motion';
import {
  Package,
  PackageCheck,
  AlertTriangle,
  Factory,
  XCircle,
  RefreshCcw,
  TrendingUp,
  Calendar,
} from 'lucide-react';
import KPICard from '../../components/KPICard';
import ProductionVsWastageChart from '../../components/charts/ProductionVsWastageChart';
import StockByCategoryChart from '../../components/charts/StockByCategoryChart';
import ExpiringBatchesTable from '../../components/tables/ExpiringBatchesTable';
import LatestProductionTable from '../../components/tables/LatestProductionTable';
import QCFailuresTable from '../../components/tables/QCFailuresTable';
import { API } from '../../api/client';

/**
 * CEO / DIRECTOR DASHBOARD
 * 
 * Answers in 30 seconds:
 * "What is happening in the factory right now, and where is the risk?"
 * 
 * Features:
 * - Real-time KPIs (auto-refresh every 30s)
 * - Visual risk indicators (Green/Orange/Red)
 * - Simple, meaningful charts
 * - Top 10 critical items
 * - Read-only, executive-friendly
 */
export default function CEODashboard() {
  // Fetch real-time dashboard data
  const { data: inventoryData, isLoading: inventoryLoading } = useQuery({
    queryKey: ['inventory-summary'],
    queryFn: () => API.inventory.summary(),
    refetchInterval: 30000, // Auto-refresh every 30 seconds
  });

  const { data: productionData, isLoading: productionLoading } = useQuery({
    queryKey: ['production-today'],
    queryFn: () => API.production.orders({ 
      production_date: new Date().toISOString().split('T')[0] 
    }),
    refetchInterval: 30000,
  });

  const { data: expiringData } = useQuery({
    queryKey: ['expiring-batches'],
    queryFn: () => API.inventory.expiringSoon(30),
    refetchInterval: 60000, // Every minute
  });

  const { data: qcData } = useQuery({
    queryKey: ['qc-failures'],
    queryFn: () => API.quality.checks({ qc_result: 'FAIL' }),
    refetchInterval: 60000,
  });

  const { data: tallySyncData } = useQuery({
    queryKey: ['tally-sync-stats'],
    queryFn: () => API.workflows.tallySyncStats(),
    refetchInterval: 60000,
  });

  // Calculate KPIs from data
  const totalRawStock = inventoryData?.data?.reduce((sum, item) => 
    sum + (item.total_available || 0), 0) || 0;

  const expiringCount = expiringData?.data?.length || 0;
  const expiringStatus = expiringCount === 0 ? 'success' : 
                        expiringCount < 5 ? 'warning' : 'danger';

  const todayProduction = productionData?.data?.filter(
    o => o.status === 'COMPLETED'
  ).reduce((sum, o) => sum + (o.actual_quantity || 0), 0) || 0;

  const qcFailedCount = qcData?.data?.length || 0;
  const qcStatus = qcFailedCount === 0 ? 'success' : 
                  qcFailedCount < 3 ? 'warning' : 'danger';

  const pendingTallySync = tallySyncData?.data?.pending || 0;
  const tallyStatus = pendingTallySync === 0 ? 'success' :
                     pendingTallySync < 5 ? 'warning' : 'danger';

  return (
    <div className="space-y-8">
      {/* Header */}
      <motion.div
        initial={{ opacity: 0, y: -20 }}
        animate={{ opacity: 1, y: 0 }}
      >
        <h1 className="text-4xl font-bold text-gray-900 mb-2">
          CEO Dashboard
        </h1>
        <p className="text-lg text-gray-600">
          Real-time operational overview • Last updated: {new Date().toLocaleTimeString()}
        </p>
      </motion.div>

      {/* KPI Cards - Top Priority */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-6 gap-6">
        <KPICard
          title="Raw Material Stock"
          value={Math.round(totalRawStock)}
          unit="kg"
          status="normal"
          subtitle="Total inventory"
          icon={Package}
          loading={inventoryLoading}
        />
        
        <KPICard
          title="Finished Goods"
          value={0} // Will be calculated from finished goods data
          unit="units"
          status="success"
          subtitle="Ready to dispatch"
          icon={PackageCheck}
        />
        
        <KPICard
          title="Expiring Soon"
          value={expiringCount}
          status={expiringStatus}
          subtitle="Next 30 days"
          icon={AlertTriangle}
          trend={expiringCount > 5 ? { value: 20, direction: 'up' } : null}
        />
        
        <KPICard
          title="Today's Production"
          value={Math.round(todayProduction)}
          unit="units"
          status="success"
          subtitle="Completed today"
          icon={Factory}
          trend={{ value: 12, direction: 'up' }}
          loading={productionLoading}
        />
        
        <KPICard
          title="QC Failed"
          value={qcFailedCount}
          status={qcStatus}
          subtitle="Blocked batches"
          icon={XCircle}
        />
        
        <KPICard
          title="Tally Sync Pending"
          value={pendingTallySync}
          status={tallyStatus}
          subtitle="Finance queue"
          icon={RefreshCcw}
        />
      </div>

      {/* Charts Section */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Production vs Wastage */}
        <motion.div
          initial={{ opacity: 0, x: -20 }}
          animate={{ opacity: 1, x: 0 }}
          transition={{ delay: 0.2 }}
          className="bg-white rounded-2xl shadow-lg p-6"
        >
          <div className="flex items-center justify-between mb-6">
            <div>
              <h3 className="text-xl font-bold text-gray-900">Production vs Wastage</h3>
              <p className="text-sm text-gray-600">Last 7 days</p>
            </div>
            <TrendingUp className="text-secondary-500" size={32} />
          </div>
          <ProductionVsWastageChart />
        </motion.div>

        {/* Stock by Category */}
        <motion.div
          initial={{ opacity: 0, x: 20 }}
          animate={{ opacity: 1, x: 0 }}
          transition={{ delay: 0.3 }}
          className="bg-white rounded-2xl shadow-lg p-6"
        >
          <div className="flex items-center justify-between mb-6">
            <div>
              <h3 className="text-xl font-bold text-gray-900">Finished Goods Stock</h3>
              <p className="text-sm text-gray-600">By product category</p>
            </div>
            <Package className="text-primary-500" size={32} />
          </div>
          <StockByCategoryChart />
        </motion.div>
      </div>

      {/* Critical Tables */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Expiring Batches */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.4 }}
          className="bg-white rounded-2xl shadow-lg p-6"
        >
          <div className="flex items-center gap-3 mb-4">
            <div className="p-3 bg-accent-100 rounded-xl">
              <Calendar className="text-accent-600" size={24} />
            </div>
            <div>
              <h3 className="text-lg font-bold text-gray-900">Top 10 Expiring Batches</h3>
              <p className="text-sm text-gray-600">Action required</p>
            </div>
          </div>
          <ExpiringBatchesTable data={expiringData?.data?.slice(0, 10)} />
        </motion.div>

        {/* Latest Production */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.5 }}
          className="bg-white rounded-2xl shadow-lg p-6"
        >
          <div className="flex items-center gap-3 mb-4">
            <div className="p-3 bg-secondary-100 rounded-xl">
              <Factory className="text-secondary-600" size={24} />
            </div>
            <div>
              <h3 className="text-lg font-bold text-gray-900">Latest Production</h3>
              <p className="text-sm text-gray-600">Recent completions</p>
            </div>
          </div>
          <LatestProductionTable data={productionData?.data?.slice(0, 10)} />
        </motion.div>

        {/* QC Failures */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.6 }}
          className="bg-white rounded-2xl shadow-lg p-6"
        >
          <div className="flex items-center gap-3 mb-4">
            <div className="p-3 bg-danger-100 rounded-xl">
              <XCircle className="text-danger-600" size={24} />
            </div>
            <div>
              <h3 className="text-lg font-bold text-gray-900">QC Failures</h3>
              <p className="text-sm text-gray-600">Blocked batches</p>
            </div>
          </div>
          <QCFailuresTable data={qcData?.data?.slice(0, 10)} />
        </motion.div>
      </div>

      {/* Real-time Update Indicator */}
      <motion.div
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        className="fixed bottom-6 right-6 bg-secondary-500 text-white px-4 py-2 rounded-full shadow-lg flex items-center gap-2"
      >
        <div className="w-2 h-2 bg-white rounded-full animate-pulse" />
        <span className="text-sm font-medium">Live Dashboard</span>
      </motion.div>
    </div>
  );
}
