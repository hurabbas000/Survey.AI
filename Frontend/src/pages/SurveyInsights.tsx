import React from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useQuery, useMutation } from 'react-query';
import { aiApi, surveysApi } from '../services/api.ts';
import { 
  ChartBarIcon, 
  SparklesIcon, 
  ExclamationTriangleIcon,
  LightBulbIcon,
  ArrowLeftIcon
} from '@heroicons/react/24/outline';
import toast from 'react-hot-toast';

interface Survey {
  id: string;
  title: string;
  goal: string;
  status: string;
}

interface Theme {
  name: string;
  count: number;
  examples: string[];
}

interface Sentiment {
  overall: string;
  themes: Record<string, string>;
}

interface PainPoint {
  theme: string;
  problem: string;
  examples?: string[];
}

interface Recommendation {
  priority: string;
  action: string;
  theme: string;
}

interface AIInsight {
  id: string;
  survey_id: string;
  themes: Theme[];
  sentiment: Sentiment;
  pain_points: PainPoint[];
  recommendations: Recommendation[];
  generated_at: string;
}

const SurveyInsights: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();

  const {
    data: survey,
    isLoading: surveyLoading
  } = useQuery(
    ['survey', id],
    () => surveysApi.getSurvey(id!),
    {
      enabled: !!id
    }
  );

  const {
    data: insights,
    isLoading: insightsLoading,
    refetch
  } = useQuery(
    ['insights', id],
    () => aiApi.getInsights(id!),
    {
      enabled: !!id
    }
  );

  const analyzeMutation = useMutation(
    () => aiApi.analyzeSurvey(id!),
    {
      onSuccess: () => {
        toast.success('Analysis completed successfully!');
        refetch();
      },
      onError: (error: any) => {
        toast.error(error.response?.data?.detail || 'Failed to analyze survey');
      }
    }
  );

  const handleAnalyze = () => {
    analyzeMutation.mutate();
  };

  const getPriorityColor = (priority: string) => {
    switch (priority) {
      case 'High':
        return 'bg-red-100 text-red-800';
      case 'Medium':
        return 'bg-yellow-100 text-yellow-800';
      case 'Low':
        return 'bg-green-100 text-green-800';
      default:
        return 'bg-gray-100 text-gray-800';
    }
  };

  const getSentimentColor = (sentiment: string) => {
    switch (sentiment) {
      case 'Positive':
        return 'text-green-600';
      case 'Negative':
        return 'text-red-600';
      default:
        return 'text-gray-600';
    }
  };

  if (surveyLoading || insightsLoading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-500"></div>
      </div>
    );
  }

  if (!survey?.data) {
    return (
      <div className="text-center py-12">
        <h3 className="text-lg font-medium text-gray-900 mb-2">Survey not found</h3>
        <p className="text-gray-500">The survey you're looking for doesn't exist.</p>
      </div>
    );
  }

  return (
    <div className="max-w-6xl mx-auto">
      {/* Header */}
      <div className="mb-8">
        <div className="flex items-center mb-4">
          <button
            onClick={() => navigate('/dashboard')}
            className="mr-4 text-gray-600 hover:text-gray-900"
          >
            <ArrowLeftIcon className="h-5 w-5" />
          </button>
          <div>
            <h1 className="text-2xl font-bold text-gray-900">Survey Insights</h1>
            <p className="text-gray-600">{survey.data.title}</p>
          </div>
        </div>

        <div className="flex items-center justify-between">
          <p className="text-sm text-gray-500">
            {survey.data.goal}
          </p>
          <button
            onClick={handleAnalyze}
            disabled={analyzeMutation.isLoading}
            className="inline-flex items-center px-4 py-2 border border-transparent text-sm font-medium rounded-md text-white bg-primary-600 hover:bg-primary-700 disabled:opacity-50 disabled:cursor-not-allowed"
          >
            <SparklesIcon className="h-4 w-4 mr-2" />
            {analyzeMutation.isLoading ? 'Analyzing...' : 'Run AI Analysis'}
          </button>
        </div>
      </div>

      {!insights?.data ? (
        <div className="text-center py-12 bg-white rounded-lg shadow">
          <ChartBarIcon className="mx-auto h-12 w-12 text-gray-400" />
          <h3 className="mt-2 text-sm font-medium text-gray-900">No insights available</h3>
          <p className="mt-1 text-sm text-gray-500">
            Run an AI analysis to generate insights from survey responses.
          </p>
          <div className="mt-6">
            <button
              onClick={handleAnalyze}
              disabled={analyzeMutation.isLoading}
              className="inline-flex items-center px-4 py-2 border border-transparent text-sm font-medium rounded-md text-white bg-primary-600 hover:bg-primary-700 disabled:opacity-50 disabled:cursor-not-allowed"
            >
              <SparklesIcon className="h-4 w-4 mr-2" />
              {analyzeMutation.isLoading ? 'Analyzing...' : 'Run AI Analysis'}
            </button>
          </div>
        </div>
      ) : (
        <div className="space-y-8">
          {/* Overview */}
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            <div className="bg-white p-6 rounded-lg shadow">
              <div className="flex items-center">
                <div className="flex-shrink-0 bg-blue-100 rounded-lg p-3">
                  <ChartBarIcon className="h-6 w-6 text-blue-600" />
                </div>
                <div className="ml-4">
                  <p className="text-sm font-medium text-gray-600">Overall Sentiment</p>
                  <p className={`text-lg font-bold ${getSentimentColor(insights.data.sentiment.overall)}`}>
                    {insights.data.sentiment.overall}
                  </p>
                </div>
              </div>
            </div>

            <div className="bg-white p-6 rounded-lg shadow">
              <div className="flex items-center">
                <div className="flex-shrink-0 bg-purple-100 rounded-lg p-3">
                  <SparklesIcon className="h-6 w-6 text-purple-600" />
                </div>
                <div className="ml-4">
                  <p className="text-sm font-medium text-gray-600">Themes Identified</p>
                  <p className="text-lg font-bold text-gray-900">
                    {insights.data.themes.length}
                  </p>
                </div>
              </div>
            </div>

            <div className="bg-white p-6 rounded-lg shadow">
              <div className="flex items-center">
                <div className="flex-shrink-0 bg-red-100 rounded-lg p-3">
                  <ExclamationTriangleIcon className="h-6 w-6 text-red-600" />
                </div>
                <div className="ml-4">
                  <p className="text-sm font-medium text-gray-600">Pain Points</p>
                  <p className="text-lg font-bold text-gray-900">
                    {insights.data.pain_points.length}
                  </p>
                </div>
              </div>
            </div>
          </div>

          {/* Themes */}
          <div className="bg-white shadow rounded-lg p-6">
            <h2 className="text-lg font-medium text-gray-900 mb-4">Key Themes</h2>
            <div className="space-y-4">
              {insights.data.themes.map((theme, index) => (
                <div key={index} className="border-l-4 border-primary-500 pl-4">
                  <div className="flex items-center justify-between">
                    <h3 className="font-medium text-gray-900">{theme.name}</h3>
                    <span className="text-sm text-gray-500">{theme.count} mentions</span>
                  </div>
                  <div className="mt-2">
                    <p className="text-sm text-gray-600">Examples:</p>
                    <ul className="mt-1 text-sm text-gray-500 list-disc list-inside">
                      {theme.examples.map((example, exampleIndex) => (
                        <li key={exampleIndex}>{example}</li>
                      ))}
                    </ul>
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* Pain Points */}
          {insights.data.pain_points.length > 0 && (
            <div className="bg-white shadow rounded-lg p-6">
              <h2 className="text-lg font-medium text-gray-900 mb-4">Pain Points</h2>
              <div className="space-y-4">
                {insights.data.pain_points.map((painPoint, index) => (
                  <div key={index} className="border-l-4 border-red-500 pl-4">
                    <div className="flex items-start">
                      <ExclamationTriangleIcon className="h-5 w-5 text-red-500 mt-0.5 mr-2 flex-shrink-0" />
                      <div>
                        <h3 className="font-medium text-gray-900">{painPoint.theme}</h3>
                        <p className="text-sm text-gray-600 mt-1">{painPoint.problem}</p>
                        {painPoint.examples && (
                          <div className="mt-2">
                            <p className="text-sm text-gray-600">Examples:</p>
                            <ul className="mt-1 text-sm text-gray-500 list-disc list-inside">
                              {painPoint.examples.map((example, exampleIndex) => (
                                <li key={exampleIndex}>{example}</li>
                              ))}
                            </ul>
                          </div>
                        )}
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Recommendations */}
          <div className="bg-white shadow rounded-lg p-6">
            <h2 className="text-lg font-medium text-gray-900 mb-4">Recommendations</h2>
            <div className="space-y-4">
              {insights.data.recommendations.map((recommendation, index) => (
                <div key={index} className="border-l-4 border-green-500 pl-4">
                  <div className="flex items-start">
                    <LightBulbIcon className="h-5 w-5 text-green-500 mt-0.5 mr-2 flex-shrink-0" />
                    <div className="flex-1">
                      <div className="flex items-center justify-between mb-2">
                        <h3 className="font-medium text-gray-900">{recommendation.action}</h3>
                        <span className={`inline-flex px-2 py-1 text-xs font-semibold rounded-full ${getPriorityColor(recommendation.priority)}`}>
                          {recommendation.priority} Priority
                        </span>
                      </div>
                      <p className="text-sm text-gray-600">
                        <span className="font-medium">Theme:</span> {recommendation.theme}
                      </p>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* Generated At */}
          <div className="text-center text-sm text-gray-500">
            Analysis generated on {new Date(insights.data.generated_at).toLocaleString()}
          </div>
        </div>
      )}
    </div>
  );
};

export default SurveyInsights;
