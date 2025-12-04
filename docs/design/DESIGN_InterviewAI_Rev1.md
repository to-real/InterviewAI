# InterviewAI 系统架构设计文档 (基于MetaGPT研究)

> **创建日期：** 2025-10-28
> **文档版本：** v1.1 (基于MetaGPT 0.8.2实际架构)
> **阶段：** Architect - 系统架构设计
> **基于：** ALIGNMENT_InterviewAI.md v1.0 + MetaGPT框架研究

---

## 🎯 关键发现：MetaGPT架构洞察

### MetaGPT核心组件分析

通过对MetaGPT 0.8.2的深入研究，发现了以下关键架构模式：

#### 1. **Role类是Agent的基础**
- 位置：`metagpt.roles.role.Role`
- 核心属性：`name`, `profile`, `goal`, `constraints`, `desc`
- 运行时上下文：`RoleContext` (包含memory, todo, state等)
- 反应模式：`RoleReactMode.REACT/BY_ORDER/PLAN_AND_ACT`

#### 2. **Action类定义具体能力**
- 位置：`metagpt.actions.action.Action`
- 核心属性：`name`, `prefix`, `desc`, `node`(ActionNode)
- 支持结构化输出通过`ActionNode`
- 每个Action可以独立配置LLM

#### 3. **Team+Environment管理协作**
- `Team`：管理多个Role，提供投资控制、环境设置
- `Environment`：处理Role间的Message传递
- `Message`：核心通信对象，支持路由和过滤

#### 4. **LLM抽象层已存在**
- 基类：`metagpt.provider.base_llm.BaseLLM`
- 支持多种Provider：anthropic, openai, zhipuai, dashscope等
- 统一的调用接口和成本管理

---

## 📐 基于MetaGPT的InterviewAI架构

### 系统架构图

```mermaid
graph TB
    subgraph "用户层"
        U[用户]
        UI[Next.js前端界面]
    end

    subgraph "FastAPI服务层"
        API[FastAPI应用]
        ROUTER[路由层]
        MIDDLEWARE[中间件层]
    end

    subgraph "MetaGPT InterviewAI Team"
        TEAM[InterviewAI Team]
        ENV[Environment<br/>消息传递]

        subgraph "MetaGPT Roles"
            RA[ResumeAnalyzerRole<br/>简历分析师 Alice]
            IE[InterviewerRole<br/>面试官 Bob]
            SC[ScoringRole<br/>评分专家 Carol]
            AD[CareerAdvisorRole<br/>职业顾问 David]
        end

        subgraph "MetaGPT Actions"
            A1[AnalyzeResumeAction]
            A2[GenerateQuestionAction]
            A3[ScoreAnswerAction]
            A4[GenerateAdviceAction]
        end
    end

    subgraph "MetaGPT LLM层"
        LLM[BaseLLM接口]
        CL[Claude Anthropic]
        GL[GLM 智谱AI]
        QW[Qwen 阿里云]
        DS[DeepSeek]
    end

    subgraph "数据层"
        REDIS[Redis缓存]
        FILES[临时文件存储]
        LOGS[日志系统]
    end

    %% 连接关系
    U --> UI
    UI --> API
    API --> ROUTER
    ROUTER --> MIDDLEWARE
    MIDDLEWARE --> TEAM

    TEAM --> ENV
    ENV --> RA
    ENV --> IE
    ENV --> SC
    ENV --> AD

    RA --> A1
    IE --> A2
    SC --> A3
    AD --> A4

    A1 --> LLM
    A2 --> LLM
    A3 --> LLM
    A4 --> LLM

    LLM --> CL
    LLM --> GL
    LLM --> QW
    LLM --> DS

    TEAM --> REDIS
    TEAM --> FILES
    TEAM --> LOGS
```

---

## 🤖 MetaGPT Role设计

### 1. ResumeAnalyzerRole (Alice)

```python
from metagpt.roles.role import Role, RoleReactMode
from metagpt.actions.action import Action

class ResumeAnalyzerRole(Role):
    name: str = "Alice"
    profile: str = "资深简历分析师和面试专家"
    goal: str = "深入分析候选人简历，识别优势和潜在追问点"
    constraints: str = "必须客观、专业，提供可执行的分析结果"

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.set_actions([AnalyzeResumeAction])
        self._watch([UserRequirement])  # 监听用户需求
        self.rc.react_mode = RoleReactMode.BY_ORDER
```

### 2. InterviewerRole (Bob)

```python
class InterviewerRole(Role):
    name: str = "Bob"
    profile: str = "严谨但友好的AI产品经理面试官"
    goal: str = "通过结构化提问，全面评估候选人能力"
    constraints: str = "问题要有针对性，难度要递进，氛围要友好"

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.set_actions([GenerateQuestionAction, FollowUpAction])
        self._watch([ResumeAnalysisResult, UserAnswer])
        self.rc.react_mode = RoleReactMode.REACT
```

### 3. ScoringRole (Carol)

```python
class ScoringRole(Role):
    name: str = "Carol"
    profile: str = "客观的面试评估专家"
    goal: str = "多维度评估候选人回答质量"
    constraints: str = "评分要有依据，反馈要具体可执行"

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.set_actions([ScoreAnswerAction])
        self._watch([InterviewRound])
        self.rc.react_mode = RoleReactMode.REACT
```

### 4. CareerAdvisorRole (David)

```python
class CareerAdvisorRole(Role):
    name: str = "David"
    profile: str = "经验丰富的职业发展顾问"
    goal: str = "基于面试表现给出个性化改进建议"
    constraints: str = "建议要具体、可执行，包含学习资源"

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.set_actions([GenerateAdviceAction])
        self._watch([InterviewSummary])
        self.rc.react_mode = RoleReactMode.REACT
```

---

## 🔧 MetaGPT Action设计

### 1. AnalyzeResumeAction

```python
from metagpt.actions.action import Action
from metagpt.actions.action_node import ActionNode
from pydantic import BaseModel

class ResumeAnalysisResult(BaseModel):
    basic_info: dict
    experiences: list[dict]
    strengths: list[str]
    weak_points: list[str]
    overall_assessment: str

class AnalyzeResumeAction(Action):
    name: str = "分析简历"

    async def run(self, resume_text: str) -> ResumeAnalysisResult:
        prompt = f"""
        作为简历分析师，请分析以下简历内容：

        {resume_text}

        请提取：
        1. 基本信息（姓名、学校、专业、技能）
        2. 项目经历和亮点
        3. 核心优势
        4. 潜在追问点
        5. 整体评估
        """

        # 使用ActionNode进行结构化输出
        node = ActionNode(
            key="resume_analysis",
            expected_type=ResumeAnalysisResult,
            instruction=prompt,
            schema="json"
        )

        result = await node.fill(self.llm, resume_text)
        return result
```

### 2. GenerateQuestionAction

```python
class InterviewQuestion(BaseModel):
    question: str
    category: str  # opening/project/technical/scenario
    why_ask: str
    expected_points: list[str]
    difficulty_level: int

class GenerateQuestionAction(Action):
    name: str = "生成面试问题"

    async def run(self, resume_analysis: ResumeAnalysisResult, round_num: int, history: list) -> InterviewQuestion:
        # 基于简历分析和面试轮次生成针对性问题
        context = self._build_context(resume_analysis, round_num, history)

        node = ActionNode(
            key="question",
            expected_type=InterviewQuestion,
            instruction=f"根据上下文生成第{round_num}轮面试问题：\n{context}",
            schema="json"
        )

        return await node.fill(self.llm, context)
```

---

## 🏗️ InterviewAI Team管理

### Team类设计

```python
from metagpt.team import Team
from metagpt.environment import Environment
from metagpt.context import Context

class InterviewAITeam(Team):
    def __init__(self, context: Context = None, **data):
        super().__init__(context=context, **data)

        # 初始化所有Role
        self.resume_analyzer = ResumeAnalyzerRole()
        self.interviewer = InterviewerRole()
        self.scorer = ScoringRole()
        self.advisor = CareerAdvisorRole()

        # 添加到Environment
        self.env.add_role(self.resume_analyzer)
        self.env.add_role(self.interviewer)
        self.env.add_role(self.scorer)
        self.env.add_role(self.advisor)

        # 设置投资预算（控制API成本）
        self.investment = 5.0  # 5美元预算

    async def run_interview(self, resume_text: str) -> dict:
        """运行完整的面试流程"""
        # 1. 发布用户需求
        self.env.publish_message(
            Message(content=resume_text, send_to="ResumeAnalyzer")
        )

        # 2. 运行团队协作
        await self.env.run()

        # 3. 返回面试结果
        return self._collect_results()
```

---

## 📡 FastAPI集成层

### API端点设计

```python
from fastapi import FastAPI, UploadFile
from metagpt.context import Context

app = FastAPI()

# 全局Team实例
interview_team = None

@app.on_event("startup")
async def startup():
    global interview_team
    context = Context()
    interview_team = InterviewAITeam(context=context)

@app.post("/interview/start")
async def start_interview(resume: UploadFile):
    resume_text = await resume.read()

    # 运行面试流程
    result = await interview_team.run_interview(resume_text.decode())

    return {
        "status": "success",
        "interview_id": result["interview_id"],
        "analysis": result["resume_analysis"],
        "questions": result["questions"]
    }

@app.post("/interview/answer")
async def submit_answer(interview_id: str, answer: str):
    # 将答案发布给Interviewer和Scorer
    message = Message(
        content=answer,
        send_to=["Interviewer", "Scorer"],
        metadata={"interview_id": interview_id, "round": current_round}
    )

    interview_team.env.publish_message(message)

    # 返回评分和下一问题
    return {
        "score": last_score,
        "next_question": next_question,
        "is_complete": is_complete
    }
```

---

## 🔑 配置管理

### MetaGPT配置文件

```yaml
# config2.yaml
llm:
  api_type: anthropic  # 可切换：openai/zhipuai/dashscope
  model: claude-sonnet-4-20250514
  api_key: ${ANTHROPIC_API_KEY}
  base_url: "https://api.anthropic.com"

  # 成本控制
  max_budget: 5.0
  budget_warning_threshold: 4.0

# 项目配置
project_path: "./workspace"
project_name: "interview_ai"

# 存储配置
storage:
  type: "redis"  # 或者 "memory" 用于测试
  redis_url: "redis://localhost:6379/0"

# 日志配置
log:
  level: "INFO"
  format: "json"
```

---

## 📊 与原设计的对比

### 主要改进点

#### 1. **架构模式标准化**
- **原设计**：自定义Agent基类
- **新设计**：继承MetaGPT的Role基类，享受框架的所有特性

#### 2. **消息传递机制**
- **原设计**：手动实现消息队列
- **新设计**：使用MetaGPT的Environment和Message系统

#### 3. **LLM抽象层**
- **原设计**：需要自己实现LLMProvider接口
- **新设计**：直接使用MetaGPT已存在的多LLM支持

#### 4. **结构化输出**
- **原设计**：需要自己解析LLM输出
- **新设计**：使用ActionNode确保JSON结构化输出

#### 5. **团队协作**
- **原设计**：需要自己编排Agent执行顺序
- **新设计**：使用Team类管理Role协作，支持react模式

#### 6. **成本控制**
- **原设计**：需要自己实现成本管理
- **新设计**：继承MetaGPT的CostManager

---

## 🎯 实现优势

### 1. **开发效率提升**
- 不需要重新实现Agent基础设施
- 专注于业务逻辑（面试流程）的实现
- MetaGPT提供了完整的多Agent协作框架

### 2. **稳定性保障**
- MetaGPT经过大量项目验证，框架稳定
- 内置错误处理、重试机制、日志记录
- 支持序列化/反序列化，便于状态保存

### 3. **扩展性更强**
- 可以轻松添加新的Role和Action
- 支持复杂的协作模式
- 便于未来功能扩展

### 4. **维护成本更低**
- 框架持续更新和维护
- 社区支持和文档完善
- 减少自定义代码量

---

## 📅 下一步计划

### 1. **环境配置**
- 配置MetaGPT支持多LLM模型
- 设置成本控制和预算管理
- 配置Redis缓存（可选）

### 2. **核心Role实现**
- 实现ResumeAnalyzerRole + AnalyzeResumeAction
- 实现InterviewerRole + QuestionGeneration相关Actions
- 实现ScoringRole + ScoreAnswerAction
- 实现CareerAdvisorRole + GenerateAdviceAction

### 3. **Team协作编排**
- 实现InterviewAITeam
- 设计消息路由规则
- 处理异常和错误情况

### 4. **FastAPI集成**
- 实现API端点
- 处理文件上传
- 状态管理和会话管理

### 5. **测试和优化**
- 单元测试每个Role和Action
- 集成测试完整面试流程
- 性能优化和成本控制

---

## 🚀 技术验证

基于MetaGPT框架的InterviewAI设计具备以下技术保证：

✅ **框架成熟**：MetaGPT 0.8.2已经在多个项目中验证
✅ **架构清晰**：Role + Action + Team的模式简单直观
✅ **扩展性好**：可以轻松添加新的面试场景和能力
✅ **成本可控**：内置的成本管理和预算控制
✅ **LLM灵活**：支持多种LLM模型，可随时切换

这个架构设计充分利用了MetaGPT的能力，同时保持了InterviewAI的业务特色，是一个技术可行且易于实现的方案。