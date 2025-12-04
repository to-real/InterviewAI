'use client';

import { useEffect, useState } from 'react';
import { useParams, useRouter } from 'next/navigation';
import { InterviewChat } from '@/components/InterviewChat';
import { interviewAPI } from '@/lib/api';
import type { StartInterviewResponse } from '@/types';

export default function InterviewPage() {
  const params = useParams();
  const router = useRouter();
  const sessionId = params.session_id as string;

  const [initialData, setInitialData] = useState<StartInterviewResponse | null>(null);
  const [isLoading, setIsLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    // 验证session ID并获取初始数据
    const validateSession = async () => {
      if (!sessionId) {
        setError('无效的面试会话ID');
        setIsLoading(false);
        return;
      }

      try {
        // 检查是否有存储的会话数据（新启动的会话）
        const storedData = sessionStorage.getItem(`interview_${sessionId}`);

        if (storedData) {
          // 新启动的会话，使用存储的数据
          const interviewData = JSON.parse(storedData);
          setInitialData(interviewData);
          sessionStorage.removeItem(`interview_${sessionId}`); // 清理存储
        } else {
          // 恢复已有会话，从后端获取状态
          const sessionStatus = await interviewAPI.getSessionStatus(sessionId);

          if (sessionStatus.status === 'expired') {
            setError('面试会话已过期，请重新开始');
            return;
          }

          // 尝试获取面试报告来恢复问题历史
          try {
            const report = await interviewAPI.getInterviewReport(sessionId);
            const history = report.interview_history || [];

            if (history.length > 0) {
              // 有历史记录，恢复到最后一轮
              const lastRound = history[history.length - 1];
              setInitialData({
                session_id: sessionStatus.session_id,
                resume_analysis: report.resume_analysis,
                first_question: lastRound.question,
                current_round: sessionStatus.current_round,
                total_rounds: sessionStatus.total_rounds,
              });
            } else {
              // 没有历史记录，生成默认问题
              setInitialData({
                session_id: sessionStatus.session_id,
                resume_analysis: report.resume_analysis,
                first_question: {
                  question_id: 'default',
                  question: '请简单介绍一下你自己和你的背景。',
                  question_type: 'opening',
                  category: 'opening',
                  why_ask: '了解候选人的基本情况和表达能力',
                  expected_points: ['自我介绍', '教育背景', '工作经验', '个人特质'],
                  difficulty_level: '1',
                  target_skills: ['产品思维', '技术理解', '项目管理'],
                  estimated_time_minutes: 5,
                  max_time_minutes: 10,
                  generation_timestamp: new Date().toISOString(),
                },
                current_round: sessionStatus.current_round,
                total_rounds: sessionStatus.total_rounds,
              });
            }
          } catch (reportError) {
            // 获取报告失败，使用默认数据
            setInitialData({
              session_id: sessionStatus.session_id,
              resume_analysis: {
                basic_info: {},
                experiences: [],
                strengths: [],
                weak_points: [],
                overall_assessment: '会话已恢复',
                analysis_timestamp: new Date().toISOString(),
                extracted_skills: [],
                experience_years: 0,
                education_level: '',
                target_position_fit: ''
              },
              first_question: {
                question_id: 'default',
                question: '请简单介绍一下你自己和你的背景。',
                question_type: 'opening',
                category: 'opening',
                why_ask: '了解候选人的基本情况和表达能力',
                expected_points: ['自我介绍', '教育背景', '工作经验', '个人特质'],
                difficulty_level: '1',
                target_skills: ['产品思维', '技术理解', '项目管理'],
                estimated_time_minutes: 5,
                max_time_minutes: 10,
                generation_timestamp: new Date().toISOString(),
              },
              current_round: sessionStatus.current_round,
              total_rounds: sessionStatus.total_rounds,
            });
          }
        }
      } catch (err: any) {
        console.error('Session validation error:', err);
        setError(err.error || '无法加载面试会话，请重新开始');
      } finally {
        setIsLoading(false);
      }
    };

    validateSession();
  }, [sessionId]);

  const handleAnswerSubmit = async (round: number, answer: string) => {
    try {
      const response = await interviewAPI.submitAnswer({
        session_id: sessionId,
        round_number: round,
        answer: answer,
      });

      if (response.is_complete && response.career_advice) {
        // 面试完成，跳转到报告页面
        router.push(`/report/${sessionId}`);
      }

      return response;
    } catch (err: any) {
      throw new Error(err.error || '提交答案失败');
    }
  };

  const handleComplete = (report: any) => {
    // 面试完成，跳转到报告页面
    router.push(`/report/${sessionId}`);
  };

  if (isLoading) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-blue-50 via-white to-purple-50 flex items-center justify-center">
        <div className="text-center">
          <div className="w-16 h-16 border-4 border-primary-200 border-t-primary-600 rounded-full animate-spin mx-auto mb-4"></div>
          <h2 className="text-xl font-semibold text-secondary-900 mb-2">正在准备面试...</h2>
          <p className="text-secondary-600">请稍候，AI面试官正在准备中</p>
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
          <h2 className="text-xl font-semibold text-secondary-900 mb-2">面试加载失败</h2>
          <p className="text-secondary-600 mb-6">{error}</p>
          <button
            onClick={() => router.push('/')}
            className="btn-primary px-6 py-2"
          >
            返回首页
          </button>
        </div>
      </div>
    );
  }

  if (!initialData) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-blue-50 via-white to-purple-50 flex items-center justify-center">
        <div className="text-center">
          <h2 className="text-xl font-semibold text-secondary-900 mb-2">数据加载中...</h2>
          <p className="text-secondary-600">请稍候</p>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 via-white to-purple-50">
      <InterviewChat
        sessionId={sessionId}
        initialQuestion={initialData.first_question}
        currentRound={initialData.current_round}
        totalRounds={initialData.total_rounds}
        onAnswerSubmit={handleAnswerSubmit}
        onComplete={handleComplete}
      />
    </div>
  );
}