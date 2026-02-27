import React, { useState, useEffect } from 'react';
import { useQuery } from 'react-query';
import { Link } from 'react-router-dom';
import { surveysApi } from '../services/api.ts';
import { PlusIcon, EyeIcon, ChartBarIcon, TrashIcon } from '@heroicons/react/24/outline';
import toast from 'react-hot-toast';

interface Survey {
  id: string;
  title: string;
  goal: string;
  status: string;
  created_at: string;
  response_count?: number;
}

const Dashboard: React.FC = () => {
  const {
    data: surveys,
    isLoading,
    error,
    refetch
  } = useQuery('surveys', surveysApi.getSurveys);

  const handleDeleteSurvey = async (surveyId: string) => {
    if (!window.confirm('Are you sure you want to delete this survey?')) {
      return;
    }

    try {
      await surveysApi.deleteSurvey(surveyId);
      toast.success('Survey deleted successfully');
      refetch();
    } catch (error: any) {
      toast.error('Failed to delete survey');
    }
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'active':
        return 'bg-green-100 text-green-800';
      case 'draft':
        return 'bg-yellow-100 text-yellow-800';
      case 'completed':
        return 'bg-gray-100 text-gray-800';
      default:
        return 'bg-gray-100 text-gray-800';
    }
  };

  if (isLoading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-500"></div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="text-center py-12">
        <h3 className="text-lg font-medium text-gray-900 mb-2">Error loading surveys</h3>
        <p className="text-gray-500">Please try again later.</p>
      </div>
    );
  }

  return (
    <div>
      {/* Header */}
      <div className="mb-8">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-2xl font-bold text-gray-900">Survey Dashboard</h1>
            <p className="mt-1 text-sm text-gray-600">
              Manage your surveys and view responses
            </p>
          </div>
          <Link
            to="/designer"
            className="inline-flex items-center px-4 py-2 border border-transparent text-sm font-medium rounded-md text-white bg-primary-600 hover:bg-primary-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-primary-500"
          >
            <PlusIcon className="h-4 w-4 mr-2" />
            Create Survey
          </Link>
        </div>
      </div>

      {/* Stats */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
        <div className="bg-white p-6 rounded-lg shadow">
          <div className="flex items-center">
            <div className="flex-shrink-0 bg-primary-100 rounded-lg p-3">
              <PlusIcon className="h-6 w-6 text-primary-600" />
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-600">Total Surveys</p>
              <p className="text-2xl font-bold text-gray-900">{surveys?.data?.length || 0}</p>
            </div>
          </div>
        </div>

        <div className="bg-white p-6 rounded-lg shadow">
          <div className="flex items-center">
            <div className="flex-shrink-0 bg-green-100 rounded-lg p-3">
              <ChartBarIcon className="h-6 w-6 text-green-600" />
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-600">Active Surveys</p>
              <p className="text-2xl font-bold text-gray-900">
                {surveys?.data?.filter((s: Survey) => s.status === 'active').length || 0}
              </p>
            </div>
          </div>
        </div>

        <div className="bg-white p-6 rounded-lg shadow">
          <div className="flex items-center">
            <div className="flex-shrink-0 bg-blue-100 rounded-lg p-3">
              <EyeIcon className="h-6 w-6 text-blue-600" />
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-600">Total Responses</p>
              <p className="text-2xl font-bold text-gray-900">
                {surveys?.data?.reduce((acc: number, s: Survey) => acc + (s.response_count || 0), 0) || 0}
              </p>
            </div>
          </div>
        </div>
      </div>

      {/* Surveys List */}
      <div className="bg-white shadow rounded-lg">
        <div className="px-6 py-4 border-b border-gray-200">
          <h2 className="text-lg font-medium text-gray-900">Your Surveys</h2>
        </div>
        
        {surveys?.data?.length === 0 ? (
          <div className="text-center py-12">
            <PlusIcon className="mx-auto h-12 w-12 text-gray-400" />
            <h3 className="mt-2 text-sm font-medium text-gray-900">No surveys</h3>
            <p className="mt-1 text-sm text-gray-500">
              Get started by creating your first survey.
            </p>
            <div className="mt-6">
              <Link
                to="/designer"
                className="inline-flex items-center px-4 py-2 border border-transparent text-sm font-medium rounded-md text-white bg-primary-600 hover:bg-primary-700"
              >
                <PlusIcon className="h-4 w-4 mr-2" />
                Create Survey
              </Link>
            </div>
          </div>
        ) : (
          <div className="divide-y divide-gray-200">
            {surveys?.data?.map((survey: Survey) => (
              <div key={survey.id} className="p-6 hover:bg-gray-50">
                <div className="flex items-center justify-between">
                  <div className="flex-1">
                    <div className="flex items-center">
                      <h3 className="text-lg font-medium text-gray-900">{survey.title}</h3>
                      <span
                        className={`ml-3 inline-flex px-2 py-1 text-xs font-semibold rounded-full ${getStatusColor(
                          survey.status
                        )}`}
                      >
                        {survey.status}
                      </span>
                    </div>
                    <p className="mt-1 text-sm text-gray-600">{survey.goal}</p>
                    <p className="mt-1 text-xs text-gray-500">
                      Created on {new Date(survey.created_at).toLocaleDateString()}
                    </p>
                  </div>
                  
                  <div className="flex items-center space-x-2 ml-4">
                    <Link
                      to={`/survey/${survey.id}/respond`}
                      className="inline-flex items-center px-3 py-1 border border-gray-300 text-sm font-medium rounded text-gray-700 bg-white hover:bg-gray-50"
                    >
                      <EyeIcon className="h-4 w-4 mr-1" />
                      View
                    </Link>
                    
                    <Link
                      to={`/survey/${survey.id}/insights`}
                      className="inline-flex items-center px-3 py-1 border border-gray-300 text-sm font-medium rounded text-gray-700 bg-white hover:bg-gray-50"
                    >
                      <ChartBarIcon className="h-4 w-4 mr-1" />
                      Insights
                    </Link>
                    
                    <button
                      onClick={() => handleDeleteSurvey(survey.id)}
                      className="inline-flex items-center px-3 py-1 border border-red-300 text-sm font-medium rounded text-red-700 bg-white hover:bg-red-50"
                    >
                      <TrashIcon className="h-4 w-4 mr-1" />
                      Delete
                    </button>
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};

export default Dashboard;
