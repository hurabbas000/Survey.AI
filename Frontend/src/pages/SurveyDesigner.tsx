import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useMutation, useQueryClient } from 'react-query';
import { surveysApi, aiApi } from '../services/api.ts';
import { PlusIcon, SparklesIcon, TrashIcon } from '@heroicons/react/24/outline';
import toast from 'react-hot-toast';

interface Question {
  question_id: number;
  text: string;
  type: 'mcq' | 'rating' | 'open' | 'boolean';
  options?: string[];
  required: boolean;
}

const SurveyDesigner: React.FC = () => {
  const navigate = useNavigate();
  const queryClient = useQueryClient();
  const [title, setTitle] = useState('');
  const [goal, setGoal] = useState('');
  const [questions, setQuestions] = useState<Question[]>([
    {
      question_id: 1,
      text: '',
      type: 'open',
      required: true
    }
  ]);
  const [isGenerating, setIsGenerating] = useState(false);

  const createSurveyMutation = useMutation(surveysApi.createSurvey, {
    onSuccess: (data) => {
      toast.success('Survey created successfully!');
      navigate(`/survey/${data.data.id}/respond`);
    },
    onError: (error: any) => {
      toast.error(error.response?.data?.detail || 'Failed to create survey');
    }
  });

  const generateQuestionsMutation = useMutation(
    ({ goal, numQuestions }: { goal: string; numQuestions: number }) =>
      aiApi.generateQuestions(goal, numQuestions),
    {
      onSuccess: (response) => {
        try {
          const generatedQuestions = JSON.parse(response.data.questions);
          setQuestions(generatedQuestions.map((q: any, index: number) => ({
            ...q,
            question_id: index + 1
          })));
          toast.success('Questions generated successfully!');
        } catch (error) {
          toast.error('Failed to parse generated questions');
        }
      },
      onError: (error: any) => {
        toast.error(error.response?.data?.detail || 'Failed to generate questions');
      }
    }
  );

  const handleGenerateQuestions = async () => {
    if (!goal.trim()) {
      toast.error('Please enter a survey goal first');
      return;
    }

    setIsGenerating(true);
    try {
      await generateQuestionsMutation.mutateAsync({ goal, numQuestions: 5 });
    } finally {
      setIsGenerating(false);
    }
  };

  const addQuestion = () => {
    const newQuestion: Question = {
      question_id: questions.length + 1,
      text: '',
      type: 'open',
      required: true
    };
    setQuestions([...questions, newQuestion]);
  };

  const updateQuestion = (index: number, field: keyof Question, value: any) => {
    const updatedQuestions = [...questions];
    updatedQuestions[index] = { ...updatedQuestions[index], [field]: value };
    setQuestions(updatedQuestions);
  };

  const removeQuestion = (index: number) => {
    if (questions.length > 1) {
      const updatedQuestions = questions.filter((_, i) => i !== index);
      setQuestions(updatedQuestions.map((q, i) => ({ ...q, question_id: i + 1 })));
    }
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    
    if (!title.trim() || !goal.trim()) {
      toast.error('Please fill in all required fields');
      return;
    }

    const hasEmptyQuestions = questions.some(q => !q.text.trim());
    if (hasEmptyQuestions) {
      toast.error('Please fill in all question texts');
      return;
    }

    createSurveyMutation.mutate({
      title,
      goal,
      questions
    });
  };

  const addOption = (questionIndex: number) => {
    const updatedQuestions = [...questions];
    if (!updatedQuestions[questionIndex].options) {
      updatedQuestions[questionIndex].options = [];
    }
    updatedQuestions[questionIndex].options!.push('');
    setQuestions(updatedQuestions);
  };

  const updateOption = (questionIndex: number, optionIndex: number, value: string) => {
    const updatedQuestions = [...questions];
    updatedQuestions[questionIndex].options![optionIndex] = value;
    setQuestions(updatedQuestions);
  };

  const removeOption = (questionIndex: number, optionIndex: number) => {
    const updatedQuestions = [...questions];
    updatedQuestions[questionIndex].options = updatedQuestions[questionIndex].options!.filter((_, i) => i !== optionIndex);
    setQuestions(updatedQuestions);
  };

  return (
    <div className="max-w-4xl mx-auto">
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-gray-900">Create Survey</h1>
        <p className="mt-1 text-sm text-gray-600">
          Design your survey with AI-powered question generation
        </p>
      </div>

      <form onSubmit={handleSubmit} className="space-y-8">
        {/* Survey Details */}
        <div className="bg-white shadow rounded-lg p-6">
          <div className="space-y-6">
            <div>
              <label htmlFor="title" className="block text-sm font-medium text-gray-700">
                Survey Title *
              </label>
              <input
                type="text"
                id="title"
                value={title}
                onChange={(e) => setTitle(e.target.value)}
                className="mt-1 block w-full border-gray-300 rounded-md shadow-sm focus:ring-primary-500 focus:border-primary-500 sm:text-sm"
                placeholder="Enter survey title"
                required
              />
            </div>

            <div>
              <label htmlFor="goal" className="block text-sm font-medium text-gray-700">
                Survey Goal *
              </label>
              <div className="mt-1 flex">
                <input
                  type="text"
                  id="goal"
                  value={goal}
                  onChange={(e) => setGoal(e.target.value)}
                  className="flex-1 border-gray-300 rounded-l-md shadow-sm focus:ring-primary-500 focus:border-primary-500 sm:text-sm"
                  placeholder="What do you want to achieve with this survey?"
                  required
                />
                <button
                  type="button"
                  onClick={handleGenerateQuestions}
                  disabled={isGenerating || !goal.trim()}
                  className="inline-flex items-center px-4 py-2 border border-transparent text-sm font-medium rounded-r-md text-white bg-primary-600 hover:bg-primary-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-primary-500 disabled:opacity-50 disabled:cursor-not-allowed"
                >
                  <SparklesIcon className="h-4 w-4 mr-2" />
                  {isGenerating ? 'Generating...' : 'Generate Questions'}
                </button>
              </div>
              <p className="mt-1 text-xs text-gray-500">
                Describe what you want to learn from this survey, and AI will generate relevant questions.
              </p>
            </div>
          </div>
        </div>

        {/* Questions */}
        <div className="bg-white shadow rounded-lg p-6">
          <div className="flex items-center justify-between mb-6">
            <h2 className="text-lg font-medium text-gray-900">Questions</h2>
            <button
              type="button"
              onClick={addQuestion}
              className="inline-flex items-center px-3 py-1 border border-gray-300 text-sm font-medium rounded text-gray-700 bg-white hover:bg-gray-50"
            >
              <PlusIcon className="h-4 w-4 mr-1" />
              Add Question
            </button>
          </div>

          <div className="space-y-6">
            {questions.map((question, index) => (
              <div key={question.question_id} className="border border-gray-200 rounded-lg p-4">
                <div className="flex items-start justify-between mb-4">
                  <div className="flex-1">
                    <div className="flex items-center space-x-4">
                      <span className="text-sm font-medium text-gray-700">
                        Question {question.question_id}
                      </span>
                      <select
                        value={question.type}
                        onChange={(e) => updateQuestion(index, 'type', e.target.value)}
                        className="text-sm border-gray-300 rounded-md shadow-sm focus:ring-primary-500 focus:border-primary-500"
                      >
                        <option value="open">Open Text</option>
                        <option value="mcq">Multiple Choice</option>
                        <option value="rating">Rating Scale</option>
                        <option value="boolean">Yes/No</option>
                      </select>
                      <label className="flex items-center">
                        <input
                          type="checkbox"
                          checked={question.required}
                          onChange={(e) => updateQuestion(index, 'required', e.target.checked)}
                          className="rounded border-gray-300 text-primary-600 focus:ring-primary-500"
                        />
                        <span className="ml-2 text-sm text-gray-700">Required</span>
                      </label>
                    </div>
                  </div>
                  {questions.length > 1 && (
                    <button
                      type="button"
                      onClick={() => removeQuestion(index)}
                      className="text-red-600 hover:text-red-800"
                    >
                      <TrashIcon className="h-4 w-4" />
                    </button>
                  )}
                </div>

                <div className="space-y-4">
                  <input
                    type="text"
                    value={question.text}
                    onChange={(e) => updateQuestion(index, 'text', e.target.value)}
                    className="w-full border-gray-300 rounded-md shadow-sm focus:ring-primary-500 focus:border-primary-500 sm:text-sm"
                    placeholder="Enter your question"
                    required
                  />

                  {question.type === 'mcq' && (
                    <div className="space-y-2">
                      <div className="flex items-center justify-between">
                        <label className="text-sm font-medium text-gray-700">Options</label>
                        <button
                          type="button"
                          onClick={() => addOption(index)}
                          className="text-primary-600 hover:text-primary-800 text-sm"
                        >
                          Add Option
                        </button>
                      </div>
                      {question.options?.map((option, optionIndex) => (
                        <div key={optionIndex} className="flex items-center space-x-2">
                          <input
                            type="text"
                            value={option}
                            onChange={(e) => updateOption(index, optionIndex, e.target.value)}
                            className="flex-1 border-gray-300 rounded-md shadow-sm focus:ring-primary-500 focus:border-primary-500 sm:text-sm"
                            placeholder={`Option ${optionIndex + 1}`}
                          />
                          {question.options!.length > 2 && (
                            <button
                              type="button"
                              onClick={() => removeOption(index, optionIndex)}
                              className="text-red-600 hover:text-red-800"
                            >
                              <TrashIcon className="h-4 w-4" />
                            </button>
                          )}
                        </div>
                      ))}
                    </div>
                  )}

                  {question.type === 'rating' && (
                    <div className="text-sm text-gray-600">
                      Respondents will rate on a scale of 1-5
                    </div>
                  )}
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Actions */}
        <div className="flex justify-end space-x-4">
          <button
            type="button"
            onClick={() => navigate('/dashboard')}
            className="px-4 py-2 border border-gray-300 rounded-md shadow-sm text-sm font-medium text-gray-700 bg-white hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-primary-500"
          >
            Cancel
          </button>
          <button
            type="submit"
            disabled={createSurveyMutation.isLoading}
            className="px-4 py-2 border border-transparent rounded-md shadow-sm text-sm font-medium text-white bg-primary-600 hover:bg-primary-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-primary-500 disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {createSurveyMutation.isLoading ? 'Creating...' : 'Create Survey'}
          </button>
        </div>
      </form>
    </div>
  );
};

export default SurveyDesigner;
