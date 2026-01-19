import React from 'react';
import { format } from 'date-fns';
import { Factory, CheckCircle2 } from 'lucide-react';

/**
 * Latest Production Table
 * 
 * Shows recently completed production orders
 * With yield % indicator
 */
export default function LatestProductionTable({ data = [] }) {
  const getYieldBadge = (planned, actual) => {
    const yieldPercent = (actual / planned) * 100;
    
    if (yieldPercent >= 95) {
      return { color: 'text-secondary-600', text: `${yieldPercent.toFixed(1)}%` };
    } else if (yieldPercent >= 90) {
      return { color: 'text-accent-600', text: `${yieldPercent.toFixed(1)}%` };
    } else {
      return { color: 'text-danger-600', text: `${yieldPercent.toFixed(1)}%` };
    }
  };

  if (!data || data.length === 0) {
    return (
      <div className="text-center py-12 text-gray-500">
        <Factory size={48} className="mx-auto mb-4 opacity-30" />
        <p>No recent production</p>
      </div>
    );
  }

  return (
    <div className="overflow-hidden">
      <div className="overflow-x-auto custom-scrollbar">
        <table className="w-full text-sm">
          <thead>
            <tr className="border-b-2 border-gray-200">
              <th className="text-left py-3 px-2 font-semibold text-gray-700">Product</th>
              <th className="text-center py-3 px-2 font-semibold text-gray-700">Output</th>
              <th className="text-center py-3 px-2 font-semibold text-gray-700">Yield</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-gray-100">
            {data.map((order, index) => {
              const yield = getYieldBadge(order.planned_quantity, order.actual_quantity);
              return (
                <tr 
                  key={index}
                  className="hover:bg-gray-50 transition-colors"
                >
                  <td className="py-3 px-2">
                    <p className="font-medium text-gray-900 truncate">
                      {order.product_name}
                    </p>
                    <p className="text-xs text-gray-500">
                      {format(new Date(order.production_date), 'MMM dd, HH:mm')}
                    </p>
                  </td>
                  <td className="py-3 px-2 text-center">
                    <p className="font-bold text-gray-900">{order.actual_quantity}</p>
                    <p className="text-xs text-gray-500">of {order.planned_quantity}</p>
                  </td>
                  <td className="py-3 px-2">
                    <div className="flex items-center justify-center">
                      <span className={`font-bold ${yield.color}`}>
                        {yield.text}
                      </span>
                    </div>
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
