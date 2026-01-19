import React from 'react';
import { useQuery } from '@tanstack/react-query';
import {
  PieChart,
  Pie,
  Cell,
  ResponsiveContainer,
  Tooltip,
  Legend,
} from 'recharts';
import { API } from '../../api/client';

/**
 * Stock by Category Chart
 * 
 * Pie/Donut chart showing finished goods distribution
 * Color-coded by product type
 */
export default function StockByCategoryChart() {
  const { data, isLoading } = useQuery({
    queryKey: ['stock-by-category'],
    queryFn: () => API.dashboard.stockByCategory(),
  });

  if (isLoading) {
    return (
      <div className="h-80 flex items-center justify-center">
        <div className="animate-spin h-12 w-12 border-4 border-primary-500 border-t-transparent rounded-full" />
      </div>
    );
  }

  // Mock data for demo (replace with real data)
  const chartData = data?.data || [
    { name: 'Frozen Baby Corn', value: 2400, color: '#2FBF71' },
    { name: 'Frozen Sweet Corn', value: 1800, color: '#F59E0B' },
    { name: 'Frozen French Fries', value: 1200, color: '#EF4444' },
    { name: 'Frozen Spring Rolls', value: 950, color: '#3B82F6' },
    { name: 'Frozen Samosas', value: 800, color: '#8B5CF6' },
    { name: 'Mixed Vegetables', value: 600, color: '#EC4899' },
  ];

  const COLORS = chartData.map(item => item.color);

  const CustomTooltip = ({ active, payload }) => {
    if (active && payload && payload.length) {
      const total = chartData.reduce((sum, item) => sum + item.value, 0);
      const percent = ((payload[0].value / total) * 100).toFixed(1);
      return (
        <div className="bg-white border-2 border-gray-200 rounded-xl p-4 shadow-xl">
          <p className="text-sm font-semibold text-gray-900 mb-2">{payload[0].name}</p>
          <div className="space-y-1">
            <p className="text-sm flex items-center gap-2">
              <span 
                className="w-3 h-3 rounded-full" 
                style={{ backgroundColor: payload[0].payload.color }}
              />
              Stock: <span className="font-bold">{payload[0].value} units</span>
            </p>
            <p className="text-xs text-gray-600 mt-2 pt-2 border-t">
              Share: <span className="font-bold">{percent}%</span>
            </p>
          </div>
        </div>
      );
    }
    return null;
  };

  const renderCustomLabel = (entry) => {
    const total = chartData.reduce((sum, item) => sum + item.value, 0);
    const percent = ((entry.value / total) * 100).toFixed(0);
    return `${percent}%`;
  };

  return (
    <div className="h-80">
      <ResponsiveContainer width="100%" height="100%">
        <PieChart>
          <Pie
            data={chartData}
            cx="50%"
            cy="50%"
            labelLine={false}
            label={renderCustomLabel}
            outerRadius={100}
            innerRadius={60}
            fill="#8884d8"
            dataKey="value"
            animationBegin={0}
            animationDuration={800}
          >
            {chartData.map((entry, index) => (
              <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
            ))}
          </Pie>
          <Tooltip content={<CustomTooltip />} />
          <Legend 
            verticalAlign="bottom" 
            height={36}
            iconType="circle"
            formatter={(value, entry) => (
              <span className="text-sm text-gray-700">{value}</span>
            )}
          />
        </PieChart>
      </ResponsiveContainer>
    </div>
  );
}
