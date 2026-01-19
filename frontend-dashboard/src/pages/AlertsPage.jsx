import React, { useState } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { motion, AnimatePresence } from 'framer-motion';
import {
  Bell,
  AlertTriangle,
  XCircle,
  Clock,
  Package,
  CheckCircle2,
  X,
} from 'lucide-react';
import { format } from 'date-fns';
import toast from 'react-hot-toast';
import { API } from '../api/client';

/**
 * ALERT & NOTIFICATION PAGE
 * 
 * Alert Types:
 * 1. Expiry Alert (30/15/7 days)
 * 2. Low Stock Alert
 * 3. QC Failed Alert
 * 4. Production Wastage Above Threshold
 * 5. Tally Sync Failure Alert
 * 
 * Features:
 * - Non-spammy
 * - Acknowledgeable
 * - Stored history
 * - No auto-dismiss
 */
export default function AlertsPage() {
  const [filter, setFilter] = useState('all'); // all, critical, warning, info
  const queryClient = useQueryClient();

  // Fetch alerts (mocked for now - will integrate with backend)
  const { data: alertsData, isLoading } = useQuery({
    queryKey: ['alerts', filter],
    queryFn: async () => {
      // Mock alerts - replace with real API call
      return {
        data: [
          {
            id: 1,
            type: 'EXPIRY_7_DAYS',
            severity: 'critical',
            title: 'Batch Expiring in 3 Days',
            message: 'Frozen Baby Corn - Batch #BC20240115 expires on Jan 22, 2026',
            timestamp: new Date(),
            acknowledged: false,
            icon: AlertTriangle,
            product: 'Frozen Baby Corn',
            batch: 'BC20240115',
          },
          {
            id: 2,
            type: 'QC_FAILED',
            severity: 'critical',
            title: 'QC Failed - Batch Blocked',
            message: 'Frozen Spring Rolls - Batch #SR20240118 failed packaging integrity check',
            timestamp: new Date(Date.now() - 3600000),
            acknowledged: false,
            icon: XCircle,
            product: 'Frozen Spring Rolls',
            batch: 'SR20240118',
          },
          {
            id: 3,
            type: 'TALLY_SYNC_FAILED',
            severity: 'warning',
            title: 'Tally Sync Failed',
            message: '3 vouchers pending sync - Retry in progress',
            timestamp: new Date(Date.now() - 7200000),
            acknowledged: false,
            icon: Clock,
          },
          {
            id: 4,
            type: 'LOW_STOCK',
            severity: 'warning',
            title: 'Low Stock Alert',
            message: 'Packaging Material - Current stock below minimum threshold',
            timestamp: new Date(Date.now() - 10800000),
            acknowledged: true,
            icon: Package,
          },
          {
            id: 5,
            type: 'EXPIRY_15_DAYS',
            severity: 'info',
            title: 'Batch Expiring in 12 Days',
            message: 'Frozen Sweet Corn - Batch #SC20240110 expires on Jan 31, 2026',
            timestamp: new Date(Date.now() - 14400000),
            acknowledged: true,
            icon: AlertTriangle,
          },
        ],
      };
    },
    refetchInterval: 30000,
  });

  const acknowledgeAlert = (alertId) => {
    // Mock mutation - replace with real API call
    toast.success('Alert acknowledged');
    queryClient.invalidateQueries(['alerts']);
  };

  const getSeverityColor = (severity) => {
    switch (severity) {
      case 'critical':
        return {
          bg: 'bg-danger-50',
          border: 'border-danger-200',
          icon: 'text-danger-600',
          badge: 'bg-danger-100 text-danger-700',
        };
      case 'warning':
        return {
          bg: 'bg-accent-50',
          border: 'border-accent-200',
          icon: 'text-accent-600',
          badge: 'bg-accent-100 text-accent-700',
        };
      case 'info':
        return {
          bg: 'bg-primary-50',
          border: 'border-primary-200',
          icon: 'text-primary-600',
          badge: 'bg-primary-100 text-primary-700',
        };
      default:
        return {
          bg: 'bg-gray-50',
          border: 'border-gray-200',
          icon: 'text-gray-600',
          badge: 'bg-gray-100 text-gray-700',
        };
    }
  };

  const alerts = alertsData?.data || [];
  const filteredAlerts = filter === 'all' 
    ? alerts 
    : alerts.filter(a => a.severity === filter);

  const unacknowledgedCount = alerts.filter(a => !a.acknowledged).length;
  const criticalCount = alerts.filter(a => a.severity === 'critical' && !a.acknowledged).length;

  return (
    <div className="space-y-8">
      {/* Header */}
      <motion.div
        initial={{ opacity: 0, y: -20 }}
        animate={{ opacity: 1, y: 0 }}
        className="flex items-start justify-between"
      >
        <div>
          <h1 className="text-4xl font-bold text-gray-900 mb-2 flex items-center gap-3">
            <Bell size={40} className="text-danger-500" />
            Alerts & Notifications
          </h1>
          <p className="text-lg text-gray-600">
            {unacknowledgedCount} unacknowledged alerts 
            {criticalCount > 0 && (
              <span className="text-danger-600 font-semibold"> • {criticalCount} critical</span>
            )}
          </p>
        </div>

        {/* Filter Buttons */}
        <div className="flex gap-2">
          {[
            { label: 'All', value: 'all', color: 'primary' },
            { label: 'Critical', value: 'critical', color: 'danger' },
            { label: 'Warning', value: 'warning', color: 'accent' },
            { label: 'Info', value: 'info', color: 'secondary' },
          ].map((filterOption) => (
            <button
              key={filterOption.value}
              onClick={() => setFilter(filterOption.value)}
              className={`px-4 py-2 rounded-xl font-semibold text-sm transition-all ${
                filter === filterOption.value
                  ? `bg-${filterOption.color}-500 text-white shadow-lg`
                  : 'bg-white text-gray-700 hover:bg-gray-100'
              }`}
            >
              {filterOption.label}
            </button>
          ))}
        </div>
      </motion.div>

      {/* Summary Cards */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        {[
          {
            title: 'Critical Alerts',
            count: criticalCount,
            icon: AlertTriangle,
            color: 'danger',
          },
          {
            title: 'Warnings',
            count: alerts.filter(a => a.severity === 'warning' && !a.acknowledged).length,
            icon: Clock,
            color: 'accent',
          },
          {
            title: 'Acknowledged',
            count: alerts.filter(a => a.acknowledged).length,
            icon: CheckCircle2,
            color: 'secondary',
          },
        ].map((stat, index) => (
          <motion.div
            key={index}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: index * 0.1 }}
            className={`bg-white rounded-2xl shadow-lg p-6 border-2 border-${stat.color}-200`}
          >
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-gray-600 mb-1">{stat.title}</p>
                <p className="text-4xl font-bold text-gray-900">{stat.count}</p>
              </div>
              <div className={`p-4 bg-${stat.color}-100 rounded-2xl`}>
                <stat.icon className={`text-${stat.color}-600`} size={32} />
              </div>
            </div>
          </motion.div>
        ))}
      </div>

      {/* Alerts List */}
      <div className="space-y-4">
        <AnimatePresence mode="popLayout">
          {filteredAlerts.map((alert, index) => {
            const Icon = alert.icon;
            const colors = getSeverityColor(alert.severity);

            return (
              <motion.div
                key={alert.id}
                initial={{ opacity: 0, x: -20 }}
                animate={{ opacity: 1, x: 0 }}
                exit={{ opacity: 0, x: 20 }}
                transition={{ delay: index * 0.05 }}
                className={`bg-white rounded-2xl shadow-lg border-2 ${colors.border} overflow-hidden ${
                  alert.acknowledged ? 'opacity-60' : ''
                }`}
              >
                <div className="flex items-start gap-4 p-6">
                  {/* Icon */}
                  <div className={`p-4 ${colors.bg} rounded-2xl flex-shrink-0`}>
                    <Icon className={colors.icon} size={28} />
                  </div>

                  {/* Content */}
                  <div className="flex-1">
                    <div className="flex items-start justify-between mb-2">
                      <div>
                        <h3 className="text-xl font-bold text-gray-900 mb-1">
                          {alert.title}
                        </h3>
                        <p className="text-gray-700">{alert.message}</p>
                      </div>
                      <span className={`px-3 py-1 rounded-full text-xs font-semibold uppercase ${colors.badge}`}>
                        {alert.severity}
                      </span>
                    </div>

                    <div className="flex items-center gap-4 mt-4">
                      <span className="text-sm text-gray-500 flex items-center gap-1">
                        <Clock size={14} />
                        {format(alert.timestamp, 'MMM dd, yyyy HH:mm')}
                      </span>
                      
                      {alert.product && (
                        <span className="text-sm text-gray-600">
                          Product: <span className="font-semibold">{alert.product}</span>
                        </span>
                      )}
                      
                      {alert.batch && (
                        <span className="text-sm text-gray-600 font-mono bg-gray-100 px-2 py-1 rounded">
                          {alert.batch}
                        </span>
                      )}
                    </div>
                  </div>

                  {/* Action Button */}
                  {!alert.acknowledged && (
                    <motion.button
                      whileHover={{ scale: 1.05 }}
                      whileTap={{ scale: 0.95 }}
                      onClick={() => acknowledgeAlert(alert.id)}
                      className="bg-secondary-500 hover:bg-secondary-600 text-white px-6 py-3 rounded-xl font-semibold transition-colors shadow-lg flex items-center gap-2"
                    >
                      <CheckCircle2 size={18} />
                      Acknowledge
                    </motion.button>
                  )}

                  {alert.acknowledged && (
                    <div className="text-secondary-600 flex items-center gap-2 font-semibold">
                      <CheckCircle2 size={20} />
                      Acknowledged
                    </div>
                  )}
                </div>

                {/* Pulse indicator for unacknowledged critical alerts */}
                {!alert.acknowledged && alert.severity === 'critical' && (
                  <div className="absolute top-0 left-0 w-full h-1 bg-danger-500">
                    <div className="h-full bg-danger-600 animate-pulse" />
                  </div>
                )}
              </motion.div>
            );
          })}
        </AnimatePresence>

        {filteredAlerts.length === 0 && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            className="bg-white rounded-2xl shadow-lg p-12 text-center"
          >
            <CheckCircle2 size={64} className="mx-auto mb-4 text-secondary-500" />
            <h3 className="text-2xl font-bold text-gray-900 mb-2">All Clear!</h3>
            <p className="text-gray-600">No alerts matching this filter</p>
          </motion.div>
        )}
      </div>
    </div>
  );
}
