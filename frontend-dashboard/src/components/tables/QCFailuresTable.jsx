import React from 'react';
import { format } from 'date-fns';
import { XCircle, AlertTriangle } from 'lucide-react';

/**
 * QC Failures Table
 * 
 * Shows batches that failed quality checks
 * With failure reasons
 */
export default function QCFailuresTable({ data = [] }) {
  const getReasonBadge = (reason) => {
    const reasonLower = reason?.toLowerCase() || '';
    
    if (reasonLower.includes('contamination')) {
      return { color: 'bg-danger-100 text-danger-700', icon: AlertTriangle };
    } else if (reasonLower.includes('packaging')) {
      return { color: 'bg-accent-100 text-accent-700', icon: AlertTriangle };
    } else {
      return { color: 'bg-gray-100 text-gray-700', icon: XCircle };
    }
  };

  if (!data || data.length === 0) {
    return (
      <div className="text-center py-12 text-gray-500">
        <XCircle size={48} className="mx-auto mb-4 opacity-30" />
        <p>No QC failures</p>
        <p className="text-sm text-secondary-600 font-medium">Perfect quality! ✓</p>
      </div>
    );
  }

  return (
    <div className="overflow-hidden">
      <div className="overflow-x-auto custom-scrollbar">
        <table className="w-full text-sm">
          <thead>
            <tr className="border-b-2 border-gray-200">
              <th className="text-left py-3 px-2 font-semibold text-gray-700">Batch</th>
              <th className="text-left py-3 px-2 font-semibold text-gray-700">Reason</th>
              <th className="text-center py-3 px-2 font-semibold text-gray-700">Date</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-gray-100">
            {data.map((check, index) => {
              const reason = getReasonBadge(check.remarks);
              const ReasonIcon = reason.icon;
              
              return (
                <tr 
                  key={index}
                  className="hover:bg-gray-50 transition-colors"
                >
                  <td className="py-3 px-2">
                    <p className="font-medium text-gray-900">
                      {check.product_name}
                    </p>
                    <span className="font-mono text-xs bg-gray-100 px-2 py-1 rounded">
                      {check.batch_number}
                    </span>
                  </td>
                  <td className="py-3 px-2">
                    <span className={`inline-flex items-center gap-1 px-2 py-1 rounded-full text-xs font-medium ${reason.color}`}>
                      <ReasonIcon size={12} />
                      {check.remarks || 'Not specified'}
                    </span>
                  </td>
                  <td className="py-3 px-2 text-center text-xs text-gray-600">
                    {format(new Date(check.checked_at), 'MMM dd')}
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
