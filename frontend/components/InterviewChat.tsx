'use client';

import { useState, useRef, useEffect } from 'react';
import { Send, MessageCircle, TrendingUp, Clock, CheckCircle, AlertCircle } from 'lucide-react';
import { InterviewQuestion, Evaluation, SubmitAnswerResponse, ChatMessage as ChatMessageType } from '@/types';
import { getScoreColor, getScoreGrade } from '@/lib/utils';

interface InterviewChatProps {
  sessionId: string;
  initialQuestion: InterviewQuestion;
  currentRound: number;
  totalRounds: number;
  onAnswerSubmit: (round: number, answer: string) => Promise<SubmitAnswerResponse>;
  onComplete: (report: any) => void;
}

export function InterviewChat({
  sessionId,
  initialQuestion,
  currentRound,
  totalRounds,
  onAnswerSubmit,
  onComplete,
}: InterviewChatProps) {
  const [messages, setMessages] = useState<ChatMessageType[]>([
    {
      id: 'initial-question',
      type: 'question',
      content: initialQuestion.question,
      round: 1,
      timestamp: new Date(),
      question: initialQuestion,
    },
  ]);

  const [currentAnswer, setCurrentAnswer] = useState<string>('');
  const [isSubmitting, setIsSubmitting] = useState<boolean>(false);
  const [currentRoundState, setCurrentRoundState] = useState<number>(currentRound);
  const [currentQuestion, setCurrentQuestion] = useState<InterviewQuestion>(initialQuestion);

  const messagesEndRef = useRef<HTMLDivElement>(null);
  const textareaRef = useRef<HTMLTextAreaElement>(null);

  // 自动滚动到底部
  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  // 调整textarea高度
  const adjustTextareaHeight = () => {
    if (textareaRef.current) {
      textareaRef.current.style.height = 'auto';
      textareaRef.current.style.height = `${textareaRef.current.scrollHeight}px`;
    }
  };

  useEffect(() => {
    adjustTextareaHeight();
  }, [currentAnswer]);

  const handleSubmitAnswer = async () => {
    if (!currentAnswer.trim() || isSubmitting) return;

    setIsSubmitting(true);

    // 添加用户答案到消息列表
    const answerMessage: ChatMessageType = {
      id: `answer-${currentRoundState}`,
      type: 'answer',
      content: currentAnswer,
      round: currentRoundState,
      timestamp: new Date(),
    };

    setMessages(prev => [...prev, answerMessage]);
    const submittedAnswer = currentAnswer;
    setCurrentAnswer('');

    try {
      const response = await onAnswerSubmit(currentRoundState, submittedAnswer);

      // 添加评估结果到消息列表
      const evaluationMessage: ChatMessageType = {
        id: `evaluation-${currentRoundState}`,
        type: 'evaluation',
        content: `本轮得分：${response.evaluation.overall_score.toFixed(1)}/10`,
        round: currentRoundState,
        timestamp: new Date(),
        evaluation: response.evaluation,
      };

      setMessages(prev => [...prev, evaluationMessage]);

      // 检查是否完成
      if (response.is_complete) {
        setTimeout(() => {
          onComplete(response.career_advice);
        }, 2000);
      } else if (response.next_question && response.next_round) {
        // 添加下一轮问题
        setTimeout(() => {
          const nextQuestionMessage: ChatMessageType = {
            id: `question-${response.next_round}`,
            type: 'question',
            content: response.next_question!.question,
            round: response.next_round,
            timestamp: new Date(),
            question: response.next_question!,
          };

          setMessages(prev => [...prev, nextQuestionMessage]);
          setCurrentQuestion(response.next_question!);
          setCurrentRoundState(response.next_round!);
        }, 1000);
      }
    } catch (error: any) {
      console.error('Submit answer error:', error);

      // 添加错误消息
      const errorMessage: ChatMessageType = {
        id: `error-${currentRoundState}`,
        type: 'evaluation',
        content: `提交失败：${error.message}`,
        round: currentRoundState,
        timestamp: new Date(),
      };

      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setIsSubmitting(false);
    }
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSubmitAnswer();
    }
  };

  const progressPercentage = (currentRoundState / totalRounds) * 100;

  return (
    <div className="flex flex-col h-screen">
      {/* Header */}
      <div className="bg-white border-b border-secondary-200 px-4 py-4">
        <div className="max-w-4xl mx-auto">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-3">
              <div className="w-10 h-10 bg-primary-100 rounded-full flex items-center justify-center">
                <MessageCircle className="w-5 h-5 text-primary-600" />
              </div>
              <div>
                <h1 className="text-lg font-semibold text-secondary-900">AI面试进行中</h1>
                <p className="text-sm text-secondary-600">Session ID: {sessionId.slice(0, 8)}...</p>
              </div>
            </div>

            <div className="flex items-center space-x-4">
              <div className="text-right">
                <div className="text-sm font-medium text-secondary-900">
                  第 {currentRoundState} / {totalRounds} 轮
                </div>
                <div className="text-xs text-secondary-500">
                  预计剩余 {totalRounds - currentRoundState} 个问题
                </div>
              </div>

              <div className="w-16 h-16 relative">
                <svg className="transform -rotate-90 w-16 h-16">
                  <circle
                    cx="32"
                    cy="32"
                    r="28"
                    stroke="currentColor"
                    strokeWidth="4"
                    fill="none"
                    className="text-secondary-200"
                  />
                  <circle
                    cx="32"
                    cy="32"
                    r="28"
                    stroke="currentColor"
                    strokeWidth="4"
                    fill="none"
                    strokeDasharray={`${progressPercentage * 1.76} 176`}
                    className="text-primary-600 transition-all duration-500"
                  />
                </svg>
                <div className="absolute inset-0 flex items-center justify-center">
                  <span className="text-sm font-semibold text-secondary-900">
                    {Math.round(progressPercentage)}%
                  </span>
                </div>
              </div>
            </div>
          </div>

          {/* Progress Bar */}
          <div className="mt-4">
            <div className="w-full bg-secondary-200 rounded-full h-2">
              <div
                className="bg-primary-600 h-2 rounded-full transition-all duration-500"
                style={{ width: `${progressPercentage}%` }}
              />
            </div>
          </div>
        </div>
      </div>

      {/* Messages */}
      <div className="flex-1 overflow-y-auto px-4 py-6">
        <div className="max-w-4xl mx-auto space-y-6">
          {messages.map((message) => (
            <div key={message.id} className="space-y-2">
              {message.type === 'question' && (
                <div className="flex items-start space-x-3">
                  <div className="w-8 h-8 bg-primary-100 rounded-full flex items-center justify-center flex-shrink-0">
                    <MessageCircle className="w-4 h-4 text-primary-600" />
                  </div>
                  <div className="flex-1">
                    <div className="flex items-center space-x-2 mb-1">
                      <span className="text-sm font-medium text-secondary-900">AI面试官</span>
                      <span className="text-xs text-secondary-500">
                        第{message.round}轮 • {message.timestamp.toLocaleTimeString()}
                      </span>
                      {message.question && (
                        <span className="px-2 py-0.5 text-xs bg-primary-100 text-primary-800 rounded-full">
                          {message.question.category}
                        </span>
                      )}
                    </div>
                    <div className="bg-white border border-secondary-200 rounded-lg p-4">
                      <p className="text-secondary-900 whitespace-pre-wrap">{message.content}</p>
                      {message.question?.why_ask && (
                        <div className="mt-3 pt-3 border-t border-secondary-100">
                          <p className="text-sm text-secondary-600">
                            <span className="font-medium">考察目的：</span>{message.question.why_ask}
                          </p>
                        </div>
                      )}
                    </div>
                  </div>
                </div>
              )}

              {message.type === 'answer' && (
                <div className="flex items-start space-x-3 justify-end">
                  <div className="flex-1 max-w-[80%]">
                    <div className="flex items-center justify-end space-x-2 mb-1">
                      <span className="text-xs text-secondary-500">
                        {message.timestamp.toLocaleTimeString()}
                      </span>
                      <span className="text-sm font-medium text-secondary-900">您</span>
                    </div>
                    <div className="bg-primary-50 border border-primary-200 rounded-lg p-4">
                      <p className="text-secondary-900 whitespace-pre-wrap">{message.content}</p>
                    </div>
                  </div>
                  <div className="w-8 h-8 bg-primary-600 rounded-full flex items-center justify-center flex-shrink-0">
                    <span className="text-white text-sm font-medium">我</span>
                  </div>
                </div>
              )}

              {message.type === 'evaluation' && (
                <div className="flex items-start space-x-3">
                  <div className={`w-8 h-8 rounded-full flex items-center justify-center flex-shrink-0 ${
                    message.evaluation ? 'bg-success-100' : 'bg-error-100'
                  }`}>
                    {message.evaluation ? (
                      <TrendingUp className="w-4 h-4 text-success-600" />
                    ) : (
                      <AlertCircle className="w-4 h-4 text-error-600" />
                    )}
                  </div>
                  <div className="flex-1">
                    <div className="flex items-center space-x-2 mb-1">
                      <span className="text-sm font-medium text-secondary-900">
                        {message.evaluation ? 'AI评分专家' : '系统'}
                      </span>
                      <span className="text-xs text-secondary-500">
                        {message.timestamp.toLocaleTimeString()}
                      </span>
                    </div>
                    <div className={`border rounded-lg p-4 ${
                      message.evaluation
                        ? 'bg-success-50 border-success-200'
                        : 'bg-error-50 border-error-200'
                    }`}>
                      {message.evaluation ? (
                        <div className="space-y-3">
                          {/* 总分 */}
                          <div className="flex items-center justify-between">
                            <span className="font-medium text-secondary-900">本轮得分</span>
                            <div className="flex items-center space-x-2">
                              <span className={`text-2xl font-bold ${getScoreColor(message.evaluation.overall_score)}`}>
                                {message.evaluation.overall_score.toFixed(1)}
                              </span>
                              <span className="text-sm text-secondary-500">/10</span>
                              <span className={`px-2 py-1 text-xs rounded-full ${getScoreColor(message.evaluation.overall_score)} bg-opacity-10`}>
                                {getScoreGrade(message.evaluation.overall_score)}
                              </span>
                            </div>
                          </div>

                          {/* 分项得分 */}
                          <div className="grid grid-cols-2 md:grid-cols-5 gap-3">
                            {Object.entries(message.evaluation.dimension_scores).map(([category, dimensionData]) => (
                              <div key={category} className="text-center">
                                <div className="text-xs text-secondary-600 mb-1">
                                  {category === 'completeness' && '完整性'}
                                  {category === 'clarity' && '清晰度'}
                                  {category === 'data_driven' && '数据支撑'}
                                  {category === 'technical_depth' && '技术深度'}
                                  {category === 'product_thinking' && '产品思维'}
                                </div>
                                <div className={`text-lg font-semibold ${getScoreColor(dimensionData.score)}`}>
                                  {dimensionData.score.toFixed(1)}
                                </div>
                              </div>
                            ))}
                          </div>

                          {/* 优点和改进点 */}
                          {message.evaluation.strengths.length > 0 && (
                            <div>
                              <div className="flex items-center space-x-1 mb-2">
                                <CheckCircle className="w-4 h-4 text-success-600" />
                                <span className="text-sm font-medium text-success-800">亮点</span>
                              </div>
                              <ul className="space-y-1">
                                {message.evaluation.strengths.map((strength, index) => (
                                  <li key={index} className="text-sm text-secondary-700 flex items-start space-x-2">
                                    <span className="text-success-600 mt-1">•</span>
                                    <span>{strength}</span>
                                  </li>
                                ))}
                              </ul>
                            </div>
                          )}

                          {message.evaluation.weaknesses.length > 0 && (
                            <div>
                              <div className="flex items-center space-x-1 mb-2">
                                <AlertCircle className="w-4 h-4 text-warning-600" />
                                <span className="text-sm font-medium text-warning-800">改进建议</span>
                              </div>
                              <ul className="space-y-1">
                                {message.evaluation.weaknesses.map((area, index) => (
                                  <li key={index} className="text-sm text-secondary-700 flex items-start space-x-2">
                                    <span className="text-warning-600 mt-1">•</span>
                                    <span>{area}</span>
                                  </li>
                                ))}
                              </ul>
                            </div>
                          )}
                        </div>
                      ) : (
                        <p className="text-error-800">{message.content}</p>
                      )}
                    </div>
                  </div>
                </div>
              )}
            </div>
          ))}

          {isSubmitting && (
            <div className="flex items-start space-x-3">
              <div className="w-8 h-8 bg-secondary-100 rounded-full flex items-center justify-center">
                <div className="w-4 h-4 border-2 border-secondary-300 border-t-primary-600 rounded-full animate-spin"></div>
              </div>
              <div className="flex-1">
                <div className="text-sm text-secondary-600">
                  AI正在评估您的答案<span className="loading-dots"></span>
                </div>
              </div>
            </div>
          )}

          <div ref={messagesEndRef} />
        </div>
      </div>

      {/* Input Area */}
      <div className="bg-white border-t border-secondary-200 px-4 py-4">
        <div className="max-w-4xl mx-auto">
          <div className="flex items-end space-x-3">
            <div className="flex-1">
              <textarea
                ref={textareaRef}
                value={currentAnswer}
                onChange={(e) => setCurrentAnswer(e.target.value)}
                onKeyPress={handleKeyPress}
                placeholder="请输入您的答案（按 Enter 发送，Shift+Enter 换行）..."
                disabled={isSubmitting}
                className="textarea min-h-[60px] max-h-[200px] resize-none disabled:opacity-50"
              />
              <div className="text-xs text-secondary-500 mt-1 text-right">
                {currentAnswer.length} 个字符
              </div>
            </div>

            <button
              onClick={handleSubmitAnswer}
              disabled={!currentAnswer.trim() || isSubmitting}
              className="btn-primary px-6 py-3 h-[60px] disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {isSubmitting ? (
                <div className="w-5 h-5 border-2 border-white border-t-transparent rounded-full animate-spin"></div>
              ) : (
                <Send className="w-5 h-5" />
              )}
            </button>
          </div>

          <div className="mt-3 flex items-center justify-between">
            <div className="text-xs text-secondary-500">
              提示：详细回答问题，使用STAR结构（情境、任务、行动、结果），提供具体数据支撑
            </div>
            <div className="flex items-center space-x-2 text-xs text-secondary-500">
              <Clock className="w-3 h-3" />
              <span>面试时长：{Math.round((Date.now() - messages[0].timestamp.getTime()) / 60000)} 分钟</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}