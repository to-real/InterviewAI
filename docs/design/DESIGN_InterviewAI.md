# InterviewAI 系统架构设计文档

> **创建日期：** 2025-10-28
> **文档版本：** v1.0
> **阶段：** Architect - 系统架构设计
> **基于：** ALIGNMENT_InterviewAI.md v1.0

---

## 📐 整体架构概览

### 系统架构图

```mermaid
graph TB
    subgraph "用户层"
        U[用户]
        UI[Next.js前端界面]
    end

    subgraph "API网关层"
        API[FastAPI网关]
        AUTH[认证中间件]
        RATE[限流中间件]
    end

    subgraph "业务服务层"
        RS[简历服务]
        IS[面试服务]
        ES[评估服务]
        AS[建议服务]
    end

    subgraph "MetaGPT智能体层"
        RA[ResumeAnalyzerAgent<br/>简历分析师 Alice]
        IE[InterviewerAgent<br/>面试官 Bob]
        SC[ScoringAgent<br/>评分专家 Carol]
        AD[CareerAdvisorAgent<br/>职业顾问 David]
        TM[TeamManager<br/>团队协调器]
    end

    subgraph "LLM抽象层"
        LP[LLMProvider接口]
        CP[ClaudeProvider]
        GP[GLMProvider]
        QP[QwenProvider]
        DP[DeepSeekProvider]
        BP[DoubaoProvider]
    end

    subgraph "外部服务"
        CL[Claude API]
        GL[GLM API]
        QW[Qwen API]
        DS[DeepSeek API]
        DB[Doubao API]
    end

    subgraph "数据层"
        CACHE[Redis缓存]
        TEMP[临时存储]
        LOGS[日志系统]
    end

    %% 连接关系
    U --> UI
    UI --> API
    API --> AUTH
    AUTH --> RATE
    RATE --> RS
    RATE --> IS
    RATE --> ES
    RATE --> AS

    RS --> TM
    IS --> TM
    ES --> TM
    AS --> TM

    TM --> RA
    TM --> IE
    TM --> SC
    TM --> AD

    RA --> LP
    IE --> LP
    SC --> LP
    AD --> LP

    LP --> CP
    LP --> GP
    LP --> QP
    LP --> DP
    LP --> BP

    CP --> CL
    GP --> GL
    QP --> QW
    DP --> DS
    BP --> DB

    TM --> CACHE
    API --> TEMP
    API --> LOGS
```

### 核心设计原则

1. **分层架构**：清晰的职责分离，便于维护和扩展
2. **Agent协作**：基于MetaGPT的多智能体协作机制
3. **模型抽象**：统一的LLM接口，支持多模型切换
4. **无状态设计**：服务层无状态，便于水平扩展
5. **缓存优先**：合理使用缓存，降低LLM调用成本
6. **隐私保护**：数据最小化，自动清理机制

---

## 🤖 MetaGPT智能体架构

### Agent协作流程图

```mermaid
sequenceDiagram
    participant U as 用户
    participant API as FastAPI
    participant TM as TeamManager
    participant RA as ResumeAnalyzer
    participant IE as Interviewer
    participant SC as ScoringAgent
    participant AD as CareerAdvisor
    participant LLM as LLMProvider

    Note over U,AD: 阶段1：简历分析
    U->>API: 上传简历
    API->>TM: 启动简历分析
    TM->>RA: 分析简历内容
    RA->>LLM: 调用LLM分析
    LLM-->>RA: 返回分析结果
    RA-->>TM: 简历分析报告
    TM-->>API: 分析完成
    API-->>U: 显示分析结果

    Note over U,AD: 阶段2：面试循环（10轮）
    loop 第1-10轮
        U->>API: 请求下一问题
        API->>TM: 生成面试问题
        TM->>IE: 生成针对性问题
        IE->>LLM: 基于简历和历史生成问题
        LLM-->>IE: 返回面试问题
        IE-->>TM: 问题内容
        TM-->>API: 返回问题
        API-->>U: 显示问题

        U->>API: 提交回答
        API->>TM: 评分分析
        TM->>SC: 评估回答质量
        SC->>LLM: 多维度评分
        LLM-->>SC: 评分结果
        SC-->>TM: 评分报告
        TM-->>API: 评分完成
        API-->>U: 显示评分
    end

    Note over U,AD: 阶段3：职业建议
    API->>TM: 生成最终建议
    TM->>AD: 基于面试历史生成建议
    AD->>LLM: 分析表现并生成建议
    LLM-->>AD: 职业发展建议
    AD-->>TM: 建议报告
    TM-->>API: 建议完成
    API-->>U: 显示最终报告
```

### Agent角色定义

#### 1. ResumeAnalyzerAgent (Alice) - 简历分析师

```python
class ResumeAnalyzerAgent(BaseAgent):
    """简历分析师 - 深度分析简历内容，识别优势和潜在问题"""

    name: str = "Alice"
    profile: str = "资深简历分析师和面试专家"
    goal: str = "深入分析候选人简历，识别优势和潜在追问点"
    constraints: str = "必须客观、专业，提供可执行的分析结果"

    async def analyze_resume(self, resume_text: str) -> ResumeAnalysis:
        """执行简历分析的主要逻辑"""
        pass
```

**核心能力：**
- 信息提取：基本信息、教育背景、工作经历、项目经验
- 优势识别：技能匹配度、项目亮点、成长轨迹
- 问题发现：经验缺失、技能短板、潜在追问点
- 竞争力评估：整体竞争力评分、改进建议

#### 2. InterviewerAgent (Bob) - 面试官

```python
class InterviewerAgent(BaseAgent):
    """面试官 - 结构化提问，全面评估候选人能力"""

    name: str = "Bob"
    profile: str = "严谨但友好的AI产品经理面试官"
    goal: str = "通过结构化提问，全面评估候选人能力"
    constraints: str = "问题要有针对性，难度要递进，氛围要友好"

    async def generate_question(
        self,
        resume_analysis: ResumeAnalysis,
        conversation_history: List[Dict],
        round_num: int
    ) -> InterviewQuestion:
        """生成针对性面试问题"""
        pass
```

**面试策略（10轮）：**
- **第1轮**：开场白和自我介绍
- **第2-5轮**：深挖简历项目（STAR追问）
- **第6-8轮**：技术理解和产品思维
- **第9-10轮**：高阶思考和情景案例

#### 3. ScoringAgent (Carol) - 评分专家

```python
class ScoringAgent(BaseAgent):
    """评分专家 - 多维度评估候选人回答质量"""

    name: str = "Carol"
    profile: str = "客观的面试评估专家"
    goal: str = "多维度评估候选人回答质量"
    constraints: str = "评分要有依据，反馈要具体可执行"

    async def score_answer(
        self,
        question: InterviewQuestion,
        answer: str,
        context: Dict
    ) -> EvaluationResult:
        """执行5维度评分"""
        pass
```

**5个评分维度：**
1. **内容完整性** (25%): 是否全面回答问题
2. **逻辑清晰度** (25%): 表达结构化程度
3. **数据支撑** (20%): 是否有具体数据和案例
4. **技术深度** (15%): 技术理解程度
5. **产品思维** (15%): 用户视角和商业思考

#### 4. CareerAdvisorAgent (David) - 职业顾问

```python
class CareerAdvisorAgent(BaseAgent):
    """职业顾问 - 基于面试表现给出个性化建议"""

    name: str = "David"
    profile: str = "经验丰富的职业发展顾问"
    goal: str = "基于面试表现给出个性化改进建议"
    constraints: str = "建议要具体、可执行，包含学习资源"

    async def generate_advice(
        self,
        interview_history: List[Dict],
        resume_analysis: ResumeAnalysis
    ) -> CareerAdvice:
        """生成职业发展建议"""
        pass
```

**建议内容：**
- 整体表现总结
- 核心优势分析
- 需要提升的领域
- 具体学习计划
- 推荐学习资源
- 下一步行动建议

#### 5. TeamManager - 团队协调器

```python
class TeamManager:
    """团队协调器 - 统一管理4个Agent的协作"""

    def __init__(self):
        self.resume_analyzer = ResumeAnalyzerAgent()
        self.interviewer = InterviewerAgent()
        self.scorer = ScoringAgent()
        self.advisor = CareerAdvisorAgent()

    async def run_full_interview(
        self,
        resume_text: str
    ) -> InterviewResult:
        """执行完整的面试流程"""
        pass
```

---

## 📊 数据模型设计

### 核心数据模型

#### 1. 简历相关模型

```python
from pydantic import BaseModel, Field
from typing import List, Dict, Optional
from datetime import datetime
from enum import Enum

class ExperienceLevel(str, Enum):
    ENTRY = "entry"          # 应届生/转行者
    JUNIOR = "junior"        # 初级（1-3年）
    MIDDLE = "middle"        # 中级（3-5年）
    SENIOR = "senior"        # 高级（5年+）

class BasicInfo(BaseModel):
    """基本信息"""
    name: Optional[str] = Field(None, description="姓名")
    education: str = Field(..., description="教育背景")
    major: str = Field(..., description="专业")
    experience_years: Optional[int] = Field(None, description="工作年限")
    target_position: str = Field(..., description="目标职位")
    experience_level: ExperienceLevel = Field(..., description="经验级别")

class ProjectExperience(BaseModel):
    """项目经历"""
    name: str = Field(..., description="项目名称")
    role: str = Field(..., description="担任角色")
    duration: str = Field(..., description="项目周期")
    description: str = Field(..., description="项目描述")
    responsibilities: List[str] = Field(..., description="主要职责")
    achievements: List[str] = Field(..., description="主要成就")
    technologies: List[str] = Field(..., description="使用技术")
    challenges: List[str] = Field(default=[], description="遇到的挑战")

class ResumeAnalysis(BaseModel):
    """简历分析结果"""
    basic_info: BasicInfo = Field(..., description="基本信息")
    experiences: List[ProjectExperience] = Field(..., description="项目经历")
    skills: List[str] = Field(..., description="技能清单")
    strengths: List[str] = Field(..., description="核心优势")
    weak_points: List[str] = Field(..., description="潜在问题点")
    overall_assessment: str = Field(..., description="整体评估")
    competitive_score: float = Field(..., ge=0, le=10, description="竞争力评分")
    improvement_suggestions: List[str] = Field(..., description="改进建议")
    analysis_time: datetime = Field(default_factory=datetime.now)
```

#### 2. 面试相关模型

```python
class QuestionCategory(str, Enum):
    OPENING = "opening"        # 开场问题
    PROJECT = "project"        # 项目深挖
    TECHNICAL = "technical"    # 技术理解
    PRODUCT = "product"        # 产品思维
    SCENARIO = "scenario"      # 情景案例

class InterviewQuestion(BaseModel):
    """面试问题"""
    question: str = Field(..., description="问题内容")
    category: QuestionCategory = Field(..., description="问题类型")
    why_ask: str = Field(..., description="考察目的")
    expected_points: List[str] = Field(..., description="期待关键词")
    difficulty_level: int = Field(..., ge=1, le=10, description="难度等级")
    round_number: int = Field(..., ge=1, le=10, description="轮次")
    resume_reference: Optional[str] = Field(None, description="简历引用")

class InterviewRound(BaseModel):
    """面试轮次"""
    round_number: int = Field(..., ge=1, le=10)
    question: InterviewQuestion = Field(..., description="问题")
    answer: str = Field(..., description="用户回答")
    answer_time: datetime = Field(default_factory=datetime.now)

class InterviewSession(BaseModel):
    """面试会话"""
    session_id: str = Field(..., description="会话ID")
    resume_analysis: ResumeAnalysis = Field(..., description="简历分析")
    rounds: List[InterviewRound] = Field(default=[], description="面试轮次")
    current_round: int = Field(default=0, ge=0, le=10, description="当前轮次")
    start_time: datetime = Field(default_factory=datetime.now)
    end_time: Optional[datetime] = Field(None)
    status: str = Field(default="ongoing", description="状态")
```

#### 3. 评估相关模型

```python
class ScoringDimension(str, Enum):
    COMPLETENESS = "completeness"    # 内容完整性
    CLARITY = "clarity"              # 逻辑清晰度
    DATA_DRIVEN = "data_driven"      # 数据支撑
    TECHNICAL_DEPTH = "technical_depth"  # 技术深度
    PRODUCT_THINKING = "product_thinking"  # 产品思维

class EvaluationResult(BaseModel):
    """单次评估结果"""
    session_id: str = Field(..., description="会话ID")
    round_number: int = Field(..., description="轮次")
    scores: Dict[ScoringDimension, float] = Field(..., description="各维度评分")
    overall_score: float = Field(..., ge=0, le=10, description="总分")
    strengths: List[str] = Field(..., description="亮点")
    weaknesses: List[str] = Field(..., description="不足")
    detailed_feedback: str = Field(..., description="详细反馈")
    evaluation_time: datetime = Field(default_factory=datetime.now)

class FinalReport(BaseModel):
    """最终面试报告"""
    session_id: str = Field(..., description="会话ID")
    resume_analysis: ResumeAnalysis = Field(..., description="简历分析")
    interview_history: List[InterviewRound] = Field(..., description="面试历史")
    evaluations: List[EvaluationResult] = Field(..., description="评估结果")
    overall_performance: str = Field(..., description="整体表现")
    final_score: float = Field(..., ge=0, le=10, description="最终得分")
    top_strengths: List[str] = Field(..., description="突出优势")
    improvement_areas: List[Dict] = Field(..., description="提升领域")
    learning_plan: Dict = Field(..., description="学习计划")
    next_steps: List[str] = Field(..., description="下一步建议")
    report_time: datetime = Field(default_factory=datetime.now)
```

---

## 🌐 API接口设计

### RESTful API规范

#### 1. 简历分析接口

```python
# POST /api/v1/resume/analyze
{
    "resume_text": "简历内容",
    "file_type": "pdf|markdown|text"
}

# Response
{
    "success": true,
    "data": {
        "analysis_id": "uuid",
        "basic_info": {...},
        "experiences": [...],
        "strengths": [...],
        "weak_points": [...],
        "overall_assessment": "...",
        "competitive_score": 7.5
    }
}
```

#### 2. 面试会话接口

```python
# POST /api/v1/interview/start
{
    "analysis_id": "uuid"
}

# Response
{
    "success": true,
    "data": {
        "session_id": "uuid",
        "status": "started",
        "first_question": {
            "question": "...",
            "category": "opening",
            "difficulty_level": 3
        }
    }
}

# POST /api/v1/interview/{session_id}/answer
{
    "answer": "用户回答内容"
}

# Response
{
    "success": true,
    "data": {
        "next_question": {...},
        "evaluation": {
            "scores": {...},
            "overall_score": 7.2,
            "feedback": "..."
        },
        "round_number": 2,
        "is_completed": false
    }
}
```

#### 3. 最终报告接口

```python
# GET /api/v1/interview/{session_id}/report
{
    "success": true,
    "data": {
        "final_report": {
            "overall_performance": "...",
            "final_score": 7.8,
            "top_strengths": [...],
            "improvement_areas": [...],
            "learning_plan": {...},
            "next_steps": [...]
        }
    }
}
```

---

## 🔧 LLM抽象层设计

### 统一接口架构

```python
from abc import ABC, abstractmethod
from typing import Optional, Dict, Any, List
import asyncio
from dataclasses import dataclass

@dataclass
class LLMRequest:
    """LLM请求参数"""
    prompt: str
    model: str
    temperature: float = 0.7
    max_tokens: Optional[int] = None
    top_p: float = 0.9
    frequency_penalty: float = 0.0
    presence_penalty: float = 0.0
    stop: Optional[List[str]] = None

@dataclass
class LLMResponse:
    """LLM响应结果"""
    content: str
    model: str
    usage: Dict[str, int]  # prompt_tokens, completion_tokens, total_tokens
    finish_reason: str
    request_id: Optional[str] = None

class LLMProvider(ABC):
    """LLM提供商抽象基类"""

    def __init__(self, api_key: str, base_url: Optional[str] = None):
        self.api_key = api_key
        self.base_url = base_url

    @abstractmethod
    async def complete(self, request: LLMRequest) -> LLMResponse:
        """文本补全接口"""
        pass

    @abstractmethod
    async def chat_complete(
        self,
        messages: List[Dict[str, str]],
        **kwargs
    ) -> LLMResponse:
        """对话补全接口"""
        pass

    @abstractmethod
    def get_model_info(self, model: str) -> Dict[str, Any]:
        """获取模型信息"""
        pass

class ClaudeProvider(LLMProvider):
    """Claude API提供商"""

    async def complete(self, request: LLMRequest) -> LLMResponse:
        # Claude API实现
        pass

    async def chat_complete(
        self,
        messages: List[Dict[str, str]],
        **kwargs
    ) -> LLMResponse:
        # Claude对话API实现
        pass

class GLMProvider(LLMProvider):
    """智谱GLM API提供商"""

    async def complete(self, request: LLMRequest) -> LLMResponse:
        # GLM API实现
        pass

class LLMManager:
    """LLM管理器 - 统一管理多个提供商"""

    def __init__(self):
        self.providers: Dict[str, LLMProvider] = {}
        self.current_provider: Optional[str] = None
        self.fallback_providers: List[str] = []

    def register_provider(self, name: str, provider: LLMProvider):
        """注册提供商"""
        self.providers[name] = provider

    def set_current_provider(self, name: str):
        """设置当前提供商"""
        if name not in self.providers:
            raise ValueError(f"Provider {name} not registered")
        self.current_provider = name

    async def complete_with_fallback(
        self,
        request: LLMRequest
    ) -> LLMResponse:
        """带回退机制的文本补全"""
        providers_to_try = [self.current_provider] + self.fallback_providers

        for provider_name in providers_to_try:
            try:
                provider = self.providers[provider_name]
                response = await provider.complete(request)
                return response
            except Exception as e:
                print(f"Provider {provider_name} failed: {e}")
                continue

        raise Exception("All providers failed")
```

---

## 🗄️ 数据存储策略

### 存储架构设计

```mermaid
graph TB
    subgraph "存储层"
        REDIS[(Redis缓存)]
        MEMORY[内存存储]
        FILES[文件存储]
        LOGS[日志存储]
    end

    subgraph "缓存策略"
        RC[简历分析缓存]
        IC[问题模板缓存]
        EC[评分标准缓存]
        UC[用户会话缓存]
    end

    subgraph "临时数据"
        RT[简历文本]
        IH[面试历史]
        EV[评估结果]
        FR[最终报告]
    end

    subgraph "持久化"
        AL[应用日志]
        EL[错误日志]
        UL[使用统计]
    end

    REDIS --> RC
    REDIS --> IC
    REDIS --> EC
    REDIS --> UC

    MEMORY --> RT
    MEMORY --> IH
    MEMORY --> EV
    MEMORY --> FR

    FILES --> AL
    FILES --> EL
    FILES --> UL
```

### 缓存策略

```python
class CacheManager:
    """缓存管理器"""

    def __init__(self, redis_client):
        self.redis = redis_client
        self.default_ttl = 3600  # 1小时

    async def cache_resume_analysis(
        self,
        resume_hash: str,
        analysis: ResumeAnalysis
    ):
        """缓存简历分析结果（24小时）"""
        key = f"resume_analysis:{resume_hash}"
        await self.redis.setex(
            key,
            86400,  # 24小时
            analysis.json()
        )

    async def get_cached_analysis(self, resume_hash: str) -> Optional[ResumeAnalysis]:
        """获取缓存的简历分析"""
        key = f"resume_analysis:{resume_hash}"
        cached = await self.redis.get(key)
        if cached:
            return ResumeAnalysis.parse_raw(cached)
        return None

    async def cache_interview_session(
        self,
        session_id: str,
        session_data: Dict
    ):
        """缓存面试会话（2小时）"""
        key = f"interview_session:{session_id}"
        await self.redis.setex(key, 7200, json.dumps(session_data))

    async def cleanup_expired_sessions(self):
        """清理过期会话"""
        pattern = "interview_session:*"
        keys = await self.redis.keys(pattern)
        for key in keys:
            ttl = await self.redis.ttl(key)
            if ttl == -1:  # 没有过期时间
                await self.redis.expire(key, 7200)  # 设置2小时过期
```

---

## 🚀 性能优化策略

### 1. Token优化

```python
class TokenOptimizer:
    """Token使用优化器"""

    @staticmethod
    def compress_conversation_history(
        history: List[Dict],
        max_tokens: int = 2000
    ) -> List[Dict]:
        """压缩对话历史"""
        if not history:
            return []

        # 保留最近几轮完整对话
        recent_rounds = history[-3:]  # 最近3轮

        # 更早的轮次只保留摘要
        earlier_summary = TokenOptimizer._create_summary(history[:-3])

        result = []
        if earlier_summary:
            result.append({
                "role": "system",
                "content": f"之前的面试摘要：{earlier_summary}"
            })
        result.extend(recent_rounds)

        return result

    @staticmethod
    def _create_summary(rounds: List[Dict]) -> str:
        """创建对话摘要"""
        if not rounds:
            return ""

        themes = []
        scores = []

        for round_data in rounds:
            # 提取主题和评分
            if "evaluation" in round_data:
                themes.append(round_data.get("category", ""))
                scores.append(round_data["evaluation"].get("overall_score", 0))

        avg_score = sum(scores) / len(scores) if scores else 0
        return f"讨论主题：{', '.join(set(themes))}，平均表现：{avg_score:.1f}分"
```

### 2. 并发处理

```python
import asyncio
from asyncio import Semaphore

class ConcurrencyManager:
    """并发管理器"""

    def __init__(self, max_concurrent_requests: int = 10):
        self.semaphore = Semaphore(max_concurrent_requests)

    async def process_with_limit(self, coro):
        """限制并发数的处理"""
        async with self.semaphore:
            return await coro

    async def batch_score_answers(
        self,
        answers: List[Dict]
    ) -> List[EvaluationResult]:
        """批量评分答案"""
        tasks = [
            self.process_with_limit(self._score_single_answer(answer))
            for answer in answers
        ]
        return await asyncio.gather(*tasks, return_exceptions=True)
```

---

## 🛡️ 安全和隐私设计

### 1. 数据脱敏

```python
class DataMasking:
    """数据脱敏处理"""

    @staticmethod
    def mask_personal_info(text: str) -> str:
        """脱敏个人信息"""
        import re

        # 手机号脱敏
        text = re.sub(r'(\d{3})\d{4}(\d{4})', r'\1****\2', text)

        # 邮箱脱敏
        text = re.sub(r'(\w{2})\w+(@\w+)', r'\1****\2', text)

        # 身份证号脱敏
        text = re.sub(r'(\d{6})\d{8}(\d{4})', r'\1********\2', text)

        # 银行卡号脱敏
        text = re.sub(r'(\d{4})\d+\d{4}', r'\1****\2', text)

        return text

    @staticmethod
    def sanitize_log_data(data: Dict) -> Dict:
        """清理日志数据"""
        sensitive_keys = ['api_key', 'password', 'token', 'secret']

        sanitized = data.copy()
        for key in sensitive_keys:
            if key in sanitized:
                sanitized[key] = '***MASKED***'

        return sanitized
```

### 2. 访问控制

```python
class SecurityMiddleware:
    """安全中间件"""

    def __init__(self, rate_limit: int = 100):
        self.rate_limit = rate_limit
        self.request_counts = {}

    async def rate_limit_check(self, client_ip: str) -> bool:
        """频率限制检查"""
        current_time = time.time()
        window_start = current_time - 60  # 1分钟窗口

        if client_ip not in self.request_counts:
            self.request_counts[client_ip] = []

        # 清理过期记录
        self.request_counts[client_ip] = [
            req_time for req_time in self.request_counts[client_ip]
            if req_time > window_start
        ]

        # 检查频率限制
        if len(self.request_counts[client_ip]) >= self.rate_limit:
            return False

        self.request_counts[client_ip].append(current_time)
        return True
```

---

## 📊 监控和日志

### 1. 指标监控

```python
class MetricsCollector:
    """指标收集器"""

    def __init__(self):
        self.request_count = 0
        self.token_usage = 0
        self.response_times = []
        self.error_count = 0

    def record_request(self, duration: float, tokens: int = 0):
        """记录请求指标"""
        self.request_count += 1
        self.token_usage += tokens
        self.response_times.append(duration)

    def record_error(self):
        """记录错误"""
        self.error_count += 1

    def get_stats(self) -> Dict:
        """获取统计信息"""
        return {
            "total_requests": self.request_count,
            "total_tokens": self.token_usage,
            "avg_response_time": sum(self.response_times) / len(self.response_times) if self.response_times else 0,
            "error_rate": self.error_count / self.request_count if self.request_count > 0 else 0,
            "avg_tokens_per_request": self.token_usage / self.request_count if self.request_count > 0 else 0
        }
```

### 2. 结构化日志

```python
import structlog

logger = structlog.get_logger()

class InterviewLogger:
    """面试过程日志记录"""

    @staticmethod
    def log_session_start(session_id: str, user_info: Dict):
        """记录会话开始"""
        logger.info(
            "interview_session_started",
            session_id=session_id,
            user_level=user_info.get("experience_level"),
            timestamp=datetime.now().isoformat()
        )

    @staticmethod
    def log_question_generation(
        session_id: str,
        round_num: int,
        category: str,
        generation_time: float
    ):
        """记录问题生成"""
        logger.info(
            "question_generated",
            session_id=session_id,
            round_number=round_num,
            category=category,
            generation_time=generation_time
        )

    @staticmethod
    def log_evaluation(
        session_id: str,
        round_num: int,
        scores: Dict,
        evaluation_time: float
    ):
        """记录评估结果"""
        logger.info(
            "answer_evaluated",
            session_id=session_id,
            round_number=round_num,
            overall_score=scores.get("overall_score"),
            evaluation_time=evaluation_time
        )
```

---

## 🔄 错误处理和降级策略

### 1. 分层错误处理

```python
class InterviewException(Exception):
    """面试系统基础异常"""
    pass

class LLMProviderException(InterviewException):
    """LLM提供商异常"""
    def __init__(self, provider: str, message: str):
        self.provider = provider
        super().__init__(f"LLM Provider {provider}: {message}")

class TokenLimitException(InterviewException):
    """Token限制异常"""
    pass

class ResumeParseException(InterviewException):
    """简历解析异常"""
    pass

class ErrorHandler:
    """统一错误处理器"""

    @staticmethod
    async def handle_llm_error(
        error: Exception,
        fallback_provider: Optional[str] = None
    ):
        """处理LLM错误"""
        if isinstance(error, LLMProviderException):
            logger.warning(f"LLM provider error: {error}")
            if fallback_provider:
                # 尝试切换到备用提供商
                return await ErrorHandler._switch_provider(fallback_provider)

        logger.error(f"Unhandled LLM error: {error}")
        raise error

    @staticmethod
    async def _switch_provider(provider_name: str):
        """切换LLM提供商"""
        # 实现提供商切换逻辑
        pass
```

### 2. 优雅降级

```python
class GracefulDegradation:
    """优雅降级策略"""

    @staticmethod
    def simplify_question_when_llm_unavailable(
        original_question: InterviewQuestion
    ) -> InterviewQuestion:
        """LLM不可用时简化问题"""
        simplified_questions = {
            "opening": "请简单介绍一下你自己",
            "project": "谈谈你最有成就感的一个项目",
            "technical": "你最熟悉的技术栈是什么？",
            "product": "你认为一个好产品的标准是什么？",
            "scenario": "描述一个你解决过的问题"
        }

        simplified = simplified_questions.get(original_question.category, "请介绍一下你的相关经验")

        return InterviewQuestion(
            question=simplified,
            category=original_question.category,
            why_ask="系统简化问题",
            expected_points=[],
            difficulty_level=3,
            round_number=original_question.round_number
        )

    @staticmethod
    def provide_template_evaluation() -> EvaluationResult:
        """提供模板化评估"""
        return EvaluationResult(
            session_id="fallback",
            round_number=0,
            scores={
                "completeness": 6.0,
                "clarity": 6.0,
                "data_driven": 6.0,
                "technical_depth": 6.0,
                "product_thinking": 6.0
            },
            overall_score=6.0,
            strengths=["回答了问题"],
            weaknesses=["可以更具体一些"],
            detailed_feedback="系统正在使用简化评估模式，建议稍后重试获取更详细的反馈。"
        )
```

---

## 📝 部署架构

### 生产环境架构

```mermaid
graph TB
    subgraph "CDN层"
        CDN[CloudFlare CDN]
    end

    subgraph "负载均衡层"
        LB[Load Balancer]
    end

    subgraph "应用层"
        subgraph "前端集群"
            FE1[Next.js Instance 1]
            FE2[Next.js Instance 2]
        end

        subgraph "后端集群"
            BE1[FastAPI Instance 1]
            BE2[FastAPI Instance 2]
            BE3[FastAPI Instance 3]
        end
    end

    subgraph "缓存层"
        REDIS_CLUSTER[(Redis Cluster)]
    end

    subgraph "监控层"
        MONITOR[Prometheus + Grafana]
        LOGS[ELK Stack]
    end

    CDN --> LB
    LB --> FE1
    LB --> FE2
    LB --> BE1
    LB --> BE2
    LB --> BE3

    BE1 --> REDIS_CLUSTER
    BE2 --> REDIS_CLUSTER
    BE3 --> REDIS_CLUSTER

    BE1 --> MONITOR
    BE2 --> MONITOR
    BE3 --> MONITOR

    BE1 --> LOGS
    BE2 --> LOGS
    BE3 --> LOGS
```

### 配置管理

```python
# config.py
from pydantic import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    """应用配置"""

    # 应用配置
    app_name: str = "InterviewAI"
    debug: bool = False
    log_level: str = "INFO"

    # API配置
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    cors_origins: list = ["http://localhost:3000"]

    # LLM配置
    llm_provider: str = "claude"
    llm_model: str = "claude-sonnet-4-20250514"
    llm_api_key: str
    llm_temperature: float = 0.7
    llm_max_tokens: int = 4000

    # Redis配置
    redis_url: str = "redis://localhost:6379"
    redis_db: int = 0

    # 安全配置
    secret_key: str
    rate_limit: int = 100
    session_timeout: int = 7200  # 2小时

    # 监控配置
    enable_metrics: bool = True
    metrics_port: int = 9090

    class Config:
        env_file = ".env"

settings = Settings()
```

---

## ✅ 架构设计总结

### 设计亮点

1. **分层清晰**：用户层、API层、服务层、Agent层、LLM层职责明确
2. **Agent协作**：基于MetaGPT的4个智能体协作机制
3. **模型抽象**：统一LLM接口，支持多模型切换和降级
4. **性能优化**：缓存策略、Token优化、并发处理
5. **隐私保护**：数据脱敏、临时存储、自动清理
6. **可观测性**：结构化日志、指标监控、错误追踪
7. **高可用性**：负载均衡、错误降级、优雅处理

### 技术决策说明

| 决策点 | 选择方案 | 理由 |
|--------|----------|------|
| **智能体框架** | MetaGPT | 天然支持多Agent协作，结构化输出 |
| **LLM抽象** | 统一接口+工厂模式 | 支持多模型，便于切换和降级 |
| **数据存储** | Redis缓存+内存存储 | 满足临时存储需求，成本可控 |
| **API设计** | RESTful+FastAPI | 高性能，自动文档，类型安全 |
| **前端框架** | Next.js 15 | 最新技术栈，SSR支持，便于SEO |
| **部署方案** | Vercel+Railway | 简化运维，自动扩缩容 |

### 风险控制

1. **LLM依赖风险**：多提供商支持，自动降级机制
2. **成本控制风险**：Token优化，缓存策略，使用限制
3. **性能风险**：并发控制，缓存预热，监控告警
4. **隐私风险**：数据脱敏，临时存储，自动清理
5. **可用性风险**：负载均衡，错误处理，优雅降级

---

## 🎯 下一步：Atomize阶段

基于这个完整的架构设计，Atomize阶段将：

1. **任务拆解**：将架构设计拆分为具体的开发任务
2. **优先级排序**：按依赖关系和重要性排序任务
3. **工作量估算**：估算每个任务的开发时间
4. **验收标准**：定义每个任务的完成标准

架构设计已经完成，可以开始进入具体的任务分解阶段。