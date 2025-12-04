'use client';

import { useState } from 'react';
import { Upload, FileText, PlayCircle, CheckCircle, AlertCircle } from 'lucide-react';
import { ResumeUpload } from '@/components/ResumeUpload';
import { PositionSelector } from '@/components/PositionSelector';
import { interviewAPI } from '@/lib/api';
import type { StartInterviewRequest, TargetPosition } from '@/types';

export default function HomePage() {
  const [resumeText, setResumeText] = useState<string>('');
  const [targetPosition, setTargetPosition] = useState<TargetPosition>('ai_pm_junior');
  const [isLoading, setIsLoading] = useState<boolean>(false);
  const [error, setError] = useState<string | null>(null);

  const handleResumeUpload = (text: string) => {
    setResumeText(text);
    setError(null);
  };

  const handleStartInterview = async () => {
    if (!resumeText.trim()) {
      setError('请先上传简历');
      return;
    }

    setIsLoading(true);
    setError(null);

    try {
      const response = await interviewAPI.startInterview({
        resume_text: resumeText,
        target_position: targetPosition,
      });

      // 将面试数据存储到sessionStorage
      sessionStorage.setItem(`interview_${response.session_id}`, JSON.stringify(response));

      // 跳转到面试页面
      window.location.href = `/interview/${response.session_id}`;
    } catch (err: any) {
      setError(err.error || '启动面试失败，请重试');
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 via-white to-purple-50">
      <div className="max-w-4xl mx-auto px-4 py-12 sm:px-6 lg:px-8">
        {/* Hero Section */}
        <div className="text-center mb-12">
          <h1 className="text-4xl font-bold text-secondary-900 sm:text-5xl md:text-6xl">
            AI面试准备
            <span className="text-primary-600">智能助手</span>
          </h1>
          <p className="mt-6 text-lg text-secondary-600 max-w-3xl mx-auto">
            通过4个专业AI智能体的协作，为您提供个性化的面试准备体验。
            从简历分析到模拟面试，全方位提升您的面试表现。
          </p>
        </div>

        {/* Features Section */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-8 mb-12">
          <div className="card p-6 text-center hover:shadow-lg transition-shadow">
            <div className="w-12 h-12 bg-primary-100 rounded-full flex items-center justify-center mx-auto mb-4">
              <FileText className="w-6 h-6 text-primary-600" />
            </div>
            <h3 className="text-lg font-semibold mb-2">智能简历分析</h3>
            <p className="text-sm text-secondary-600">
              AI分析师深度解析您的简历，识别优势与潜在问题
            </p>
          </div>

          <div className="card p-6 text-center hover:shadow-lg transition-shadow">
            <div className="w-12 h-12 bg-success-100 rounded-full flex items-center justify-center mx-auto mb-4">
              <PlayCircle className="w-6 h-6 text-success-600" />
            </div>
            <h3 className="text-lg font-semibold mb-2">模拟面试对话</h3>
            <p className="text-sm text-secondary-600">
              10轮结构化面试，涵盖技术、产品、行为等多个维度
            </p>
          </div>

          <div className="card p-6 text-center hover:shadow-lg transition-shadow">
            <div className="w-12 h-12 bg-warning-100 rounded-full flex items-center justify-center mx-auto mb-4">
              <CheckCircle className="w-6 h-6 text-warning-600" />
            </div>
            <h3 className="text-lg font-semibold mb-2">个性化反馈</h3>
            <p className="text-sm text-secondary-600">
              多维度评分 + 专业改进建议，针对性提升面试技能
            </p>
          </div>
        </div>

        {/* Main Content - Resume Upload */}
        <div className="max-w-2xl mx-auto">
          <div className="card shadow-lg">
            <div className="card-header">
              <h2 className="card-title">开始您的AI面试之旅</h2>
              <p className="card-description">
                上传简历，选择目标职位，开始个性化的面试准备
              </p>
            </div>

            <div className="card-content space-y-6">
              {/* Resume Upload */}
              <div>
                <label className="block text-sm font-medium text-secondary-700 mb-2">
                  简历上传
                </label>
                <ResumeUpload onResumeUpload={handleResumeUpload} />
              </div>

              {/* Position Selector */}
              <div>
                <label className="block text-sm font-medium text-secondary-700 mb-2">
                  目标职位
                </label>
                <PositionSelector
                  value={targetPosition}
                  onChange={setTargetPosition}
                />
              </div>

              {/* Error Message */}
              {error && (
                <div className="flex items-center space-x-2 p-4 bg-error-50 border border-error-200 rounded-md">
                  <AlertCircle className="w-5 h-5 text-error-600 flex-shrink-0" />
                  <span className="text-sm text-error-800">{error}</span>
                </div>
              )}

              {/* Start Button */}
              <button
                onClick={handleStartInterview}
                disabled={!resumeText.trim() || isLoading}
                className="w-full btn-primary py-3 text-base font-semibold disabled:opacity-50 disabled:cursor-not-allowed"
              >
                {isLoading ? (
                  <div className="flex items-center justify-center space-x-2">
                    <div className="w-5 h-5 border-2 border-white border-t-transparent rounded-full animate-spin"></div>
                    <span>正在启动面试...</span>
                  </div>
                ) : (
                  <div className="flex items-center justify-center space-x-2">
                    <PlayCircle className="w-5 h-5" />
                    <span>开始AI面试</span>
                  </div>
                )}
              </button>
            </div>
          </div>
        </div>

        {/* How It Works */}
        <div className="mt-16 text-center">
          <h2 className="text-2xl font-bold text-secondary-900 mb-8">工作流程</h2>
          <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
            {[
              { step: '1', title: '上传简历', desc: '支持PDF、Word、文本格式' },
              { step: '2', title: 'AI分析', desc: '智能体分析简历内容' },
              { step: '3', title: '模拟面试', desc: '10轮AI对话练习' },
              { step: '4', title: '生成报告', desc: '获得详细改进建议' },
            ].map((item) => (
              <div key={item.step} className="text-center">
                <div className="w-10 h-10 bg-primary-600 text-white rounded-full flex items-center justify-center mx-auto mb-3 font-bold">
                  {item.step}
                </div>
                <h4 className="font-semibold mb-1">{item.title}</h4>
                <p className="text-sm text-secondary-600">{item.desc}</p>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}