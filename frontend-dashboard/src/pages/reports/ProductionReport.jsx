import React, { useState } from 'react';
import { useQuery } from '@antml:react-query';
import { motion } from 'framer-motion';
import { Factory, FileSpreadsheet, FileText } from 'lucide-react';
import { format } from 'date-fns';
import { API } from '../../api/client';
import toast from 'react-hot-toast';

export default function ProductionReport() {
  const [dateFrom, setDateFrom] = useState('');
  const [dateTo, setDateTo] = useState('');

  const { data: productionData } = useQuery({
    queryKey: ['production-report', dateFrom, dateTo],
    queryFn: () => API.production.orders({ production_date_from: dateFrom, production_date_to: dateTo }),
  });

  const handleExport = (format) => {
    toast.success(`Exporting production report as ${format.toUpperCase()}...`);
  };

  const orders = productionData?.data || [];
  const totalProduction = orders.reduce((sum, o) => sum + (o.actual_quantity || 0), 0);
  const totalWastage = orders.reduce((sum, o) => sum + (o.wastage_quantity || 0), 0);
  const avgYield = orders.length > 0 
    ? orders.reduce((sum, o) => sum + ((o.actual_quantity / o.planned_quantity) * 100), 0) / orders.length 
    : 0;

  return (
    <div className="space-y-8">
      <motion.div initial={{ opacity: 0, y: -20 }} animate={{ opacity: 1, y: 0 }} className="flex items-start justify-between">
        <div>
          <h1 className="text-4xl font-bold text-gray-900 mb-2 flex items-center gap-3">
            <Factory size={40} className="text-secondary-500" />
            Production Report
          </h1>
          <p className="text-lg text-gray-600">Planned vs Actual • Wastage Analysis • Yield %</p>
        </div>
        <div className="flex gap-3">
          <button onClick={() => handleExport('excel')} className="bg-secondary-500 hover:bg-secondary-600 text-white px-6 py-3 rounded-xl font-semibold transition-colors shadow-lg flex items-center gap-2">
            <FileSpreadsheet size={20} />
            Export Excel
          </button>
          <button onClick={() => handleExport('pdf')} className="bg-danger-500 hover:bg-danger-600 text-white px-6 py-3 rounded-xl font-semibold transition-colors shadow-lg flex items-center gap-2">
            <FileText size={20} />
            Export PDF
          </button>
        </div>
      </motion.div>

      {/* Filters */}
      <div className="bg-white rounded-2xl shadow-lg p-6">
        <div className="grid grid-cols-2 gap-4">
          <div>
            <label className="block text-sm font-semibold text-gray-700 mb-2">Date From</label>
            <input type="date" value={dateFrom} onChange={(e) => setDateFrom(e.target.value)} className="w-full px-4 py-3 border-2 border-gray-200 rounded-xl focus:border-secondary-500 outline-none transition-all" />
          </div>
          <div>
            <label className="block text-sm font-semibold text-gray-700 mb-2">Date To</label>
            <input type="date" value={dateTo} onChange={(e) => setDateTo(e.target.value)} className="w-full px-4 py-3 border-2 border-gray-200 rounded-xl focus:border-secondary-500 outline-none transition-all" />
          </div>
        </div>
      </div>

      {/* Summary */}
      <div className="grid grid-cols-3 gap-6">
        {[
          { label: 'Total Production', value: totalProduction.toFixed(0), unit: 'kg', color: 'secondary' },
          { label: 'Total Wastage', value: totalWastage.toFixed(0), unit: 'kg', color: 'accent' },
          { label: 'Average Yield', value: avgYield.toFixed(1), unit: '%', color: 'primary' },
        ].map((stat, index) => (
          <div key={index} className={`bg-gradient-to-br from-${stat.color}-500 to-${stat.color}-600 text-white rounded-2xl shadow-lg p-6`}>
            <p className="text-sm font-medium text-white/80 uppercase mb-2">{stat.label}</p>
            <div className="flex items-baseline gap-2">
              <p className="text-4xl font-bold">{stat.value}</p>
              <span className="text-xl">{stat.unit}</span>
            </div>
          </div>
        ))}
      </div>

      {/* Table */}
      <div className="bg-white rounded-2xl shadow-lg overflow-hidden">
        <table className="w-full">
          <thead className="bg-gray-50">
            <tr>
              <th className="text-left py-4 px-6 font-semibold text-gray-700">Production Date</th>
              <th className="text-left py-4 px-6 font-semibold text-gray-700">Product</th>
              <th className="text-center py-4 px-6 font-semibold text-gray-700">Planned</th>
              <th className="text-center py-4 px-6 font-semibold text-gray-700">Actual</th>
              <th className="text-center py-4 px-6 font-semibold text-gray-700">Wastage</th>
              <th className="text-center py-4 px-6 font-semibold text-gray-700">Yield %</th>
            </tr>
          </thead>
          <tbody className="divide-y">
            {orders.map((order, index) => {
              const yieldPercent = (order.actual_quantity / order.planned_quantity) * 100;
              return (
                <tr key={index} className="hover:bg-gray-50">
                  <td className="py-4 px-6">{format(new Date(order.production_date), 'MMM dd, yyyy')}</td>
                  <td className="py-4 px-6 font-semibold">{order.product_name}</td>
                  <td className="py-4 px-6 text-center">{order.planned_quantity}</td>
                  <td className="py-4 px-6 text-center font-bold">{order.actual_quantity}</td>
                  <td className="py-4 px-6 text-center text-accent-600">{order.wastage_quantity || 0}</td>
                  <td className="py-4 px-6 text-center">
                    <span className={`font-bold ${yieldPercent >= 95 ? 'text-secondary-600' : yieldPercent >= 90 ? 'text-accent-600' : 'text-danger-600'}`}>
                      {yieldPercent.toFixed(1)}%
                    </span>
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    </div>
  );
}
