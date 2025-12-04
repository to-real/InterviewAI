# InterviewerAgent 任务拆分文档
> **Agent名称：** Bob - 面试官
> **Agent类型：** MetaGPT智能体
> **预估总工时：** 10小时
> **任务数量：** 4个原子任务

---

## 🎯 Agent概述

### 角色定义
Bob是一位严谨但友好的AI产品经理面试官，负责通过结构化提问全面评估候选人的产品思维、技术理解和项目经验。

### 核心职责
1. **问题生成** - 基于简历分析生成针对性问题
2. **对话管理** - 维护10轮面试的对话状态
3. **追问策略** - 根据回答动态调整问题难度和角度
4. **流程控制** - 确保面试节奏和深度递进

### 核心特性
- **多轮对话记忆** - 记住所有历史对话，避免重复
- **自适应难度** - 根据候选人表现调整问题难度
- **结构化提问** - 遵循STAR原则和产品思维框架
- **实时状态管理** - 精确控制面试进度

---

## 📋 任务拆分详情

### Task B-1: 对话状态管理系统
> **预估工时：** 3小时 | **优先级：** P0 | **依赖：** ResumeAnalyzer完成

#### 📝 任务描述
实现完整的面试对话状态管理，支持10轮面试的状态跟踪和历史记忆。

#### 🎯 具体工作项
1. **定义状态数据结构**
   ```python
   from typing import List, Dict, Optional
   from pydantic import BaseModel

   class ConversationRound(BaseModel):
       round_number: int
       question: InterviewQuestion
       user_answer: str
       evaluation: Optional[EvaluationResult]
       timestamp: datetime
       follow_up_count: int = 0

   class InterviewState(BaseModel):
       session_id: str
       resume_analysis: ResumeAnalysis
       current_round: int = 1
       max_rounds: int = 10
       conversation_history: List[ConversationRound] = []
       difficulty_level: float = 5.0  # 1-10
       user_strengths: List[str] = []
       user_weaknesses: List[str] = []
       interview_focus_areas: List[str] = []
       is_completed: bool = False
   ```

2. **实现状态管理器**
   ```python
   class InterviewStateManager:
       def __init__(self):
           self.states: Dict[str, InterviewState] = {}
           self.state_storage = StateStorage()

       async def create_session(self, session_id: str, resume_analysis: ResumeAnalysis) -> InterviewState:
           # 创建新的面试会话
           pass

       async def update_state(self, session_id: str, round_data: ConversationRound) -> InterviewState:
           # 更新面试状态
           pass

       async def get_state(self, session_id: str) -> Optional[InterviewState]:
           # 获取当前状态
           pass

       async def should_continue(self, session_id: str) -> bool:
           # 判断是否应该继续面试
           pass
   ```

3. **实现对话记忆机制**
   - **长期记忆**：保存完整的对话历史
   - **短期记忆**：当前轮次的上下文
   - **关键信息提取**：自动提取用户的关键技能和经验
   - **重复检测**：避免重复问同样的问题

4. **状态持久化**
   - 支持状态保存到文件/数据库
   - 支持会话恢复
   - 异常情况的状态恢复

#### ✅ 验收标准
- [ ] 状态管理系统能正确跟踪10轮对话
- [ ] 历史对话完整保存，支持查询
- [ ] 状态持久化和恢复功能正常
- [ ] 异常情况处理完善
- [ ] 支持并发面试会话

#### 📦 交付物
- `backend/models/interview.py` - 面试状态数据模型
- `backend/agents/interviewer/state_manager.py` - 状态管理器
- `backend/tests/test_interview_state.py` - 状态管理测试
- `backend/storage/interview_storage.py` - 状态持久化

---

### Task B-2: 智能问题生成算法
> **预估工时：** 3小时 | **优先级：** P0 | **依赖：** Task B-1

#### 📝 任务描述
实现基于简历分析和对话历史的智能问题生成算法，支持多种问题类型和难度级别。

#### 🎯 具体工作项
1. **定义问题类型和策略**
   ```python
   class QuestionType(str, Enum):
       OPENING = "opening"           # 开场问题
       PROJECT_DEEP_DIVE = "project" # 项目深挖
       TECHNICAL_UNDERSTANDING = "technical"  # 技术理解
       PRODUCT_THINKING = "product"  # 产品思维
       SITUATIONAL = "situational"   # 情景案例
       BEHAVIORAL = "behavioral"     # 行为问题
       CLOSING = "closing"           # 结束问题

   class InterviewStrategy(BaseModel):
       round_focus: Dict[int, QuestionType]
       difficulty_progression: List[float]
       topic_rotation: List[str]
       adaptive_adjustment: bool = True
   ```

2. **实现问题生成引擎**
   ```python
   class QuestionGenerator:
       def __init__(self, strategy: InterviewStrategy):
           self.strategy = strategy
           self.question_templates = self._load_templates()
           self.llm_client = AnthropicClient()

       async def generate_question(
           self,
           state: InterviewState,
           context: Dict[str, Any]
       ) -> InterviewQuestion:
           # 根据当前状态和上下文生成问题
           pass

       def _select_question_type(self, round_num: int, state: InterviewState) -> QuestionType:
           # 选择问题类型
           pass

       def _build_question_prompt(self, question_type: QuestionType, context: Dict) -> str:
           # 构建问题生成的Prompt
           pass
   ```

3. **设计问题模板库**
   ```python
   QUESTION_TEMPLATES = {
       QuestionType.OPENING: [
           "请简单介绍一下你自己，特别是与AI产品经理相关的经验",
           "基于你的简历，能否重点介绍一个你最引以为豪的项目？"
       ],
       QuestionType.PROJECT_DEEP_DIVE: [
           "你在{project_name}项目中提到{achievement},能详细说明一下你是如何做到的吗？",
           "在{project_name}项目中，你遇到的最大技术挑战是什么？是如何解决的？"
       ],
       QuestionType.PRODUCT_THINKING: [
           "如果要你设计一个{product_type}产品，你会如何考虑用户需求？",
           "你如何评价{competitive_product}的产品策略？有哪些改进建议？"
       ]
       # ... 更多模板
   }
   ```

4. **实现个性化问题生成**
   - **基于简历定制**：直接引用简历中的具体项目和经验
   - **基于历史调整**：根据之前回答调整问题角度
   - **难度自适应**：根据表现动态调整问题难度
   - **兴趣领域探索**：识别用户感兴趣的技术领域

#### ✅ 验收标准
- [ ] 能生成10轮不同类型的问题
- [ ] 问题针对性强，引用简历具体内容
- [ ] 难度递进合理
- [ ] 问题语言自然，符合真实面试场景
- [ ] 避免重复提问

#### 📦 交付物
- `backend/agents/interviewer/question_generator.py` - 问题生成器
- `backend/templates/question_templates.py` - 问题模板库
- `backend/agents/interviewer/interview_strategy.py` - 面试策略
- `backend/tests/test_question_generation.py` - 问题生成测试

---

### Task B-3: 追问逻辑实现
> **预估工时：** 2小时 | **优先级：** P1 | **依赖：** Task B-2

#### 📝 任务描述
实现智能追问逻辑，能根据用户回答的内容深度和质量决定是否追问以及追问的角度。

#### 🎯 具体工作项
1. **回答质量评估**
   ```python
   class AnswerQuality(BaseModel):
       completeness: float  # 完整性 0-1
       depth: float        # 深度 0-1
       clarity: float      # 清晰度 0-1
       data_support: float # 数据支撑 0-1
       overall_score: float

   class AnswerEvaluator:
       async def evaluate_answer(
           self,
           question: InterviewQuestion,
           answer: str,
           context: Dict[str, Any]
       ) -> AnswerQuality:
           # 评估回答质量
           pass
   ```

2. **追问决策算法**
   ```python
   class FollowUpStrategy(BaseModel):
       max_follow_ups: int = 2
       quality_threshold: float = 0.6
       follow_up_triggers: Dict[str, List[str]]

   class FollowUpDecider:
       def __init__(self, strategy: FollowUpStrategy):
           self.strategy = strategy

       async def should_follow_up(
           self,
           answer_quality: AnswerQuality,
           question_type: QuestionType,
           current_follow_ups: int
       ) -> bool:
           # 决定是否需要追问
           pass

       async def generate_follow_up(
           self,
           original_question: InterviewQuestion,
           user_answer: str,
           weak_points: List[str]
       ) -> str:
           # 生成追问问题
           pass
   ```

3. **实现追问类型**
   - **澄清性追问**：当回答不够清晰时
   - **深度追问**：当回答缺乏细节时
   - **数据追问**：当缺乏量化支撑时
   - **技术追问**：当技术理解不够深入时
   - **思维追问**：当缺乏产品思维时

4. **追问角度优化**
   - **避免重复**：确保追问角度不重复
   - **递进深入**：每个追问都要比上一个更深入
   - **友好引导**：用引导性的语言而不是质问
   - **时间控制**：追问不宜过多，避免用户体验下降

#### ✅ 验收标准
- [ ] 能准确判断何时需要追问
- [ ] 追问问题有针对性，能挖掘更深层信息
- [ ] 追问逻辑自然，符合真实面试流程
- [ ] 避免过度追问影响用户体验
- [ ] 追问质量有明确的评估标准

#### 📦 交付物
- `backend/agents/interviewer/follow_up_decider.py` - 追问决策器
- `backend/agents/interviewer/answer_evaluator.py` - 回答评估器
- `backend/tests/test_follow_up_logic.py` - 追问逻辑测试
- `backend/prompts/follow_up_templates.md` - 追问模板

---

### Task B-4: 面试流程控制
> **预估工时：** 2小时 | **优先级：** P1 | **依赖：** Task B-3

#### 📝 任务描述
实现完整的面试流程控制，确保面试按照既定策略进行，并能处理各种异常情况。

#### 🎯 具体工作项
1. **主面试流程编排**
   ```python
   class InterviewFlow:
       def __init__(self):
           self.state_manager = InterviewStateManager()
           self.question_generator = QuestionGenerator()
           self.follow_up_decider = FollowUpDecider()
           self.flow_rules = self._load_flow_rules()

       async def conduct_interview(
           self,
           session_id: str,
           resume_analysis: ResumeAnalysis
       ) -> InterviewSession:
           # 执行完整的面试流程
           pass

       async def process_round(
           self,
           session_id: str,
           user_answer: str
       ) -> InterviewRoundResult:
           # 处理单轮对话
           pass
   ```

2. **实现流程规则引擎**
   ```python
   class FlowRules(BaseModel):
       opening_duration: int = 1     # 开场轮数
       deep_dive_duration: int = 4   # 深挖轮数
       technical_duration: int = 3   # 技术轮数
       closing_duration: int = 2     # 结束轮数
       max_time_per_round: int = 300 # 每轮最大时间（秒）

       def get_round_focus(self, round_num: int) -> QuestionType:
           # 根据轮数确定问题类型
           pass
   ```

3. **异常处理和容错机制**
   - **用户无响应**：超时处理机制
   - **回答偏离主题**：引导回正轨
   - **技术故障**：优雅降级处理
   - **用户提前结束**：保存已有数据

4. **流程监控和优化**
   - **实时进度跟踪**：显示当前进度
   - **质量监控**：监控面试质量
   - **用户反馈收集**：收集用户体验
   - **流程优化建议**：基于数据优化流程

#### ✅ 验收标准
- [ ] 能完整执行10轮面试流程
- [ ] 各阶段轮次分配合理
- [ ] 异常情况处理完善
- [ ] 流程控制稳定可靠
- [ ] 用户体验流畅

#### 📦 交付物
- `backend/agents/interviewer/interview_flow.py` - 面试流程控制
- `backend/agents/interviewer/flow_rules.py` - 流程规则
- `backend/agents/interviewer/interviewer_agent.py` - 完整的InterviewerAgent
- `backend/tests/test_interview_flow.py` - 流程控制测试

---

## 🔄 任务依赖关系

```mermaid
graph TD
    A[ResumeAnalyzer完成] --> B[Task B-1: 状态管理]
    B --> C[Task B-2: 问题生成]
    C --> D[Task B-3: 追问逻辑]
    D --> E[Task B-4: 流程控制]

    B --> F[对话历史API]
    C --> G[问题生成API]
    D --> H[评分集成]
    E --> I[完整面试会话]
```

## 🎯 整体验收标准

### 功能验收
- [ ] 支持10轮完整面试流程
- [ ] 问题生成针对性强，质量高
- [ ] 追问逻辑智能，有深度
- [ ] 对话状态管理准确
- [ ] 异常处理完善

### 技术验收
- [ ] 单轮响应时间 < 3秒
- [ ] 支持并发面试会话 > 10个
- [ ] 对话历史完整保存
- [ ] 状态持久化可靠
- [ ] 代码测试覆盖率 > 85%

### 用户体验验收
- [ ] 问题自然流畅，符合真实面试
- [ ] 追问不过度，体验友好
- [ ] 进度反馈及时
- [ ] 错误提示清晰
- [ ] 整体体验流畅

## 🚀 风险和应对

### 主要风险
1. **对话管理复杂性** - 状态管理容易出错
2. **问题生成质量** - LLM生成的问题质量不稳定
3. **追问策略过于激进** - 可能影响用户体验

### 应对策略
1. **状态管理优化** - 使用状态机模式，充分测试
2. **质量控制** - 多重验证机制，人工审核模板
3. **用户体验优先** - 设置追问上限，提供用户控制选项

---

**📋 文档版本：** v1.0
**👤 负责人：** Claude Code
**📅 预计完成：** Day 3-4
**🎯 状态：** Ready for Development