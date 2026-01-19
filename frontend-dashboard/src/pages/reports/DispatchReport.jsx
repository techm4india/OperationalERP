import React from 'react';
import { motion } from 'framer-motion';
import { FileText, Truck } from 'lucide-react';

export default function DispatchReport() {
  return (
    <div className="space-y-8">
      <motion.div initial={{ opacity: 0, y: -20 }} animate={{ opacity: 1, y: 0 }}>
        <h1 className="text-4xl font-bold text-gray-900 mb-2 flex items-center gap-3">
          <Truck size={40} className="text-accent-500" />
          Dispatch & Sales Movement Report
        </h1>
        <p className="text-lg text-gray-600">Product • Batch • Quantity • Dispatch Date • Tally Reference</p>
      </motion.div>
      <div className="bg-white rounded-2xl shadow-lg p-12 text-center">
        <FileText size={64} className="mx-auto mb-4 text-gray-300" />
        <p className="text-gray-600">Dispatch report integration coming soon...</p>
      </div>
    </div>
  );
}
