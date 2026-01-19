import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { motion } from 'framer-motion';
import { Factory, Lock, User, ArrowRight } from 'lucide-react';
import toast from 'react-hot-toast';
import { useAuthStore } from '../store/authStore';
import { API } from '../api/client';

/**
 * Login Page - Beautiful, Modern, Secure
 * 
 * Features:
 * - Stunning gradient design
 * - Smooth animations
 * - Demo credentials helper
 * - Role-based login
 */
export default function LoginPage() {
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate();
  const { login } = useAuthStore();

  const handleLogin = async (e) => {
    e.preventDefault();
    setLoading(true);

    try {
      const response = await API.auth.login({ username, password });
      const { access, refresh, user } = response.data;

      login(user, access);
      toast.success(`Welcome back, ${user.username}!`);
      navigate('/');
    } catch (error) {
      toast.error('Invalid credentials. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const demoLogin = (role) => {
    // Demo credentials
    const demoAccounts = {
      ceo: { username: 'admin', password: 'admin123' },
      operations: { username: 'production', password: 'production123' },
      store: { username: 'store', password: 'store123' },
    };

    const account = demoAccounts[role];
    setUsername(account.username);
    setPassword(account.password);
    toast.success(`Demo credentials loaded for ${role.toUpperCase()}`);
  };

  return (
    <div className="min-h-screen flex">
      {/* Left Side - Branding */}
      <motion.div
        initial={{ opacity: 0, x: -50 }}
        animate={{ opacity: 1, x: 0 }}
        transition={{ duration: 0.6 }}
        className="hidden lg:flex lg:w-1/2 bg-gradient-to-br from-primary-600 via-primary-500 to-secondary-500 p-12 flex-col justify-between text-white relative overflow-hidden"
      >
        {/* Background Pattern */}
        <div className="absolute inset-0 opacity-10">
          <div className="absolute top-20 left-20 w-64 h-64 bg-white rounded-full blur-3xl" />
          <div className="absolute bottom-20 right-20 w-96 h-96 bg-white rounded-full blur-3xl" />
        </div>

        <div className="relative z-10">
          <div className="flex items-center gap-4 mb-8">
            <div className="w-16 h-16 bg-white/20 backdrop-blur-xl rounded-2xl flex items-center justify-center shadow-2xl">
              <Factory size={36} />
            </div>
            <div>
              <h1 className="text-3xl font-bold">OperationalERP</h1>
              <p className="text-white/80">V H Agro Foods Pvt Ltd</p>
            </div>
          </div>

          <div className="space-y-6 mt-16">
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.3 }}
            >
              <h2 className="text-5xl font-bold mb-4">
                Real-Time Factory
                <br />
                Intelligence
              </h2>
              <p className="text-xl text-white/80">
                Track production, monitor quality, and manage
                <br />
                your frozen food operations in real-time.
              </p>
            </motion.div>

            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              transition={{ delay: 0.6 }}
              className="flex gap-8 mt-12"
            >
              {[
                { label: 'Daily Production', value: '1,200 kg' },
                { label: 'Active Batches', value: '24' },
                { label: 'QC Pass Rate', value: '98.5%' },
              ].map((stat, index) => (
                <div key={index} className="bg-white/10 backdrop-blur-xl rounded-2xl p-4">
                  <p className="text-3xl font-bold">{stat.value}</p>
                  <p className="text-sm text-white/70">{stat.label}</p>
                </div>
              ))}
            </motion.div>
          </div>
        </div>

        <motion.p
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 0.9 }}
          className="text-white/60 text-sm relative z-10"
        >
          © 2026 OperationalERP. Built for food manufacturing excellence.
        </motion.p>
      </motion.div>

      {/* Right Side - Login Form */}
      <motion.div
        initial={{ opacity: 0, x: 50 }}
        animate={{ opacity: 1, x: 0 }}
        transition={{ duration: 0.6 }}
        className="flex-1 flex items-center justify-center p-8 bg-gray-50"
      >
        <div className="w-full max-w-md">
          <div className="bg-white rounded-3xl shadow-2xl p-10">
            {/* Logo for mobile */}
            <div className="lg:hidden flex items-center gap-3 mb-8">
              <div className="w-12 h-12 bg-gradient-to-br from-primary-500 to-primary-600 rounded-xl flex items-center justify-center">
                <Factory className="text-white" size={28} />
              </div>
              <div>
                <h1 className="text-xl font-bold text-gray-900">OperationalERP</h1>
                <p className="text-xs text-gray-500">Factory Dashboard</p>
              </div>
            </div>

            <div className="mb-8">
              <h2 className="text-3xl font-bold text-gray-900 mb-2">Welcome Back</h2>
              <p className="text-gray-600">Sign in to access your dashboard</p>
            </div>

            <form onSubmit={handleLogin} className="space-y-6">
              {/* Username */}
              <div>
                <label className="block text-sm font-semibold text-gray-700 mb-2">
                  Username
                </label>
                <div className="relative">
                  <User className="absolute left-4 top-1/2 transform -translate-y-1/2 text-gray-400" size={20} />
                  <input
                    type="text"
                    value={username}
                    onChange={(e) => setUsername(e.target.value)}
                    className="w-full pl-12 pr-4 py-3 border-2 border-gray-200 rounded-xl focus:border-primary-500 focus:ring-4 focus:ring-primary-100 outline-none transition-all"
                    placeholder="Enter your username"
                    required
                  />
                </div>
              </div>

              {/* Password */}
              <div>
                <label className="block text-sm font-semibold text-gray-700 mb-2">
                  Password
                </label>
                <div className="relative">
                  <Lock className="absolute left-4 top-1/2 transform -translate-y-1/2 text-gray-400" size={20} />
                  <input
                    type="password"
                    value={password}
                    onChange={(e) => setPassword(e.target.value)}
                    className="w-full pl-12 pr-4 py-3 border-2 border-gray-200 rounded-xl focus:border-primary-500 focus:ring-4 focus:ring-primary-100 outline-none transition-all"
                    placeholder="Enter your password"
                    required
                  />
                </div>
              </div>

              {/* Submit Button */}
              <motion.button
                whileHover={{ scale: 1.02 }}
                whileTap={{ scale: 0.98 }}
                type="submit"
                disabled={loading}
                className="w-full bg-gradient-to-r from-primary-500 to-primary-600 text-white py-4 rounded-xl font-semibold text-lg shadow-lg hover:shadow-xl transition-all flex items-center justify-center gap-2 disabled:opacity-50 disabled:cursor-not-allowed"
              >
                {loading ? (
                  <div className="w-6 h-6 border-3 border-white border-t-transparent rounded-full animate-spin" />
                ) : (
                  <>
                    <span>Sign In</span>
                    <ArrowRight size={20} />
                  </>
                )}
              </motion.button>
            </form>

            {/* Demo Credentials */}
            <div className="mt-8 pt-8 border-t border-gray-200">
              <p className="text-sm text-gray-600 mb-4 text-center font-medium">
                Quick Demo Access
              </p>
              <div className="grid grid-cols-3 gap-2">
                {[
                  { role: 'ceo', label: 'CEO', color: 'from-primary-500 to-primary-600' },
                  { role: 'operations', label: 'Operations', color: 'from-secondary-500 to-secondary-600' },
                  { role: 'store', label: 'Store', color: 'from-accent-500 to-accent-600' },
                ].map((demo) => (
                  <button
                    key={demo.role}
                    onClick={() => demoLogin(demo.role)}
                    className={`bg-gradient-to-r ${demo.color} text-white px-3 py-2 rounded-lg text-sm font-medium hover:shadow-lg transition-all`}
                  >
                    {demo.label}
                  </button>
                ))}
              </div>
            </div>
          </div>
        </div>
      </motion.div>
    </div>
  );
}
