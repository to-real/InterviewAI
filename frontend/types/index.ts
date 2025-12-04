// 基础类型定义
export interface ResumeAnalysis {
  basic_info: Record<string, string>;
  experiences: Array<{
    title: string;
    company: string;
    duration: string;
    description: string;
    achievements: string[];
  }>;
  strengths: string[];
  weak_points: string[];
  overall_assessment: string;
  score: number;
}

export interface InterviewQuestion {
  question: string;
  category: 'opening' | 'project' | 'technical' | 'scenario' | 'closing';
  purpose: string;
  expected_points: string[];
  difficulty: number;
}

export interface Evaluation {
  scores: {
    completeness: number;
    clarity: number;
    data_driven: number;
    technical_depth: number;
    product_thinking: number;
  };
  overall_score: number;
  strengths: string[];
  improvement_areas: string[];
  detailed_feedback: string;
}

export interface CareerAdvice {
  overall_performance: string;
  strengths: string[];
  improvement_areas: Array<{
    area: string;
    current_level: number;
    target_level: number;
    gap_analysis: string;
    actions: string[];
    resources: string[];
    timeline: string;
  }>;
  next_steps: string[];
  recommended_resources: string[];
}

// API请求/响应类型
export interface StartInterviewRequest {
  resume_text: string;
  target_position: 'ai_pm_junior' | 'ai_pm_mid' | 'ai_pm_senior' | 'pm_general' | 'technical_pm';
  user_id?: string;
}

export interface StartInterviewResponse {
  session_id: string;
  resume_analysis: ResumeAnalysis;
  first_question: InterviewQuestion;
  current_round: number;
  total_rounds: number;
}

export interface SubmitAnswerRequest {
  session_id: string;
  round_number: number;
  answer: string;
}

export interface SubmitAnswerResponse {
  evaluation: Evaluation;
  is_complete: boolean;
  next_question?: InterviewQuestion;
  next_round: number;
  career_advice?: CareerAdvice;
}

export interface SessionStatus {
  session_id: string;
  status: 'active' | 'completed' | 'expired';
  current_round: number;
  total_rounds: number;
  started_at: string;
  completed_at?: string;
  resume_analysis: ResumeAnalysis;
}

export interface InterviewReport {
  session_id: string;
  resume_analysis: ResumeAnalysis;
  interview_history: Array<{
    round: number;
    question: InterviewQuestion;
    answer: string;
    evaluation: Evaluation;
  }>;
  overall_performance: {
    average_score: number;
    best_category: string;
    worst_category: string;
    improvement_trend: 'improving' | 'stable' | 'declining';
  };
  career_advice: CareerAdvice;
}

// 健康检查相关
export interface HealthResponse {
  status: 'healthy' | 'unhealthy';
  timestamp: string;
  version: string;
  uptime: number;
  services: {
    api: 'healthy' | 'unhealthy';
    llm: 'healthy' | 'unhealthy';
    storage: 'healthy' | 'unhealthy';
  };
}

// 错误类型
export interface APIError {
  error: string;
  detail?: string;
  code?: string;
  timestamp: string;
}

// 组件Props类型
export interface ResumeUploadProps {
  onResumeUpload: (text: string) => void;
  isLoading?: boolean;
}

export interface InterviewChatProps {
  sessionId: string;
  initialQuestion: InterviewQuestion;
  currentRound: number;
  totalRounds: number;
  onAnswerSubmit: (round: number, answer: string) => Promise<SubmitAnswerResponse>;
  onComplete: (report: InterviewReport) => void;
}

export interface ReportViewerProps {
  sessionId: string;
  report?: InterviewReport;
  isLoading?: boolean;
}

// 状态管理类型
export interface InterviewState {
  sessionId: string | null;
  resumeAnalysis: ResumeAnalysis | null;
  currentRound: number;
  totalRounds: number;
  currentQuestion: InterviewQuestion | null;
  history: Array<{
    round: number;
    question: InterviewQuestion;
    answer: string;
    evaluation: Evaluation;
  }>;
  isLoading: boolean;
  error: string | null;
  isComplete: boolean;
}

export interface AppState {
  interview: InterviewState;
  user: {
    uploadedResume: string | null;
    targetPosition: StartInterviewRequest['target_position'];
  };
}

// 工具类型
export type Optional<T, K extends keyof T> = Omit<T, K> & Partial<Pick<T, K>>;
export type RequiredBy<T, K extends keyof T> = T & Required<Pick<T, K>>;