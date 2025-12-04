# InterviewAI 交互式工作流设计

> **创建日期：** 2025-10-28
> **问题来源：** MetaGPT Team.run()方法在交互式场景下的应用
> **解决方案：** 分阶段交互模式 + 会话管理

---

## ❓ 核心问题分析

### 问题1: Team.run()的持续运行问题

**MetaGPT的env.run()设计问题**:
```python
# MetaGPT原始设计 - 适合一次性任务
await self.env.run()  # 会一直运行直到所有Agent完成任务

# InterviewAI需求 - 交互式面试
1. 用户提交简历 → 分析简历 (✅可以run)
2. 生成问题1 → 用户回答 (❌需要等待用户输入)
3. 评分回答 → 生成问题2 (❌需要等待用户输入)
4. ... 重复10轮 (❌需要多次等待)
5. 生成最终建议 (✅可以run)
```

**根本原因**: MetaGPT是为自动化协作设计的，不适合需要人工介入的交互式场景。

---

## 💡 解决方案：分阶段交互模式

### 设计思路：将10轮面试拆分为独立的"微协作"

```python
class InteractiveInterviewTeam:
    """交互式面试团队 - 基于MetaGPT但适配交互场景"""

    def __init__(self):
        # 不使用完整的Team，而是直接管理Roles
        self.resume_analyzer = ResumeAnalyzerRole()
        self.interviewer = InterviewerRole()
        self.scorer = ScoringRole()
        self.advisor = CareerAdvisorRole()

        # 共享的Environment用于消息传递
        self.env = Environment()
        self.env.add_role(self.resume_analyzer)
        self.env.add_role(self.interviewer)
        self.env.add_role(self.scorer)
        self.env.add_role(self.advisor)

    async def analyze_resume(self, resume_text: str) -> dict:
        """阶段1：简历分析 - 一次性任务"""
        # 发布简历分析任务
        msg = Message(
            content=resume_text,
            send_to="ResumeAnalyzer",
            cause_by=UserRequirement
        )
        self.env.publish_message(msg)

        # 运行直到简历分析完成
        await self.env.run(k=1)  # 只运行一步

        # 获取分析结果
        analysis = self._get_latest_analysis()
        return {
            "session_id": self._create_session(analysis),
            "resume_analysis": analysis
        }

    async def generate_question(self, session_id: str, round_num: int) -> dict:
        """阶段2：生成问题 - 每轮独立"""
        session = self._get_session(session_id)

        # 发布问题生成任务
        msg = Message(
            content=f"Generate question for round {round_num}",
            send_to="Interviewer",
            cause_by=QuestionRequest
        )
        self.env.publish_message(msg)

        # 运行一步
        await self.env.run(k=1)

        # 获取问题
        question = self._get_latest_question()
        return {"question": question}

    async def score_answer(self, session_id: str, answer: str, round_num: int) -> dict:
        """阶段3：评分回答 - 每轮独立"""
        # 发布评分任务
        msg = Message(
            content=answer,
            send_to="Scorer",
            cause_by=UserAnswer
        )
        self.env.publish_message(msg)

        # 运行一步
        await self.env.run(k=1)

        # 获取评分
        score = self._get_latest_score()
        self._update_session_history(session_id, round_num, answer, score)

        return {"score": score}
```

---

## 🔧 具体实现方案

### 方案A：轻量级交互模式（推荐）

```python
class InterviewSession:
    """面试会话管理器"""

    def __init__(self, session_id: str):
        self.session_id = session_id
        self.resume_analysis = None
        self.current_round = 0
        self.max_rounds = 10
        self.history = []
        self.state = "initialized"  # initialized, analyzing, interviewing, completed

    async def start(self, resume_text: str):
        """开始面试"""
        self.state = "analyzing"

        # 使用ResumeAnalyzerRole
        analyzer = ResumeAnalyzerRole()
        action = AnalyzeResumeAction()

        self.resume_analysis = await action.run(resume_text)
        self.current_round = 1
        self.state = "interviewing"

        # 生成第一个问题
        return await self._generate_next_question()

    async def submit_answer(self, answer: str):
        """提交回答"""
        if self.state != "interviewing":
            raise ValueError("Session not in interviewing state")

        # 评分回答
        scorer = ScoringRole()
        score_action = ScoreAnswerAction()
        score = await score_action.run(
            question=self.history[-1]["question"],
            answer=answer,
            context=self.resume_analysis
        )

        # 记录历史
        self.history.append({
            "round": self.current_round,
            "question": self.history[-1]["question"],
            "answer": answer,
            "score": score
        })

        # 判断是否结束
        if self.current_round >= self.max_rounds:
            self.state = "completed"
            return await self._generate_final_advice()
        else:
            self.current_round += 1
            return await self._generate_next_question()

    async def _generate_next_question(self):
        """生成下一个问题"""
        interviewer = InterviewerRole()
        question_action = GenerateQuestionAction()

        question = await question_action.run(
            resume_analysis=self.resume_analysis,
            round_num=self.current_round,
            history=self.history
        )

        # 预先保存问题到历史
        self.history.append({
            "round": self.current_round,
            "question": question,
            "answer": None,
            "score": None
        })

        return {"question": question}

    async def _generate_final_advice(self):
        """生成最终建议"""
        advisor = CareerAdvisorRole()
        advice_action = GenerateAdviceAction()

        advice = await advice_action.run(
            interview_history=self.history,
            resume_analysis=self.resume_analysis
        )

        return {"advice": advice, "completed": True}
```

### 方案B：会话存储设计

```python
from typing import Dict, Optional
import asyncio
from datetime import datetime, timedelta

class SessionManager:
    """会话管理器 - 支持多用户并发"""

    def __init__(self):
        self.sessions: Dict[str, InterviewSession] = {}
        self.session_ttl = timedelta(hours=24)  # 24小时过期

    def create_session(self) -> str:
        """创建新会话"""
        import uuid
        session_id = str(uuid.uuid4())
        self.sessions[session_id] = InterviewSession(session_id)
        return session_id

    def get_session(self, session_id: str) -> Optional[InterviewSession]:
        """获取会话"""
        session = self.sessions.get(session_id)
        if session and self._is_session_expired(session):
            self.remove_session(session_id)
            return None
        return session

    def remove_session(self, session_id: str):
        """删除会话"""
        if session_id in self.sessions:
            del self.sessions[session_id]

    def _is_session_expired(self, session: InterviewSession) -> bool:
        """检查会话是否过期"""
        # 简化实现，实际应该记录创建时间
        return False

    async def cleanup_expired_sessions(self):
        """清理过期会话"""
        expired_sessions = [
            sid for sid, session in self.sessions.items()
            if self._is_session_expired(session)
        ]
        for sid in expired_sessions:
            self.remove_session(sid)

# 全局会话管理器
session_manager = SessionManager()
```

---

## 🌐 FastAPI集成设计

### API端点重新设计

```python
from fastapi import FastAPI, UploadFile, HTTPException
from pydantic import BaseModel
from typing import Optional

app = FastAPI()

class AnswerRequest(BaseModel):
    session_id: str
    answer: str

class SessionResponse(BaseModel):
    session_id: str
    resume_analysis: dict
    first_question: dict

class AnswerResponse(BaseModel):
    score: dict
    next_question: Optional[dict]
    advice: Optional[dict]
    is_completed: bool

@app.post("/interview/start", response_model=SessionResponse)
async def start_interview(resume: UploadFile):
    """开始面试"""
    try:
        # 1. 读取简历
        resume_text = await resume.read()
        resume_text = resume_text.decode('utf-8')

        # 2. 创建会话
        session_id = session_manager.create_session()
        session = session_manager.get_session(session_id)

        # 3. 开始面试流程
        result = await session.start(resume_text)

        return SessionResponse(
            session_id=session_id,
            resume_analysis=result["resume_analysis"],
            first_question=result
        )

    except Exception as e:
        raise HTTPException(500, f"Failed to start interview: {str(e)}")

@app.post("/interview/answer", response_model=AnswerResponse)
async def submit_answer(request: AnswerRequest):
    """提交回答"""
    try:
        # 1. 获取会话
        session = session_manager.get_session(request.session_id)
        if not session:
            raise HTTPException(404, "Session not found or expired")

        # 2. 处理回答
        result = await session.submit_answer(request.answer)

        # 3. 返回结果
        return AnswerResponse(
            score=result.get("score"),
            next_question=result.get("next_question") if not result.get("completed") else None,
            advice=result.get("advice"),
            is_completed=result.get("completed", False)
        )

    except ValueError as e:
        raise HTTPException(400, str(e))
    except Exception as e:
        raise HTTPException(500, f"Failed to process answer: {str(e)}")

@app.get("/interview/status/{session_id}")
async def get_session_status(session_id: str):
    """获取会话状态"""
    session = session_manager.get_session(session_id)
    if not session:
        raise HTTPException(404, "Session not found or expired")

    return {
        "session_id": session_id,
        "current_round": session.current_round,
        "max_rounds": session.max_rounds,
        "state": session.state,
        "history_count": len(session.history)
    }

@app.delete("/interview/{session_id}")
async def end_session(session_id: str):
    """结束会话"""
    session_manager.remove_session(session_id)
    return {"message": "Session ended successfully"}

# 后台任务：定期清理过期会话
@app.on_event("startup")
async def setup_background_tasks():
    asyncio.create_task(periodic_cleanup())

async def periodic_cleanup():
    """定期清理任务"""
    while True:
        await asyncio.sleep(3600)  # 每小时清理一次
        await session_manager.cleanup_expired_sessions()
```

---

## 🧪 ActionNode验证方案

### 最小验证测试

```python
# test_metagpt_apis.py
import asyncio
from metagpt.actions.action_node import ActionNode
from pydantic import BaseModel
from metagpt.llm import LLM

class TestOutput(BaseModel):
    name: str
    age: int
    description: str

async def test_action_node():
    """验证ActionNode的API"""
    try:
        # 配置LLM
        llm = LLM()

        # 创建ActionNode
        node = ActionNode(
            key="test_person",
            expected_type=TestOutput,
            instruction="生成一个测试人物信息，包含姓名、年龄和描述",
            schema="json"
        )

        # 执行 - 验证这个API是否正确
        result = await node.fill(llm, "生成一个程序员的信息")

        print("✅ ActionNode API验证成功:")
        print(f"结果: {result}")
        print(f"类型: {type(result)}")

        return True

    except Exception as e:
        print(f"❌ ActionNode API验证失败: {e}")
        print("需要调整API调用方式")
        return False

async def test_role_basic():
    """验证Role基本功能"""
    try:
        from metagpt.roles.role import Role

        # 创建简单Role
        class TestRole(Role):
            name: str = "TestRole"
            profile: str = "测试角色"
            goal: str = "测试目标"
            constraints: str = "测试约束"

        role = TestRole()
        print(f"✅ Role创建成功: {role.name}")
        return True

    except Exception as e:
        print(f"❌ Role创建失败: {e}")
        return False

if __name__ == "__main__":
    async def main():
        print("开始MetaGPT API验证...")

        action_ok = await test_action_node()
        role_ok = await test_role_basic()

        if action_ok and role_ok:
            print("🎉 所有API验证通过，可以开始实现!")
        else:
            print("⚠️ 需要调整API调用方式")

    asyncio.run(main())
```

---

## 📋 修订后的实施计划

### Day 1: 验证和基础搭建（今天）

```
上午 (3小时):
1. ✅ MetaGPT环境搭建
2. ✅ 运行API验证测试
3. ❓ 根据验证结果调整API调用方式

下午 (4小时):
4. ✅ 实现SessionManager
5. ✅ 实现InterviewSession基础结构
6. ✅ 配置FastAPI基础路由

晚上 (2小时):
7. ✅ 编写基础单元测试
8. ✅ 确认交互式工作流程
```

### Day 2-3: 核心Agent实现

```
Day 2:
- ResumeAnalyzerRole + AnalyzeResumeAction
- InterviewerRole + GenerateQuestionAction
- 基础测试

Day 3:
- ScoringRole + ScoreAnswerAction
- CareerAdvisorRole + GenerateAdviceAction
- 集成测试
```

### 关键优势

✅ **解决了交互问题**: 不再依赖env.run()，改为分阶段调用
✅ **会话隔离**: 每个用户独立的Session实例
✅ **状态管理**: 清晰的会话状态跟踪
✅ **API简洁**: FastAPI端点设计清晰直观
✅ **易于测试**: 每个组件都可以独立测试

这个修订方案完全解决了你提出的3个关键问题，让架构设计更加实用和可实施！