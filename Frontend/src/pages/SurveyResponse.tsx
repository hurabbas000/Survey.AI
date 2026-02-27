import React, { useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useQuery, useMutation } from 'react-query';
import { surveysApi, responsesApi } from '../services/api.ts';
import { ChevronRightIcon, ChevronLeftIcon } from '@heroicons/react/24/outline';
import toast from 'react-hot-toast';

interface Question {
  question_id: number;
  text: string;
  type: 'mcq' | 'rating' | 'open' | 'boolean';
  options?: string[];
  required: boolean;
}

interface Survey {
  id: string;
  title: string;
  goal: string;
  questions: Question[];
  status: string;
}

const SurveyResponse: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const [currentQuestion, setCurrentQuestion] = useState(0);
  const [answers, setAnswers] = useState<Record<number, any>>({});

  const {
    data: survey,
    isLoading,
    error
  } = useQuery(
    ['survey', id],
    () => surveysApi.getSurvey(id!),
    {
      enabled: !!id
    }
  );

  const submitResponseMutation = useMutation(
    (responseData: any) => responsesApi.submitResponse(id!, responseData),
    {
      onSuccess: () => {
        toast.success('Response submitted successfully!');
        navigate('/dashboard');
      },
      onError: (error: any) => {
        toast.error(error.response?.data?.detail || 'Failed to submit response');
      }
    }
  );

  const handleAnswerChange = (questionId: number, answer: any) => {
    setAnswers(prev => ({
      ...prev,
      [questionId]: answer
    }));
  };

  const handleNext = () => {
    const question = survey?.data.questions[currentQuestion];
    if (question?.required && !answers[question.question_id]) {
      toast.error('This question is required');
      return;
    }

    if (currentQuestion < (survey?.data.questions.length || 0) - 1) {
      setCurrentQuestion(currentQuestion + 1);
    }
  };

  const handlePrevious = () => {
    if (currentQuestion > 0) {
      setCurrentQuestion(currentQuestion - 1);
    }
  };

  const handleSubmit = () => {
    const question = survey?.data.questions[currentQuestion];
    if (question?.required && !answers[question.question_id]) {
      toast.error('This question is required');
      return;
    }

    const responseData = {
      survey_id: id,
      respondent_id: 'current-user', // This would come from auth context
      responses: survey?.data.questions.map(q => ({
        question_id: q.question_id,
        answer: answers[q.question_id] || null
      }))
    };

    submitResponseMutation.mutate(responseData);
  };

  const renderQuestion = (question: Question) => {
    const answer = answers[question.question_id];

    switch (question.type) {
      case 'open':
        return (
          <textarea
            value={answer || ''}
            onChange={(e) => handleAnswerChange(question.question_id, e.target.value)}
            className="w-full border-gray-300 rounded-md shadow-sm focus:ring-primary-500 focus:border-primary-500 sm:text-sm"
            rows={4}
            placeholder="Enter your response..."
          />
        );

      case 'mcq':
        return (
          <div className="space-y-3">
            {question.options?.map((option, index) => (
              <label key={index} className="flex items-center">
                <input
                  type="radio"
                  name={`question-${question.question_id}`}
                  value={option}
                  checked={answer === option}
                  onChange={(e) => handleAnswerChange(question.question_id, e.target.value)}
                  className="h-4 w-4 text-primary-600 focus:ring-primary-500 border-gray-300"
                />
                <span className="ml-3 text-sm text-gray-700">{option}</span>
              </label>
            ))}
          </div>
        );

      case 'rating':
        return (
          <div className="flex space-x-2">
            {[1, 2, 3, 4, 5].map((rating) => (
              <button
                key={rating}
                type="button"
                onClick={() => handleAnswerChange(question.question_id, rating)}
                className={`w-12 h-12 rounded-lg border-2 font-medium transition-colors ${
                  answer === rating
                    ? 'border-primary-500 bg-primary-500 text-white'
                    : 'border-gray-300 text-gray-700 hover:border-primary-300'
                }`}
              >
                {rating}
              </button>
            ))}
          </div>
        );

      case 'boolean':
        return (
          <div className="space-y-3">
            <label className="flex items-center">
              <input
                type="radio"
                name={`question-${question.question_id}`}
                value="yes"
                checked={answer === 'yes'}
                onChange={(e) => handleAnswerChange(question.question_id, e.target.value)}
                className="h-4 w-4 text-primary-600 focus:ring-primary-500 border-gray-300"
              />
              <span className="ml-3 text-sm text-gray-700">Yes</span>
            </label>
            <label className="flex items-center">
              <input
                type="radio"
                name={`question-${question.question_id}`}
                value="no"
                checked={answer === 'no'}
                onChange={(e) => handleAnswerChange(question.question_id, e.target.value)}
                className="h-4 w-4 text-primary-600 focus:ring-primary-500 border-gray-300"
              />
              <span className="ml-3 text-sm text-gray-700">No</span>
            </label>
          </div>
        );

      default:
        return null;
    }
  };

  if (isLoading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-500"></div>
      </div>
    );
  }

  if (error || !survey?.data) {
    return (
      <div className="text-center py-12">
        <h3 className="text-lg font-medium text-gray-900 mb-2">Survey not found</h3>
        <p className="text-gray-500">The survey you're looking for doesn't exist or is no longer active.</p>
      </div>
    );
  }

  const question = survey.data.questions[currentQuestion];
  const isLastQuestion = currentQuestion === survey.data.questions.length - 1;
  const progress = ((currentQuestion + 1) / survey.data.questions.length) * 100;

  return (
    <div className="max-w-2xl mx-auto">
      {/* Header */}
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-gray-900">{survey.data.title}</h1>
        <p className="mt-2 text-gray-600">{survey.data.goal}</p>
      </div>

      {/* Progress Bar */}
      <div className="mb-8">
        <div className="flex items-center justify-between text-sm text-gray-600 mb-2">
          <span>Question {currentQuestion + 1} of {survey.data.questions.length}</span>
          <span>{Math.round(progress)}% Complete</span>
        </div>
        <div className="w-full bg-gray-200 rounded-full h-2">
          <div
            className="bg-primary-600 h-2 rounded-full transition-all duration-300"
            style={{ width: `${progress}%` }}
          ></div>
        </div>
      </div>

      {/* Question */}
      <div className="bg-white shadow rounded-lg p-6 mb-6">
        <div className="mb-6">
          <h2 className="text-lg font-medium text-gray-900 mb-2">
            {question.text}
            {question.required && <span className="text-red-500 ml-1">*</span>}
          </h2>
        </div>

        <div className="mb-6">
          {renderQuestion(question)}
        </div>

        {/* Navigation */}
        <div className="flex items-center justify-between">
          <button
            onClick={handlePrevious}
            disabled={currentQuestion === 0}
            className="inline-flex items-center px-4 py-2 border border-gray-300 text-sm font-medium rounded-md text-gray-700 bg-white hover:bg-gray-50 disabled:opacity-50 disabled:cursor-not-allowed"
          >
            <ChevronLeftIcon className="h-4 w-4 mr-2" />
            Previous
          </button>

          {isLastQuestion ? (
            <button
              onClick={handleSubmit}
              disabled={submitResponseMutation.isLoading}
              className="inline-flex items-center px-4 py-2 border border-transparent text-sm font-medium rounded-md text-white bg-primary-600 hover:bg-primary-700 disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {submitResponseMutation.isLoading ? 'Submitting...' : 'Submit Response'}
            </button>
          ) : (
            <button
              onClick={handleNext}
              className="inline-flex items-center px-4 py-2 border border-transparent text-sm font-medium rounded-md text-white bg-primary-600 hover:bg-primary-700"
            >
              Next
              <ChevronRightIcon className="h-4 w-4 ml-2" />
            </button>
          )}
        </div>
      </div>

      {/* Question Overview */}
      <div className="bg-gray-50 rounded-lg p-4">
        <h3 className="text-sm font-medium text-gray-700 mb-3">Question Overview</h3>
        <div className="flex flex-wrap gap-2">
          {survey.data.questions.map((q, index) => (
            <button
              key={q.question_id}
              onClick={() => setCurrentQuestion(index)}
              className={`w-8 h-8 rounded-full text-xs font-medium transition-colors ${
                index === currentQuestion
                  ? 'bg-primary-600 text-white'
                  : answers[q.question_id]
                  ? 'bg-green-100 text-green-800'
                  : 'bg-gray-200 text-gray-600'
              }`}
            >
              {index + 1}
            </button>
          ))}
        </div>
      </div>
    </div>
  );
};

export default SurveyResponse;
