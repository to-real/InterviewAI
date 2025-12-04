'use client';

import { useEffect, useState } from 'react';
import { useParams, useRouter } from 'next/navigation';
import { ReportViewer } from '@/components/ReportViewer';
import { interviewAPI } from '@/lib/api';
import type { InterviewReport } from '@/types';

export default function ReportPage() {
  const params = useParams();
  const router = useRouter();
  const sessionId = params.session_id as string;

  const [report, setReport] = useState<InterviewReport | null>(null);
  const [isLoading, setIsLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const loadReport = async () => {
      if (!sessionId) {
        setError('无效的会话ID');
        setIsLoading(false);
        return;
      }

      try {
        const reportData = await interviewAPI.getInterviewReport(sessionId);
        setReport(reportData);
      } catch (err: any) {
        console.error('Load report error:', err);
        setError(err.error || '无法加载面试报告');
      } finally {
        setIsLoading(false);
      }
    };

    loadReport();
  }, [sessionId]);

  const handleBackToHome = () => {
    router.push('/');
  };

  const handleStartNewInterview = () => {
    router.push('/');
  };

  if (isLoading) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-blue-50 via-white to-purple-50 flex items-center justify-center">
        <div className="text-center">
          <div className="w-16 h-16 border-4 border-primary-200 border-t-primary-600 rounded-full animate-spin mx-auto mb-4"></div>
          <h2 className="text-xl font-semibold text-secondary-900 mb-2">正在生成面试报告...</h2>
          <p className="text-secondary-600">AI正在分析您的表现，请稍候</p>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-blue-50 via-white to-purple-50 flex items-center justify-center">
        <div className="max-w-md w-full mx-auto text-center p-8">
          <div className="w-16 h-16 bg-error-100 rounded-full flex items-center justify-center mx-auto mb-4">
            <span className="text-2xl">😕</span>
          </div>
          <h2 className="text-xl font-semibold text-secondary-900 mb-2">报告加载失败</h2>
          <p className="text-secondary-600 mb-6">{error}</p>
          <div className="space-y-3">
            <button
              onClick={handleBackToHome}
              className="btn-primary w-full px-6 py-2"
            >
              返回首页
            </button>
            <button
              onClick={() => window.location.reload()}
              className="btn-secondary w-full px-6 py-2"
            >
              重新加载
            </button>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 via-white to-purple-50">
      <ReportViewer
        sessionId={sessionId}
        report={report}
        onBackToHome={handleBackToHome}
        onStartNewInterview={handleStartNewInterview}
      />
    </div>
  );
}