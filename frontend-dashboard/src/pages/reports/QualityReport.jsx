import React from 'react';
import { useQuery } from '@tanstack/react-query';
import { motion } from 'framer-motion';
import { ClipboardCheck, FileSpreadsheet, FileText, CheckCircle2, XCircle } from 'lucide-react';
import { format } from 'date-fns';
import { API } from '../../api/client';
import toast from 'react-hot-toast';

export default function QualityReport() {
  const { data: qcData } = useQuery({
    queryKey: ['qc-report'],
    queryFn: () => API.quality.checks(),
  });

  const checks = qcData?.data || [];
  const passCount = checks.filter(c => c.qc_result === 'PASS').length;
  const failCount = checks.filter(c => c.qc_result === 'FAIL').length;
  const passRate = checks.length > 0 ? ((passCount / checks.length) * 100).toFixed(1) : 0;

  return (
    <div className="space-y-8">
      <motion.div initial={{ opacity: 0, y: -20 }} animate={{ opacity: 1, y: 0 }} className="flex items-start justify-between">
        <div>
          <h1 className="text-4xl font-bold text-gray-900 mb-2 flex items-center gap-3">
            <ClipboardCheck size={40} className="text-primary-500" />
            Quality Report
          </h1>
          <p className="text-lg text-gray-600">Pass / Fail Summary • QC History per Batch</p>
        </div>
        <div className="flex gap-3">
          <button onClick={() => toast.success('Exporting...')} className="bg-secondary-500 text-white px-6 py-3 rounded-xl font-semibold shadow-lg flex items-center gap-2">
            <FileSpreadsheet size={20} />
            Export Excel
          </button>
        </div>
      </motion.div>

      <div className="grid grid-cols-3 gap-6">
        {[
          { label: 'Total Checks', value: checks.length, icon: ClipboardCheck, color: 'primary' },
          { label: 'Passed', value: passCount, icon: CheckCircle2, color: 'secondary' },
          { label: 'Failed', value: failCount, icon: XCircle, color: 'danger' },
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

      <div className="bg-white rounded-2xl shadow-lg p-6">
        <div className="text-center mb-8">
          <p className="text-6xl font-bold text-secondary-600 mb-2">{passRate}%</p>
          <p className="text-xl text-gray-600">Overall Pass Rate</p>
        </div>
      </div>

      <div className="bg-white rounded-2xl shadow-lg overflow-hidden">
        <table className="w-full">
          <thead className="bg-gray-50">
            <tr>
              <th className="text-left py-4 px-6 font-semibold">Product</th>
              <th className="text-left py-4 px-6 font-semibold">Batch</th>
              <th className="text-center py-4 px-6 font-semibold">Result</th>
              <th className="text-left py-4 px-6 font-semibold">Remarks</th>
              <th className="text-center py-4 px-6 font-semibold">Checked By</th>
              <th className="text-center py-4 px-6 font-semibold">Date</th>
            </tr>
          </thead>
          <tbody className="divide-y">
            {checks.map((check, index) => (
              <tr key={index} className="hover:bg-gray-50">
                <td className="py-4 px-6 font-semibold">{check.product_name}</td>
                <td className="py-4 px-6">
                  <span className="font-mono text-sm bg-gray-100 px-2 py-1 rounded">{check.batch_number}</span>
                </td>
                <td className="py-4 px-6 text-center">
                  {check.qc_result === 'PASS' ? (
                    <span className="bg-secondary-100 text-secondary-700 px-3 py-1 rounded-full text-sm font-semibold flex items-center justify-center gap-1">
                      <CheckCircle2 size={14} />
                      PASS
                    </span>
                  ) : (
                    <span className="bg-danger-100 text-danger-700 px-3 py-1 rounded-full text-sm font-semibold flex items-center justify-center gap-1">
                      <XCircle size={14} />
                      FAIL
                    </span>
                  )}
                </td>
                <td className="py-4 px-6 text-sm text-gray-600">{check.remarks || '-'}</td>
                <td className="py-4 px-6 text-center text-sm">{check.checked_by_username}</td>
                <td className="py-4 px-6 text-center text-sm">{format(new Date(check.checked_at), 'MMM dd, yyyy')}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
