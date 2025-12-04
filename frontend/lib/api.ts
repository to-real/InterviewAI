import axios, { AxiosInstance, AxiosResponse } from 'axios';
import type {
  StartInterviewRequest,
  StartInterviewResponse,
  SubmitAnswerRequest,
  SubmitAnswerResponse,
  SessionStatus,
  InterviewReport,
  HealthResponse,
  APIError,
} from '@/types';

class InterviewAPI {
  private client: AxiosInstance;
  private baseURL: string;

  constructor(baseURL?: string) {
    this.baseURL = baseURL || process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

    this.client = axios.create({
      baseURL: this.baseURL,
      timeout: 30000, // 30秒超时
      headers: {
        'Content-Type': 'application/json',
      },
    });

    // 请求拦截器
    this.client.interceptors.request.use(
      (config) => {
        console.log(`API Request: ${config.method?.toUpperCase()} ${config.url}`);
        return config;
      },
      (error) => {
        console.error('API Request Error:', error);
        return Promise.reject(error);
      }
    );

    // 响应拦截器
    this.client.interceptors.response.use(
      (response: AxiosResponse) => {
        console.log(`API Response: ${response.status} ${response.config.url}`);
        return response;
      },
      (error) => {
        console.error('API Response Error:', error);
        return Promise.reject(this.handleError(error));
      }
    );
  }

  /**
   * 统一错误处理
   */
  private handleError(error: any): APIError {
    if (error.response) {
      // 服务器响应错误
      const { status, data } = error.response;
      return {
        error: data.error || data.detail || '服务器错误',
        detail: data.detail,
        code: status.toString(),
        timestamp: new Date().toISOString(),
      };
    } else if (error.request) {
      // 网络错误
      return {
        error: '网络连接失败',
        detail: '无法连接到服务器，请检查网络连接',
        code: 'NETWORK_ERROR',
        timestamp: new Date().toISOString(),
      };
    } else {
      // 其他错误
      return {
        error: '请求失败',
        detail: error.message || '未知错误',
        code: 'UNKNOWN_ERROR',
        timestamp: new Date().toISOString(),
      };
    }
  }

  /**
   * 开始面试
   */
  async startInterview(request: StartInterviewRequest): Promise<StartInterviewResponse> {
    try {
      const response = await this.client.post<StartInterviewResponse>(
        '/api/interview/start',
        request
      );
      return response.data;
    } catch (error) {
      throw this.handleError(error);
    }
  }

  /**
   * 提交答案
   */
  async submitAnswer(request: SubmitAnswerRequest): Promise<SubmitAnswerResponse> {
    try {
      const response = await this.client.post<SubmitAnswerResponse>(
        '/api/interview/answer',
        request
      );
      return response.data;
    } catch (error) {
      throw this.handleError(error);
    }
  }

  /**
   * 获取会话状态
   */
  async getSessionStatus(sessionId: string): Promise<SessionStatus> {
    try {
      const response = await this.client.get<SessionStatus>(
        `/api/interview/session/${sessionId}/status`
      );
      return response.data;
    } catch (error) {
      throw this.handleError(error);
    }
  }

  /**
   * 获取面试报告
   */
  async getInterviewReport(sessionId: string): Promise<InterviewReport> {
    try {
      const response = await this.client.get<InterviewReport>(
        `/api/interview/session/${sessionId}/report`
      );
      return response.data;
    } catch (error) {
      throw this.handleError(error);
    }
  }

  /**
   * 健康检查
   */
  async healthCheck(): Promise<HealthResponse> {
    try {
      const response = await this.client.get<HealthResponse>('/health');
      return response.data;
    } catch (error) {
      throw this.handleError(error);
    }
  }

  /**
   * 检查后端服务可用性
   */
  async checkAvailability(): Promise<boolean> {
    try {
      await this.healthCheck();
      return true;
    } catch {
      return false;
    }
  }

  /**
   * 取消请求（用于组件卸载时）
   */
  cancelRequest(): void {
    // 可以在这里实现请求取消逻辑
  }
}

// 创建单例实例
const apiClient = new InterviewAPI();

// 导出便捷方法
export const interviewAPI = {
  startInterview: (request: StartInterviewRequest) => apiClient.startInterview(request),
  submitAnswer: (request: SubmitAnswerRequest) => apiClient.submitAnswer(request),
  getSessionStatus: (sessionId: string) => apiClient.getSessionStatus(sessionId),
  getInterviewReport: (sessionId: string) => apiClient.getInterviewReport(sessionId),
  healthCheck: () => apiClient.healthCheck(),
  checkAvailability: () => apiClient.checkAvailability(),
};

// 导出类（用于创建自定义实例）
export { InterviewAPI };

// 导出类型
export type { APIError };