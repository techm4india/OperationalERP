import React from 'react';
import { motion } from 'framer-motion';
import { TrendingUp, TrendingDown, AlertCircle } from 'lucide-react';
import { cn } from '../utils/cn';

/**
 * KPI Card Component - Beautiful, Animated, Executive-Friendly
 * 
 * Features:
 * - Gradient backgrounds based on status
 * - Animated counters
 * - Trend indicators
 * - Click-through actions
 */
export default function KPICard({
  title,
  value,
  unit = '',
  status = 'normal', // normal, success, warning, danger
  trend = null, // { value: 5, direction: 'up' }
  subtitle = '',
  icon: Icon,
  onClick,
  loading = false,
}) {
  const getGradient = () => {
    switch (status) {
      case 'success':
        return 'gradient-success';
      case 'warning':
        return 'gradient-warning';
      case 'danger':
        return 'gradient-danger';
      default:
        return 'gradient-primary';
    }
  };

  const getStatusColor = () => {
    switch (status) {
      case 'success':
        return 'from-secondary-500 to-secondary-600';
      case 'warning':
        return 'from-accent-500 to-accent-600';
      case 'danger':
        return 'from-danger-500 to-danger-600';
      default:
        return 'from-primary-500 to-primary-600';
    }
  };

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      whileHover={{ scale: 1.02, y: -5 }}
      transition={{ duration: 0.3 }}
      className={cn(
        'relative overflow-hidden rounded-2xl p-6 text-white shadow-lg',
        'cursor-pointer transition-all duration-300',
        'hover:shadow-2xl',
        onClick && 'cursor-pointer'
      )}
      onClick={onClick}
      style={{
        background: `linear-gradient(135deg, ${
          status === 'success' ? '#2FBF71 0%, #27a862 100%' :
          status === 'warning' ? '#F59E0B 0%, #d97706 100%' :
          status === 'danger' ? '#EF4444 0%, #dc2626 100%' :
          '#0A2540 0%, #1a3a5f 100%'
        })`,
      }}
    >
      {/* Background Pattern */}
      <div className="absolute top-0 right-0 opacity-10">
        {Icon && <Icon size={120} strokeWidth={1} />}
      </div>

      {/* Content */}
      <div className="relative z-10">
        {/* Title */}
        <p className="text-sm font-medium text-white/80 uppercase tracking-wide mb-2">
          {title}
        </p>

        {/* Value */}
        <div className="flex items-baseline gap-2 mb-2">
          {loading ? (
            <div className="h-12 w-32 bg-white/20 rounded animate-pulse" />
          ) : (
            <>
              <motion.h2
                className="text-5xl font-bold"
                initial={{ scale: 0.5 }}
                animate={{ scale: 1 }}
                transition={{ type: 'spring', stiffness: 200 }}
              >
                {typeof value === 'number' ? value.toLocaleString() : value}
              </motion.h2>
              {unit && (
                <span className="text-xl text-white/90 font-medium">{unit}</span>
              )}
            </>
          )}
        </div>

        {/* Trend & Subtitle */}
        <div className="flex items-center justify-between">
          {subtitle && (
            <p className="text-sm text-white/70">{subtitle}</p>
          )}
          
          {trend && (
            <div className={cn(
              'flex items-center gap-1 px-2 py-1 rounded-full text-xs font-semibold',
              'bg-white/20 backdrop-blur-sm'
            )}>
              {trend.direction === 'up' ? (
                <TrendingUp size={14} />
              ) : (
                <TrendingDown size={14} />
              )}
              <span>{Math.abs(trend.value)}%</span>
            </div>
          )}
        </div>

        {/* Alert Pulse for Danger Status */}
        {status === 'danger' && (
          <div className="absolute top-4 right-4">
            <div className="relative">
              <AlertCircle size={24} className="text-white animate-pulse" />
              <span className="absolute top-0 right-0 h-3 w-3 bg-white rounded-full animate-ping" />
            </div>
          </div>
        )}
      </div>
    </motion.div>
  );
}
