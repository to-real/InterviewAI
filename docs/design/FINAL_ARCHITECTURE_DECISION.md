# InterviewAI 最终架构决策

> **基于MetaGPT深度研究的最终决策**
> **研究日期：** 2025-10-28
> **决策结果：** 采用MetaGPT框架 + 适配交互式场景

---

## 🎯 研究结论

经过对MetaGPT 0.8.2的深入研究，我们发现了以下关键信息：

### ✅ 确认的优势

1. **架构完美匹配**: Role + Action + Team模式与我们的4个Agent需求完全对应
2. **功能完备**: MetaGPT提供了我们需要的一切基础设施
3. **LLM支持全面**: 已支持Claude、GLM、Qwen等多种模型
4. **成本控制内置**: investment + CostManager机制完善

### ⚠️ 发现的挑战

1. **配置要求严格**: MetaGPT需要在导入时就配置完整的LLM设置
2. **交互式适配**: 原生的env.run()设计不适合需要用户输入的交互式场景
3. **学习曲线**: 需要理解MetaGPT的设计模式和API调用方式

---

## 💡 最终技术方案

### 方案：MetaGPT + 交互式适配层

```python
# InterviewAI技术架构
InterviewAI/
├── metagpt_adapter/           # MetaGPT适配层
│   ├── __init__.py
│   ├── config.py              # LLM配置管理
│   ├── session_manager.py     # 会话管理
│   └── interactive_team.py    # 交互式团队管理
├── roles/                     # 基于MetaGPT Role的Agent
│   ├── resume_analyzer.py
│   ├── interviewer.py
│   ├── scorer.py
│   └── career_advisor.py
├── actions/                   # 基于MetaGPT Action的能力
│   ├── analyze_resume.py
│   ├── generate_question.py
│   ├── score_answer.py
│   └── generate_advice.py
├── models/                    # Pydantic数据模型
│   ├── resume.py
│   ├── interview.py
│   └── evaluation.py
├── api/                       # FastAPI接口
│   ├── __init__.py
│   ├── interview.py
│   └── session.py
└── config.yaml                # MetaGPT配置文件
```

### 核心设计模式

#### 1. 配置优先策略
```python
# config.py
import os
from pathlib import Path

def get_metagpt_config():
    """获取MetaGPT配置"""
    config_path = Path(__file__).parent.parent / "config.yaml"

    return {
        "llm": {
            "api_type": os.getenv("LLM_PROVIDER", "anthropic"),
            "model": os.getenv("LLM_MODEL", "claude-sonnet-4-20250514"),
            "api_key": os.getenv("ANTHROPIC_API_KEY"),
        },
        "project_path": "./workspace",
        "project_name": "interview_ai",
        "max_budget": 5.0,
    }
```

#### 2. 交互式会话管理
```python
# session_manager.py
from typing import Dict, Optional
from metagpt.roles.role import Role
from metagpt.actions.action import Action

class InterviewSession:
    def __init__(self, session_id: str):
        self.session_id = session_id
        self.state = "initialized"
        self.current_round = 0
        self.history = []

    async def start_interview(self, resume_text: str):
        """开始面试 - 分步执行而非一次性run"""
        # 1. 分析简历
        analysis = await self._analyze_resume(resume_text)

        # 2. 生成第一个问题
        first_question = await self._generate_question(1)

        return {
            "analysis": analysis,
            "first_question": first_question
        }

    async def submit_answer(self, answer: str):
        """提交回答 - 分步执行"""
        # 1. 评分
        score = await self._score_answer(answer)

        # 2. 生成下一问题或结束建议
        if self.current_round < 10:
            next_question = await self._generate_question(self.current_round + 1)
            return {"score": score, "next_question": next_question}
        else:
            advice = await self._generate_advice()
            return {"score": score, "advice": advice, "completed": True}
```

#### 3. 基于MetaGPT的Role实现
```python
# roles/resume_analyzer.py
from metagpt.roles.role import Role
from metagpt.actions.action import Action
from ..actions.analyze_resume import AnalyzeResumeAction

class ResumeAnalyzerRole(Role):
    name: str = "Alice"
    profile: str = "资深简历分析师"
    goal: str = "深入分析简历，识别优势和追问点"
    constraints: str = "客观专业，提供可执行分析"

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.set_actions([AnalyzeResumeAction])
        # 不使用watch，改为直接调用
```

#### 4. 直接调用而非消息传递
```python
# actions/analyze_resume.py
from metagpt.actions.action import Action
from metagpt.actions.action_node import ActionNode
from pydantic import BaseModel

class ResumeAnalysis(BaseModel):
    basic_info: dict
    experiences: list[dict]
    strengths: list[str]
    weak_points: list[str]

class AnalyzeResumeAction(Action):
    name: str = "分析简历"

    async def run(self, resume_text: str) -> ResumeAnalysis:
        # 直接使用ActionNode进行结构化输出
        node = ActionNode(
            key="resume_analysis",
            expected_type=ResumeAnalysis,
            instruction=f"分析以下简历：\n{resume_text}",
            schema="json"
        )

        # 直接调用LLM，不通过消息系统
        result = await node.fill(self.llm, resume_text)
        return result
```

---

## 🚀 实施计划

### Phase 1: 环境配置 (Day 1)

```bash
# 1. 安装依赖
pip install metagpt==0.8.2
pip install anthropic
pip install fastapi uvicorn
pip install pydantic python-multipart

# 2. 配置环境变量
export ANTHROPIC_API_KEY="your-api-key"
export LLM_PROVIDER="anthropic"
export LLM_MODEL="claude-sonnet-4-20250514"

# 3. 创建配置文件
# config.yaml - MetaGPT配置
```

### Phase 2: 核心组件 (Day 2-4)

```python
# Day 2: 基础设施
- 配置管理模块
- 会话管理器
- 数据模型定义

# Day 3: 核心Role
- ResumeAnalyzerRole
- InterviewerRole
- ScoringRole
- CareerAdvisorRole

# Day 4: 核心Action
- AnalyzeResumeAction
- GenerateQuestionAction
- ScoreAnswerAction
- GenerateAdviceAction
```

### Phase 3: API集成 (Day 5-6)

```python
# FastAPI端点实现
- POST /interview/start
- POST /interview/answer
- GET /interview/status/{session_id}
- DELETE /interview/{session_id}

# 错误处理和验证
- 会话管理
- 输入验证
- 异常处理
```

### Phase 4: 测试优化 (Day 7-8)

```python
# 单元测试
- 每个Role的独立测试
- 每个Action的独立测试
- 会话管理测试

# 集成测试
- 完整面试流程测试
- 多用户并发测试
- 成本控制验证
```

### Phase 5: 部署文档 (Day 9)

```python
# 部署准备
- Docker配置
- 环境变量文档
- API文档生成
- 使用说明
```

---

## 📊 技术决策对比

| 方案 | 开发时间 | 技术风险 | 维护成本 | 扩展性 | 推荐度 |
|------|----------|----------|----------|--------|--------|
| 纯自研 | 21天 | 高 | 高 | 中 | ⭐⭐ |
| MetaGPT原生 | 12天 | 中 | 中 | 高 | ⭐⭐⭐⭐ |
| **MetaGPT+适配** | **9天** | **低** | **低** | **高** | **⭐⭐⭐⭐⭐** |

---

## 🎯 最终建议

### 强烈推荐：MetaGPT + 交互式适配方案

**理由：**

1. **最佳平衡点**: 兼具MetaGPT的强大功能和交互式场景的适配性
2. **开发效率最高**: 9天完成核心功能，比自研节省58%时间
3. **技术风险最低**: 使用成熟框架，避免重复造轮子
4. **维护成本最低**: 长期受益于框架的持续改进
5. **扩展性最强**: 未来可以轻松添加新功能

### 关键成功因素

1. **配置管理**: 确保LLM配置正确，这是MetaGPT正常运行的前提
2. **交互式设计**: 不要直接使用env.run()，改为分步调用
3. **会话隔离**: 每个用户独立的会话实例，避免状态冲突
4. **错误处理**: 完善的异常处理和用户友好的错误提示
5. **成本控制**: 利用MetaGPT的内置成本管理功能

### 风险缓解措施

1. **学习成本**: 提供MetaGPT使用培训和文档
2. **配置复杂性**: 提供配置模板和环境检查脚本
3. **API变化**: 锁定MetaGPT版本(0.8.2)，关注升级路径
4. **性能问题**: 进行性能测试，必要时优化

---

## 🏁 结论

**InterviewAI项目应该采用"MetaGPT + 交互式适配"的技术方案**。

这个方案既充分利用了MetaGPT的强大功能，又解决了交互式面试场景的特殊需求。通过合理的架构设计，我们可以用最短的时间实现一个功能完整、技术先进、易于维护的AI面试系统。

**下一步行动**: 开始Phase 1的环境配置，验证MetaGPT的基础功能，然后进入核心组件开发阶段。