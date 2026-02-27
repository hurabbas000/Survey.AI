import React, { useState } from 'react';
import { Link, Navigate } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext.tsx';
import toast from 'react-hot-toast';

const Login: React.FC = () => {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const { login, user } = useAuth();

  if (user) {
    return <Navigate to="/dashboard" replace />;
  }

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsLoading(true);

    try {
      await login(email, password);
      toast.success('Login successful!');
    } catch (error: any) {
      toast.error(error.response?.data?.detail || 'Login failed');
    } finally {
      setIsLoading(false);
    }
  };

  const handleGoogleLogin = () => {
    window.location.href = `${import.meta.env.VITE_API_URL || 'http://localhost:8000'}/oauth/google`;
  };

  const handleMicrosoftLogin = () => {
    window.location.href = `${import.meta.env.VITE_API_URL || 'http://localhost:8000'}/oauth/microsoft`;
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-blue-50 to-indigo-100 py-12 px-4 sm:px-6 lg:px-8">
      <div className="max-w-md w-full space-y-8">
        <div className="text-center">
          <div className="flex items-center justify-center space-x-3">
            <div className="flex items-center">
              <div className="w-12 h-12 bg-gradient-to-r from-blue-600 to-indigo-600 rounded-lg flex items-center justify-center text-white font-bold text-xl shadow-lg">
                SX
              </div>
              <div className="text-3xl font-bold text-gray-900">
                urveyXAI
              </div>
            </div>
          </div>
          <h2 className="mt-6 text-center text-3xl font-extrabold text-gray-900">
            Sign in to your account
          </h2>
          <p className="mt-2 text-center text-sm text-gray-600">
            Or{' '}
            <Link
              to="/register"
              className="font-medium text-indigo-600 hover:text-indigo-500"
            >
              create a new account
            </Link>
          </p>
        </div>

        {/* OAuth Options */}
        <div className="mt-6 space-y-4">
          <div className="relative">
            <div className="absolute inset-0 flex items-center">
              <div className="w-full border-t border-gray-300" />
            </div>
            <div className="relative flex justify-center text-sm">
              <span className="px-2 bg-white text-gray-500">Or continue with</span>
            </div>
          </div>

          <div className="grid grid-cols-2 gap-3">
            <button
              onClick={handleGoogleLogin}
              className="w-full flex items-center justify-center px-4 py-2 border border-gray-300 rounded-md shadow-sm text-sm font-medium text-gray-700 bg-white hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-indigo-500"
            >
              <svg className="w-5 h-5 mr-2" viewBox="0 0 24 24" fill="currentColor">
                <path d="M22.56 12.25c0-3.217-1.188-3.813-2.625-3.813a1.125 1.125 0 0 1 1.125v1.75c0 .621.504 1.125 1.125 1.125h4.875c.621 0 1.125-.504 1.125-1.125V9.75c0-.621-.504-1.125-1.125-1.125h-4.875c-.621 0-1.125.504-1.125-1.125v1.75h-3.875c.621 0 1.125.504 1.125 1.125h3.875a1.125 1.125 0 0 1-1.125v-1.75a1.125 1.125 0 0 1-1.125h-3.875c-.621 0-1.125-.504-1.125-1.125v1.75zm-1.875-2.875v4.875c0 .621.504 1.125 1.125 1.125h4.875a1.125 1.125 0 0 1 1.125v1.75h-3.875c-.621 0-1.125-.504-1.125-1.125v1.75zm0 3.25a1.125 1.125 0 0 1-1.125V9.75c0-.621-.504-1.125-1.125-1.125h4.875c.621 0 1.125.504 1.125 1.125v1.75h-3.875c-.621 0-1.125-.504-1.125-1.125v1.75z"/>
              </svg>
              Google
            </button>

            <button
              onClick={handleMicrosoftLogin}
              className="w-full flex items-center justify-center px-4 py-2 border border-gray-300 rounded-md shadow-sm text-sm font-medium text-gray-700 bg-white hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-indigo-500"
            >
              <svg className="w-5 h-5 mr-2" viewBox="0 0 24 24" fill="currentColor">
                <path d="M11.83 9l-2.83-2.83a.75.75 0 0 0 1.06-.04l3.75 3.75a.75.75 0 0 1 1.06.04l2.83 2.83a.75.75 0 0 1 1.06-.04l-3.75-3.75a.75.75 0 0 1-1.06-.04l-2.83-2.83zM12 15.75a.75.75 0 0 1-.53-.22l-2.83 2.83a.75.75 0 0 1-1.06-.04l3.75-3.75a.75.75 0 0 1 1.06.04l2.83 2.83a.75.75 0 0 1 1.06.04l-3.75 3.75a.75.75 0 0 1-1.06.04l-2.83-2.83zM3.5 12a.75.75 0 0 1-.53-.22L.22 8.97a.75.75 0 0 1-1.06-.04l3.75 3.75a.75.75 0 0 1 1.06.04l2.83 2.83a.75.75 0 0 1 1.06.04l-3.75-3.75a.75.75 0 0 1-1.06-.04L3.97 11.78a.75.75 0 0 1-1.06-.04l-3.75 3.75a.75.75 0 0 1 1.06.04l2.83 2.83a.75.75 0 0 1 1.06.04l3.75 3.75a.75.75 0 0 1 1.06.04l-3.75 3.75a.75.75 0 0 1-1.06-.04l-2.83-2.83z"/>
              </svg>
              Microsoft
            </button>
          </div>
        </div>

        {/* Email Login Form */}
        <form className="mt-6 space-y-6" onSubmit={handleSubmit}>
          <div className="rounded-md shadow-sm -space-y-px">
            <div>
              <label htmlFor="email" className="sr-only">
                Email address
              </label>
              <input
                id="email"
                name="email"
                type="email"
                autoComplete="email"
                required
                className="appearance-none rounded-none relative block w-full px-3 py-2 border border-gray-300 placeholder-gray-500 text-gray-900 rounded-t-md focus:outline-none focus:ring-indigo-500 focus:border-indigo-500 focus:z-10 sm:text-sm"
                placeholder="Email address"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
              />
            </div>
            <div>
              <label htmlFor="password" className="sr-only">
                Password
              </label>
              <input
                id="password"
                name="password"
                type="password"
                autoComplete="current-password"
                required
                className="appearance-none rounded-none relative block w-full px-3 py-2 border border-gray-300 placeholder-gray-500 text-gray-900 rounded-b-md focus:outline-none focus:ring-indigo-500 focus:border-indigo-500 focus:z-10 sm:text-sm"
                placeholder="Password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
              />
            </div>
          </div>

          <div>
            <button
              type="submit"
              disabled={isLoading}
              className="group relative w-full flex justify-center py-2 px-4 border border-transparent text-sm font-medium rounded-md text-white bg-indigo-600 hover:bg-indigo-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-indigo-500 disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {isLoading ? 'Signing in...' : 'Sign in with email'}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
};

export default Login;
