import React from 'react';
import { useQuery } from '@tanstack/react-query';
import { motion } from 'framer-motion';
import { RefreshCcw, CheckCircle2, XCircle, Clock } from 'lucide-react';
import { format } from 'date-fns';
import { API } from '../../api/client';

export default function TallySyncReport() {
  const { data: syncData } = useQuery({
    queryKey: ['tally-sync-report'],
    queryFn: () => API.workflows.tallySyncQueue(),
  });

  const syncs = syncData?.data || [];
  const pending = syncs.filter(s => s.status === 'PENDING').length;
  const success = syncs.filter(s => s.status === 'SUCCESS').length;
  const failed = syncs.filter(s => s.status === 'FAILED').length;

  return (
    <div className="space-y-8">
      <motion.div initial={{ opacity: 0, y: -20 }} animate={{ opacity: 1, y: 0 }}>
        <h1 className="text-4xl font-bold text-gray-900 mb-2 flex items-center gap-3">
          <RefreshCcw size={40} className="text-primary-500" />
          Tally Sync Report
        </h1>
        <p className="text-lg text-gray-600">Pending / Failed / Successful Syncs • ERP vs Tally Voucher Numbers</p>
      </motion.div>

      <div className="grid grid-cols-3 gap-6">
        {[
          { label: 'Pending', value: pending, icon: Clock, color: 'accent' },
          { label: 'Success', value: success, icon: CheckCircle2, color: 'secondary' },
          { label: 'Failed', value: failed, icon: XCircle, color: 'danger' },
        ].map((stat, index) => (
          <div key={index} className={`bg-gradient-to-br from-${stat.color}-500 to-${stat.color}-600 text-white rounded-2xl shadow-lg p-6`}>
            <div className="flex items-center justify-between mb-2">
              <p className="text-sm font-medium text-white/80 uppercase">{stat.label}</p>
              <stat.icon size={24} />
            </div>
            <p className="text-4xl font-bold">{stat.value}</p>
          </div>
        ))}
      </div>

      <div className="bg-white rounded-2xl shadow-lg overflow-hidden">
        <table className="w-full">
          <thead className="bg-gray-50">
            <tr>
              <th className="text-left py-4 px-6 font-semibold">ERP Reference ID</th>
              <th className="text-left py-4 px-6 font-semibold">Event Type</th>
              <th className="text-center py-4 px-6 font-semibold">Status</th>
              <th className="text-center py-4 px-6 font-semibold">Retry Count</th>
              <th className="text-center py-4 px-6 font-semibold">Created At</th>
            </tr>
          </thead>
          <tbody className="divide-y">
            {syncs.map((sync, index) => (
              <tr key={index} className="hover:bg-gray-50">
                <td className="py-4 px-6">
                  <span className="font-mono text-sm bg-gray-100 px-2 py-1 rounded">{sync.erp_reference_id}</span>
                </td>
                <td className="py-4 px-6 font-semibold">{sync.event_type}</td>
                <td className="py-4 px-6 text-center">
                  <span className={`px-3 py-1 rounded-full text-xs font-semibold ${
                    sync.status === 'SUCCESS' ? 'bg-secondary-100 text-secondary-700' :
                    sync.status === 'PENDING' ? 'bg-accent-100 text-accent-700' :
                    'bg-danger-100 text-danger-700'
                  }`}>
                    {sync.status}
                  </span>
                </td>
                <td className="py-4 px-6 text-center">{sync.retry_count}</td>
                <td className="py-4 px-6 text-center text-sm">{format(new Date(sync.created_at), 'MMM dd, HH:mm')}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
