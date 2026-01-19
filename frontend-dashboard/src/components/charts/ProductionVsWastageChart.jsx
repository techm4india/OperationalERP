import React from 'react';
import { useQuery } from '@tanstack/react-query';
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from 'recharts';
import { API } from '../../api/client';

/**
 * Production vs Wastage Chart
 * 
 * Shows 7-day trend of production output vs wastage
 * Helps identify efficiency issues
 */
export default function ProductionVsWastageChart({ days = 7 }) {
  const { data, isLoading } = useQuery({
    queryKey: ['production-wastage', days],
    queryFn: () => API.dashboard.productionVsWastage(days),
  });

  if (isLoading) {
    return (
      <div className="h-80 flex items-center justify-center">
        <div className="animate-spin h-12 w-12 border-4 border-primary-500 border-t-transparent rounded-full" />
      </div>
    );
  }

  // Mock data for demo (replace with real data from API)
  const chartData = data?.data || [
    { date: 'Mon', production: 1200, wastage: 80 },
    { date: 'Tue', production: 1350, wastage: 95 },
    { date: 'Wed', production: 1180, wastage: 70 },
    { date: 'Thu', production: 1420, wastage: 110 },
    { date: 'Fri', production: 1380, wastage: 85 },
    { date: 'Sat', production: 1250, wastage: 75 },
    { date: 'Sun', production: 1100, wastage: 60 },
  ];

  const CustomTooltip = ({ active, payload }) => {
    if (active && payload && payload.length) {
      const wastagePercent = ((payload[1].value / payload[0].value) * 100).toFixed(1);
      return (
        <div className="bg-white border-2 border-gray-200 rounded-xl p-4 shadow-xl">
          <p className="text-sm font-semibold text-gray-900 mb-2">{payload[0].payload.date}</p>
          <div className="space-y-1">
            <p className="text-sm text-secondary-600 flex items-center gap-2">
              <span className="w-3 h-3 bg-secondary-500 rounded-full" />
              Production: <span className="font-bold">{payload[0].value} kg</span>
            </p>
            <p className="text-sm text-accent-600 flex items-center gap-2">
              <span className="w-3 h-3 bg-accent-500 rounded-full" />
              Wastage: <span className="font-bold">{payload[1].value} kg</span>
            </p>
            <p className="text-xs text-gray-600 mt-2 pt-2 border-t">
              Wastage Rate: <span className="font-bold">{wastagePercent}%</span>
            </p>
          </div>
        </div>
      );
    }
    return null;
  };

  return (
    <ResponsiveContainer width="100%" height={320}>
      <BarChart data={chartData} margin={{ top: 20, right: 20, left: 0, bottom: 20 }}>
        <defs>
          <linearGradient id="productionGradient" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor="#2FBF71" stopOpacity={0.9} />
            <stop offset="100%" stopColor="#27a862" stopOpacity={0.7} />
          </linearGradient>
          <linearGradient id="wastageGradient" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor="#F59E0B" stopOpacity={0.9} />
            <stop offset="100%" stopColor="#d97706" stopOpacity={0.7} />
          </linearGradient>
        </defs>
        <CartesianGrid strokeDasharray="3 3" stroke="#e5e7eb" />
        <XAxis 
          dataKey="date" 
          tick={{ fill: '#6b7280', fontSize: 12 }}
          axisLine={{ stroke: '#d1d5db' }}
        />
        <YAxis 
          tick={{ fill: '#6b7280', fontSize: 12 }}
          axisLine={{ stroke: '#d1d5db' }}
          label={{ value: 'Quantity (kg)', angle: -90, position: 'insideLeft', fill: '#6b7280' }}
        />
        <Tooltip content={<CustomTooltip />} cursor={{ fill: 'rgba(0,0,0,0.05)' }} />
        <Legend 
          wrapperStyle={{ paddingTop: '20px' }}
          iconType="circle"
        />
        <Bar 
          dataKey="production" 
          fill="url(#productionGradient)" 
          radius={[8, 8, 0, 0]}
          name="Production Output"
        />
        <Bar 
          dataKey="wastage" 
          fill="url(#wastageGradient)" 
          radius={[8, 8, 0, 0]}
          name="Wastage"
        />
      </BarChart>
    </ResponsiveContainer>
  );
}
