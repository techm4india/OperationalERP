import React from 'react';
import { format, differenceInDays } from 'date-fns';
import { AlertTriangle, Calendar } from 'lucide-react';

/**
 * Expiring Batches Table
 * 
 * Shows top 10 batches closest to expiry
 * Color-coded by urgency (7/15/30 days)
 */
export default function ExpiringBatchesTable({ data = [] }) {
  const getUrgencyBadge = (expiryDate) => {
    const daysLeft = differenceInDays(new Date(expiryDate), new Date());
    
    if (daysLeft <= 7) {
      return { color: 'bg-danger-100 text-danger-700', text: `${daysLeft}d`, icon: true };
    } else if (daysLeft <= 15) {
      return { color: 'bg-accent-100 text-accent-700', text: `${daysLeft}d`, icon: true };
    } else {
      return { color: 'bg-gray-100 text-gray-700', text: `${daysLeft}d`, icon: false };
    }
  };

  if (!data || data.length === 0) {
    return (
      <div className="text-center py-12 text-gray-500">
        <Calendar size={48} className="mx-auto mb-4 opacity-30" />
        <p>No expiring batches</p>
        <p className="text-sm">All stock is fresh!</p>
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
              <th className="text-left py-3 px-2 font-semibold text-gray-700">Batch</th>
              <th className="text-center py-3 px-2 font-semibold text-gray-700">Expiry</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-gray-100">
            {data.map((batch, index) => {
              const urgency = getUrgencyBadge(batch.expiry_date);
              return (
                <tr 
                  key={index}
                  className="hover:bg-gray-50 transition-colors"
                >
                  <td className="py-3 px-2">
                    <p className="font-medium text-gray-900 truncate">
                      {batch.product_name}
                    </p>
                    <p className="text-xs text-gray-500">
                      {batch.available_quantity} {batch.unit_of_measure}
                    </p>
                  </td>
                  <td className="py-3 px-2">
                    <span className="font-mono text-xs bg-gray-100 px-2 py-1 rounded">
                      {batch.batch_number}
                    </span>
                  </td>
                  <td className="py-3 px-2">
                    <div className="flex items-center justify-center gap-1">
                      <span className={`px-2 py-1 rounded-full text-xs font-semibold flex items-center gap-1 ${urgency.color}`}>
                        {urgency.icon && <AlertTriangle size={12} />}
                        {urgency.text}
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
