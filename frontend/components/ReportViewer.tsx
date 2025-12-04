'use client';

import { useState } from 'react';
import {
  Download,
  Share,
  ArrowLeft,
  TrendingUp,
  TrendingDown,
  Minus,
  Star,
  Target,
  BookOpen,
  Award,
  CheckCircle,
  AlertCircle,
  BarChart3,
  PieChart,
} from 'lucide-react';
import {
  RadarChart,
  PolarGrid,
  PolarAngleAxis,
  PolarRadiusAxis,
  Radar,
  ResponsiveContainer,
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
} from 'recharts';
import { InterviewReport, DimensionScores } from '@/types';
import { getScoreColor, getScoreGrade, formatDate, copyToClipboard } from '@/lib/utils';

interface ReportViewerProps {
  sessionId: string;
  report: InterviewReport | null;
  onBackToHome: () => void;
  onStartNewInterview: () => void;
}

export function ReportViewer({
  sessionId,
  report,
  onBackToHome,
  onStartNewInterview,
}: ReportViewerProps) {
  const [activeTab, setActiveTab] = useState<'overview' | 'details' | 'advice'>('overview');
  const [isDownloading, setIsDownloading] = useState<boolean>(false);
  const [isSharing, setIsSharing] = useState<boolean>(false);

  if (!report) {
    return (
      <div className="text-center py-12">
        <div className="w-16 h-16 border-4 border-primary-200 border-t-primary-600 rounded-full animate-spin mx-auto mb-4"></div>
        <p className="text-secondary-600">正在加载报告...</p>
      </div>
    );
  }

  const handleDownload = async () => {
    setIsDownloading(true);
    try {
      // 创建报告文本内容
      const reportContent = generateReportText(report);
      const blob = new Blob([reportContent], { type: 'text/plain;charset=utf-8' });
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `InterviewAI_Report_${sessionId.slice(0, 8)}_${new Date().toISOString().split('T')[0]}.txt`;
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      URL.revokeObjectURL(url);
    } catch (error) {
      console.error('Download error:', error);
    } finally {
      setIsDownloading(false);
    }
  };

  const handleShare = async () => {
    setIsSharing(true);
    try {
      const shareUrl = `${window.location.origin}/report/${sessionId}`;
      const success = await copyToClipboard(shareUrl);
      if (success) {
        alert('报告链接已复制到剪贴板');
      }
    } catch (error) {
      console.error('Share error:', error);
    } finally {
      setIsSharing(false);
    }
  };

  // 计算平均分维度得分
  const calculateAverageScores = () => {
    const dimensions: Array<keyof DimensionScores> = ['completeness', 'clarity', 'data_driven', 'technical_depth', 'product_thinking'];
    return dimensions.map(dim => {
      const totalScore = report.evaluation_results.reduce((sum, eval_result) =>
        sum + eval_result.dimension_scores[dim].score, 0);
      const averageScore = totalScore / report.evaluation_results.length;

      let category = '';
      switch(dim) {
        case 'completeness': category = '完整性'; break;
        case 'clarity': category = '清晰度'; break;
        case 'data_driven': category = '数据支撑'; break;
        case 'technical_depth': category = '技术深度'; break;
        case 'product_thinking': category = '产品思维'; break;
      }

      return {
        category,
        score: averageScore,
        fullMark: 10,
      };
    });
  };

  const radarData = calculateAverageScores();

  // 计算平均分
  const averageScore = report.evaluation_results.reduce((sum, eval_result) => sum + eval_result.overall_score, 0) / report.evaluation_results.length;

  // 准备趋势图数据
  const trendData = report.interview_history.map((item, index) => ({
    round: `第${index + 1}轮`,
    score: item.evaluation.overall_score,
    completeness: item.evaluation.dimension_scores.completeness.score,
    clarity: item.evaluation.dimension_scores.clarity.score,
  }));

  const generateReportText = (report: InterviewReport): string => {
    return `
InterviewAI 面试报告
================

会话ID: ${report.session_id}
生成时间: ${formatDate(new Date(), 'long')}

总体表现
--------
平均得分: 计算中/10
最强项: 计算中
待提升项: 计算中
表现趋势: 保持稳定

简历分析
--------
${report.resume_analysis.overall_assessment}

核心优势:
${report.resume_analysis.strengths.map(s => `- ${s}`).join('\n')}

待改进点:
${report.resume_analysis.weak_points.map(w => `- ${w}`).join('\n')}

面试详情
--------
${report.interview_history.map((item, index) => `
第${index + 1}轮 (${item.question.category})
问题: ${item.question.question}
回答得分: ${item.evaluation.overall_score.toFixed(1)}/10
亮点: ${item.evaluation.strengths.join(', ')}
改进建议: ${item.evaluation.weaknesses.join(', ')}
`).join('\n')}

职业建议
--------
${report.career_advice.overall_performance}

改进重点:
${report.career_advice.improvement_areas.map(area => `
${area.area} (当前${area.current_level.toFixed(1)} -> 目标${area.target_level.toFixed(1)})
- 差距分析: ${area.gap_analysis}
- 行动计划: ${area.actions.join(', ')}
- 时间规划: ${area.timeline}
`).join('\n')}

下一步行动:
${report.career_advice.next_steps.map(step => `- ${step}`).join('\n')}

推荐资源:
${report.career_advice.learning_plan.recommended_resources.map(resource => `- ${resource.title} (${resource.type})`).join('\n')}

---
报告由 InterviewAI 生成 | 基于 MetaGPT 多智能体技术
`;
  };

  return (
    <div className="min-h-screen">
      {/* Header */}
      <div className="bg-white border-b border-secondary-200">
        <div className="max-w-6xl mx-auto px-4 py-6">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-4">
              <button
                onClick={onBackToHome}
                className="p-2 hover:bg-secondary-100 rounded-lg transition-colors"
              >
                <ArrowLeft className="w-5 h-5 text-secondary-600" />
              </button>
              <div>
                <h1 className="text-2xl font-bold text-secondary-900">面试报告</h1>
                <p className="text-sm text-secondary-600">
                  Session ID: {sessionId} • {formatDate(new Date(), 'short')}
                </p>
              </div>
            </div>

            <div className="flex items-center space-x-3">
              <button
                onClick={handleShare}
                disabled={isSharing}
                className="btn-outline px-4 py-2 flex items-center space-x-2 disabled:opacity-50"
              >
                {isSharing ? (
                  <div className="w-4 h-4 border-2 border-current border-t-transparent rounded-full animate-spin"></div>
                ) : (
                  <Share className="w-4 h-4" />
                )}
                <span>分享</span>
              </button>
              <button
                onClick={handleDownload}
                disabled={isDownloading}
                className="btn-primary px-4 py-2 flex items-center space-x-2 disabled:opacity-50"
              >
                {isDownloading ? (
                  <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin"></div>
                ) : (
                  <Download className="w-4 h-4" />
                )}
                <span>下载</span>
              </button>
            </div>
          </div>
        </div>
      </div>

      {/* Content */}
      <div className="max-w-6xl mx-auto px-4 py-8">
        {/* Overview Cards */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
          <div className="card p-6">
            <div className="flex items-center justify-between mb-2">
              <Star className="w-8 h-8 text-warning-500" />
              <span className={`text-2xl font-bold ${getScoreColor(averageScore)}`}>
                {averageScore.toFixed(1)}
              </span>
            </div>
            <h3 className="font-semibold text-secondary-900">平均得分</h3>
            <p className="text-sm text-secondary-600">{getScoreGrade(averageScore)}</p>
          </div>

          <div className="card p-6">
            <div className="flex items-center justify-between mb-2">
              <Award className="w-8 h-8 text-success-500" />
              <span className="text-lg font-semibold text-success-600">计算中</span>
            </div>
            <h3 className="font-semibold text-secondary-900">最强项</h3>
            <p className="text-sm text-secondary-600">继续保持优势</p>
          </div>

          <div className="card p-6">
            <div className="flex items-center justify-between mb-2">
              <Target className="w-8 h-8 text-primary-500" />
              <span className="text-lg font-semibold text-primary-600">计算中</span>
            </div>
            <h3 className="font-semibold text-secondary-900">待提升项</h3>
            <p className="text-sm text-secondary-600">重点改进领域</p>
          </div>

          <div className="card p-6">
            <div className="flex items-center justify-between mb-2">
              <Minus className="w-8 h-8 text-warning-500" />
              <span className="text-lg font-semibold text-secondary-600">
                保持稳定
              </span>
            </div>
            <h3 className="font-semibold text-secondary-900">表现趋势</h3>
            <p className="text-sm text-secondary-600">面试过程中的变化</p>
          </div>
        </div>

        {/* Tabs */}
        <div className="border-b border-secondary-200 mb-8">
          <nav className="flex space-x-8">
            {[
              { id: 'overview', label: '总体概览', icon: BarChart3 },
              { id: 'details', label: '详细回顾', icon: PieChart },
              { id: 'advice', label: '改进建议', icon: BookOpen },
            ].map((tab) => (
              <button
                key={tab.id}
                onClick={() => setActiveTab(tab.id as any)}
                className={`
                  py-2 px-1 border-b-2 font-medium text-sm transition-colors
                  ${activeTab === tab.id
                    ? 'border-primary-500 text-primary-600'
                    : 'border-transparent text-secondary-500 hover:text-secondary-700 hover:border-secondary-300'
                  }
                `}
              >
                <div className="flex items-center space-x-2">
                  <tab.icon className="w-4 h-4" />
                  <span>{tab.label}</span>
                </div>
              </button>
            ))}
          </nav>
        </div>

        {/* Tab Content */}
        <div className="space-y-8">
          {activeTab === 'overview' && (
            <div className="space-y-8">
              {/* Charts */}
              <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
                {/* Radar Chart */}
                <div className="card p-6">
                  <h3 className="text-lg font-semibold text-secondary-900 mb-4">能力维度分析</h3>
                  <ResponsiveContainer width="100%" height={300}>
                    <RadarChart data={radarData}>
                      <PolarGrid strokeDasharray="3 3" />
                      <PolarAngleAxis dataKey="category" />
                      <PolarRadiusAxis angle={90} domain={[0, 10]} />
                      <Radar
                        name="得分"
                        dataKey="score"
                        stroke="#3b82f6"
                        fill="#3b82f6"
                        fillOpacity={0.6}
                      />
                    </RadarChart>
                  </ResponsiveContainer>
                </div>

                {/* Trend Chart */}
                <div className="card p-6">
                  <h3 className="text-lg font-semibold text-secondary-900 mb-4">表现趋势</h3>
                  <ResponsiveContainer width="100%" height={300}>
                    <LineChart data={trendData}>
                      <CartesianGrid strokeDasharray="3 3" />
                      <XAxis dataKey="round" />
                      <YAxis domain={[0, 10]} />
                      <Tooltip />
                      <Legend />
                      <Line type="monotone" dataKey="score" stroke="#3b82f6" strokeWidth={2} name="总分" />
                      <Line type="monotone" dataKey="completeness" stroke="#10b981" strokeWidth={2} name="完整性" />
                      <Line type="monotone" dataKey="clarity" stroke="#f59e0b" strokeWidth={2} name="清晰度" />
                    </LineChart>
                  </ResponsiveContainer>
                </div>
              </div>

              {/* Resume Analysis */}
              <div className="card p-6">
                <h3 className="text-lg font-semibold text-secondary-900 mb-4">简历分析摘要</h3>
                <p className="text-secondary-700 mb-4">{report.resume_analysis.overall_assessment}</p>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                  <div>
                    <h4 className="font-medium text-secondary-900 mb-2 flex items-center space-x-2">
                      <CheckCircle className="w-4 h-4 text-success-600" />
                      <span>核心优势</span>
                    </h4>
                    <ul className="space-y-1">
                      {report.resume_analysis.strengths.map((strength, index) => (
                        <li key={index} className="text-sm text-secondary-700 flex items-start space-x-2">
                          <span className="text-success-600 mt-1">•</span>
                          <span>{strength}</span>
                        </li>
                      ))}
                    </ul>
                  </div>
                  <div>
                    <h4 className="font-medium text-secondary-900 mb-2 flex items-center space-x-2">
                      <AlertCircle className="w-4 h-4 text-warning-600" />
                      <span>改进机会</span>
                    </h4>
                    <ul className="space-y-1">
                      {report.resume_analysis.weak_points.map((weakness, index) => (
                        <li key={index} className="text-sm text-secondary-700 flex items-start space-x-2">
                          <span className="text-warning-600 mt-1">•</span>
                          <span>{weakness}</span>
                        </li>
                      ))}
                    </ul>
                  </div>
                </div>
              </div>
            </div>
          )}

          {activeTab === 'details' && (
            <div className="space-y-6">
              {report.interview_history.map((item, index) => (
                <div key={index} className="card p-6">
                  <div className="flex items-center justify-between mb-4">
                    <h3 className="text-lg font-semibold text-secondary-900">
                      第{index + 1}轮 - {item.question.category}
                    </h3>
                    <div className="flex items-center space-x-2">
                      <span className={`text-lg font-bold ${getScoreColor(item.evaluation.overall_score)}`}>
                        {item.evaluation.overall_score.toFixed(1)}/10
                      </span>
                      <span className="px-2 py-1 text-xs rounded-full bg-primary-100 text-primary-800">
                        {getScoreGrade(item.evaluation.overall_score)}
                      </span>
                    </div>
                  </div>

                  <div className="space-y-4">
                    <div>
                      <h4 className="font-medium text-secondary-900 mb-2">面试官问题</h4>
                      <div className="bg-secondary-50 rounded-lg p-4">
                        <p className="text-secondary-800">{item.question.question}</p>
                        <p className="text-sm text-secondary-600 mt-2">
                          <strong>考察目的：</strong>{item.question.why_ask}
                        </p>
                      </div>
                    </div>

                    <div>
                      <h4 className="font-medium text-secondary-900 mb-2">您的回答</h4>
                      <div className="bg-primary-50 rounded-lg p-4">
                        <p className="text-secondary-800 whitespace-pre-wrap">{item.answer}</p>
                      </div>
                    </div>

                    <div>
                      <h4 className="font-medium text-secondary-900 mb-2">评估结果</h4>
                      <div className="grid grid-cols-2 md:grid-cols-5 gap-4 mb-4">
                        {Object.entries(item.evaluation.dimension_scores).map(([category, dimensionData]) => (
                          <div key={category} className="text-center p-3 bg-secondary-50 rounded-lg">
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

                      {item.evaluation.strengths.length > 0 && (
                        <div className="mb-3">
                          <h5 className="text-sm font-medium text-success-800 mb-2">亮点表现</h5>
                          <ul className="space-y-1">
                            {item.evaluation.strengths.map((strength, idx) => (
                              <li key={idx} className="text-sm text-secondary-700 flex items-start space-x-2">
                                <CheckCircle className="w-3 h-3 text-success-600 mt-0.5 flex-shrink-0" />
                                <span>{strength}</span>
                              </li>
                            ))}
                          </ul>
                        </div>
                      )}

                      {item.evaluation.weaknesses.length > 0 && (
                        <div>
                          <h5 className="text-sm font-medium text-warning-800 mb-2">改进建议</h5>
                          <ul className="space-y-1">
                            {item.evaluation.weaknesses.map((area, idx) => (
                              <li key={idx} className="text-sm text-secondary-700 flex items-start space-x-2">
                                <AlertCircle className="w-3 h-3 text-warning-600 mt-0.5 flex-shrink-0" />
                                <span>{area}</span>
                              </li>
                            ))}
                          </ul>
                        </div>
                      )}
                    </div>
                  </div>
                </div>
              ))}
            </div>
          )}

          {activeTab === 'advice' && (
            <div className="space-y-8">
              {/* Overall Performance */}
              <div className="card p-6">
                <h3 className="text-lg font-semibold text-secondary-900 mb-4">总体表现评价</h3>
                <p className="text-secondary-700 text-lg leading-relaxed">
                  {report.career_advice.overall_performance}
                </p>
              </div>

              {/* Improvement Areas */}
              <div className="card p-6">
                <h3 className="text-lg font-semibold text-secondary-900 mb-6">重点改进领域</h3>
                <div className="space-y-6">
                  {report.career_advice.improvement_areas.map((area, index) => (
                    <div key={index} className="border-l-4 border-primary-500 pl-6">
                      <div className="flex items-center justify-between mb-3">
                        <h4 className="text-lg font-medium text-secondary-900">{area.area}</h4>
                        <div className="flex items-center space-x-2">
                          <span className={`text-sm ${getScoreColor(area.current_level)}`}>
                            {area.current_level.toFixed(1)}
                          </span>
                          <span className="text-secondary-400">→</span>
                          <span className={`text-sm font-medium ${getScoreColor(area.target_level)}`}>
                            {area.target_level.toFixed(1)}
                          </span>
                        </div>
                      </div>

                      <div className="space-y-4">
                        <div>
                          <h5 className="text-sm font-medium text-secondary-900 mb-2">差距分析</h5>
                          <p className="text-secondary-700">{area.gap_analysis}</p>
                        </div>

                        <div>
                          <h5 className="text-sm font-medium text-secondary-900 mb-2">行动计划</h5>
                          <ul className="space-y-2">
                            {area.actions.map((action, idx) => (
                              <li key={idx} className="flex items-start space-x-2">
                                <CheckCircle className="w-4 h-4 text-primary-600 mt-0.5 flex-shrink-0" />
                                <span className="text-secondary-700">{action}</span>
                              </li>
                            ))}
                          </ul>
                        </div>

                        <div className="flex items-center justify-between pt-3 border-t border-secondary-100">
                          <span className="text-sm font-medium text-secondary-900">时间规划</span>
                          <span className="px-3 py-1 bg-primary-100 text-primary-800 rounded-full text-sm">
                            {area.timeline}
                          </span>
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              </div>

              {/* Next Steps */}
              <div className="card p-6">
                <h3 className="text-lg font-semibold text-secondary-900 mb-4">下一步行动</h3>
                <div className="space-y-3">
                  {report.career_advice.next_steps.map((step, index) => (
                    <div key={index} className="flex items-start space-x-3">
                      <div className="w-6 h-6 bg-primary-100 rounded-full flex items-center justify-center flex-shrink-0 mt-0.5">
                        <span className="text-xs font-bold text-primary-600">{index + 1}</span>
                      </div>
                      <span className="text-secondary-700">{step}</span>
                    </div>
                  ))}
                </div>
              </div>

              {/* Recommended Resources */}
              {report.career_advice.learning_plan.recommended_resources.length > 0 && (
                <div className="card p-6">
                  <h3 className="text-lg font-semibold text-secondary-900 mb-4">推荐学习资源</h3>
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    {report.career_advice.learning_plan.recommended_resources.map((resource, index) => (
                      <div key={index} className="flex items-center space-x-3 p-3 bg-secondary-50 rounded-lg">
                        <BookOpen className="w-5 h-5 text-secondary-600" />
                        <div>
                          <span className="text-secondary-700 font-medium">{resource.title}</span>
                          <span className="text-xs text-secondary-500 ml-2">({resource.type})</span>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          )}
        </div>

        {/* Action Buttons */}
        <div className="mt-12 text-center">
          <div className="inline-flex items-center space-x-4">
            <button
              onClick={onBackToHome}
              className="btn-outline px-6 py-3"
            >
              返回首页
            </button>
            <button
              onClick={onStartNewInterview}
              className="btn-primary px-6 py-3"
            >
              开始新面试
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}