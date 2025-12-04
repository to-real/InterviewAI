// Frontend TypeScript Types for InterviewAI
// Define all API response types and interfaces

// Basic types
export interface ChatMessage {
  id: string;
  type: 'user' | 'question' | 'evaluation' | 'answer';
  content: string;
  round?: number;
  timestamp: Date;
  question?: InterviewQuestion;
  evaluation?: Evaluation;
}

// Core question types
export interface InterviewQuestion {
  question_id: string;
  question: string;
  question_type: string;
  category: string;
  why_ask: string;
  expected_points: string[];
  difficulty_level: string;
  target_skills: string[];
  resume_reference?: string;
  follow_up_to?: string;
  estimated_time_minutes: number;
  max_time_minutes: number;
  generation_timestamp: string;
  llm_model_used?: string;
}

// Evaluation and scoring types
export interface DimensionScores {
  completeness: {
    score: number;
    level: string;
    reasoning: string;
  };
  clarity: {
    score: number;
    level: string;
    reasoning: string;
  };
  data_driven: {
    score: number;
    level: string;
    reasoning: string;
  };
  technical_depth: {
    score: number;
    level: string;
    reasoning: string;
  };
  product_thinking: {
    score: number;
    level: string;
    reasoning: string;
  };
}

export interface Evaluation {
  session_id: string;
  round_number: number;
  question_id: string;
  evaluation_timestamp: string;
  question_summary: string;
  question_type: string;
  expected_points: string[];
  answer_summary: string;
  answer_length: number;
  response_time_seconds: number;
  dimension_scores: DimensionScores;
  overall_score: number;
  performance_level: string;
  grade: string;
  strengths: string[];
  weaknesses: string[];
  detailed_feedback: string;
  improvement_suggestions: string[];
  next_steps: string[];
  evaluation_model: string;
  confidence_score: number;
  processing_time_seconds: number;
}

// API Request/Response types
export interface StartInterviewRequest {
  resume_text: string;
  target_position: string;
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
  next_round?: number;
  career_advice?: CareerAdvice;
}

export interface SessionStatus {
  session_id: string;
  status: string;
  current_round: number;
  total_rounds: number;
  created_at: string;
  updated_at?: string;
  completed_at?: string;
}

export interface InterviewReport {
  session_id: string;
  resume_analysis: ResumeAnalysis;
  interview_history: InterviewHistoryItem[];
  evaluation_results: Evaluation[];
  career_advice: CareerAdvice;
  completed_at: string;
  total_rounds: number;
}

export interface InterviewHistoryItem {
  round: number;
  question: InterviewQuestion;
  answer: string;
  evaluation: Evaluation;
  timestamp: string;
}

// Resume analysis types
export interface ResumeAnalysis {
  basic_info: Record<string, string>;
  experiences: Record<string, any>[];
  strengths: string[];
  weak_points: string[];
  overall_assessment: string;
  analysis_timestamp: string;
  extracted_skills: string[];
  experience_years: number;
  education_level: string;
  target_position_fit: string;
}

export interface CareerAdvice {
  overall_performance: string;
  top_strengths: string[];
  improvement_areas: ImprovementArea[];
  learning_plan: LearningPlan;
  next_steps: string[];
  advice_timestamp: string;
}

export interface ImprovementArea {
  area: string;
  current_level: number;
  target_level: number;
  gap_analysis: string;
  actions: string[];
  resources: string[];
  timeline: string;
}

export interface LearningPlan {
  immediate_actions: string[];
  short_term_goals: string[];
  long_term_development: string[];
  recommended_resources: Resource[];
  practice_suggestions: string[];
}

export interface Resource {
  title: string;
  type: 'article' | 'book' | 'course' | 'video' | 'tool';
  url?: string;
  description: string;
  difficulty_level: string;
  estimated_time: string;
}

// Health check types
export interface HealthResponse {
  status: string;
  service: string;
  llm_provider: string;
  model: string;
  timestamp: string;
}

// Error types
export interface APIError {
  error: string;
  detail?: string;
  code: string;
  timestamp: string;
}

// Position types
export interface Position {
  id: string;
  name: string;
  description: string;
  difficulty_level: string;
  required_skills: string[];
}

export const POSITIONS: Position[] = [
  {
    id: 'ai_pm_junior',
    name: 'AI产品经理 (初级)',
    description: '0-2年经验，专注于AI产品的基础功能设计和执行',
    difficulty_level: '初级',
    required_skills: ['需求分析', '原型设计', '数据分析', 'AI技术理解']
  },
  {
    id: 'ai_pm_mid',
    name: 'AI产品经理 (中级)',
    description: '2-5年经验，负责复杂的AI产品规划和项目管理',
    difficulty_level: '中级',
    required_skills: ['产品战略', '项目管理', '用户研究', '技术架构理解']
  },
  {
    id: 'ai_pm_senior',
    name: 'AI产品经理 (高级)',
    description: '5年以上经验，领导AI产品战略和团队管理',
    difficulty_level: '高级',
    required_skills: ['产品战略', '团队领导', '商业分析', '前沿技术洞察']
  },
  {
    id: 'ai_pm_tech',
    name: 'AI技术产品经理',
    description: '专注于AI技术栈和平台型产品设计',
    difficulty_level: '高级',
    required_skills: ['技术架构', '平台设计', 'API设计', 'DevOps理解']
  },
  {
    id: 'ai_pm_data',
    name: 'AI数据产品经理',
    description: '专注于数据驱动的AI产品设计和数据策略',
    difficulty_level: '中级',
    required_skills: ['数据策略', '数据治理', '机器学习理解', '数据可视化']
  }
];

// Utility types
export type MessageRole = 'user' | 'assistant' | 'system';
export type InterviewStatus = 'created' | 'in_progress' | 'completed' | 'abandoned';
export type PerformanceLevel = 'excellent' | 'good' | 'average' | 'needs_improvement';
export type TargetPosition = 'ai_pm_junior' | 'ai_pm_mid' | 'ai_pm_senior' | 'ai_pm_tech' | 'ai_pm_data';

// Form types
export interface UploadFormData {
  resume_text: string;
  target_position: string;
  difficulty_level?: string;
}

export interface AnswerFormData {
  answer: string;
  time_taken?: number;
}

// Component state types
export interface InterviewState {
  session_id?: string;
  current_round: number;
  total_rounds: number;
  status: InterviewStatus;
  current_question?: InterviewQuestion;
  messages: ChatMessage[];
  is_loading: boolean;
  error?: string;
}

export interface ReportState {
  session_id?: string;
  report_data?: InterviewReport;
  is_loading: boolean;
  error?: string;
}

// Export all types for easy importing
export type {
  // Add any additional type exports here if needed
};