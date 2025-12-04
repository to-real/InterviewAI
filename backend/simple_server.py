#!/usr/bin/env python3
"""
简化的InterviewAI后端服务
用于测试前后端集成，暂时绕过复杂的依赖问题
"""

import asyncio
import json
import uuid
from datetime import datetime
from typing import Dict, List, Any, Optional, Union
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware  # CORS support
from pydantic import BaseModel
import uvicorn

# 数据模型
class StartInterviewRequest(BaseModel):
    resume_text: str
    target_position: str = "ai_pm_junior"
    user_id: str = None

class ResumeAnalysis(BaseModel):
    basic_info: Dict[str, str]
    experiences: List[Dict]
    strengths: List[str]
    weak_points: List[str]
    overall_assessment: str
    score: float

class InterviewQuestion(BaseModel):
    question: str
    category: str
    purpose: str
    expected_points: List[str]
    difficulty: int

class Evaluation(BaseModel):
    scores: Dict[str, float]
    overall_score: float
    strengths: List[str]
    improvement_areas: List[str]
    detailed_feedback: str

class StartInterviewResponse(BaseModel):
    session_id: str
    resume_analysis: ResumeAnalysis
    first_question: InterviewQuestion
    current_round: int
    total_rounds: int

class SubmitAnswerRequest(BaseModel):
    session_id: str
    round_number: int
    answer: str

class SubmitAnswerResponse(BaseModel):
    evaluation: Evaluation
    is_complete: bool
    next_round: int
    next_question: Optional[InterviewQuestion] = None

# 模拟数据
MOCK_QUESTIONS = [
    {
        "question": "请简单介绍一下你自己和你的背景。",
        "category": "opening",
        "purpose": "了解候选人基本情况和表达能力",
        "expected_points": ["自我介绍", "教育背景", "工作经验", "个人特质"],
        "difficulty": 1
    },
    {
        "question": "请详细描述一个你负责过的最成功的AI产品项目，包括你的角色、遇到的挑战和取得的成果。",
        "category": "project",
        "purpose": "深入了解项目经验和解决问题的能力",
        "expected_points": ["项目背景", "个人职责", "挑战分析", "解决方案", "成果量化"],
        "difficulty": 3
    },
    {
        "question": "在AI产品开发中，你如何平衡技术创新和用户体验？",
        "category": "technical",
        "purpose": "评估技术理解和产品思维",
        "expected_points": ["技术理解", "用户视角", "平衡能力", "决策逻辑"],
        "difficulty": 4
    }
]

# 内存存储
interview_sessions: Dict[str, Dict] = {}

app = FastAPI(
    title="InterviewAI Backend",
    description="AI面试准备系统后端API",
    version="1.0.0"
)

# CORS设置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3001", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def analyze_resume(resume_text: str) -> ResumeAnalysis:
    """简化的简历分析"""
    return ResumeAnalysis(
        basic_info={
            "name": "候选用户",
            "experience_years": "3-5年",
            "current_role": "AI产品经理"
        },
        experiences=[
            {
                "title": "AI产品经理",
                "company": "科技公司",
                "duration": "2022-至今",
                "description": "负责AI产品规划和设计",
                "achievements": ["提升用户参与度25%", "推出3个新功能"]
            }
        ],
        strengths=[
            "丰富的AI产品经验",
            "良好的数据分析能力",
            "出色的沟通协调技巧"
        ],
        weak_points=[
            "技术深度有待提升",
            "需要加强商业思维"
        ],
        overall_assessment="候选人具备良好的AI产品背景，但在技术深度和商业思维方面还有提升空间。",
        score=7.5
    )

def generate_question(round_num: int) -> InterviewQuestion:
    """生成面试问题"""
    if round_num <= len(MOCK_QUESTIONS):
        q_data = MOCK_QUESTIONS[round_num - 1]
        return InterviewQuestion(**q_data)
    else:
        # 默认问题
        return InterviewQuestion(
            question="你有什么问题想问我们吗？",
            category="closing",
            purpose="结束面试，给候选人提问机会",
            expected_points=["提问内容", "关注点", "职业规划"],
            difficulty=1
        )

def evaluate_answer(question: InterviewQuestion, answer: str, round_num: int) -> Evaluation:
    """简化的答案评估"""
    import random

    base_score = 6.0 + random.random() * 3  # 6.0-9.0之间

    return Evaluation(
        scores={
            "completeness": base_score - random.random(),
            "clarity": base_score - random.random(),
            "data_driven": base_score - random.random() * 1.5,
            "technical_depth": base_score - random.random() * 2,
            "product_thinking": base_score - random.random()
        },
        overall_score=base_score,
        strengths=[
            "回答结构清晰",
            "能够结合实际案例",
            "展示了良好的思考过程"
        ],
        improvement_areas=[
            "可以增加更多数据支撑",
            "建议深化技术理解",
            "可以多从用户角度思考"
        ],
        detailed_feedback=f"这是第{round_num}轮的回答评估。总体表现良好，回答内容较为完整，建议在后续回答中增加更多具体数据和量化结果。"
    )

@app.get("/")
async def root():
    return {"message": "InterviewAI Backend API", "status": "running"}

@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "version": "1.0.0",
        "uptime": "0s"
    }

@app.post("/api/interview/start", response_model=StartInterviewResponse)
async def start_interview(request: StartInterviewRequest):
    """开始面试"""
    session_id = str(uuid.uuid4())

    # 分析简历
    resume_analysis = analyze_resume(request.resume_text)

    # 生成第一个问题
    first_question = generate_question(1)

    # 创建会话
    interview_sessions[session_id] = {
        "session_id": session_id,
        "resume_text": request.resume_text,
        "target_position": request.target_position,
        "user_id": request.user_id,
        "resume_analysis": resume_analysis,
        "current_round": 1,
        "total_rounds": 10,
        "history": [],
        "created_at": datetime.now()
    }

    return StartInterviewResponse(
        session_id=session_id,
        resume_analysis=resume_analysis,
        first_question=first_question,
        current_round=1,
        total_rounds=10
    )

@app.post("/api/interview/answer", response_model=SubmitAnswerResponse)
async def submit_answer(request: SubmitAnswerRequest):
    """提交答案"""
    if request.session_id not in interview_sessions:
        raise HTTPException(status_code=404, detail="Session not found")

    session = interview_sessions[request.session_id]

    # 评估答案
    question = generate_question(request.round_number)
    evaluation = evaluate_answer(question, request.answer, request.round_number)

    # 记录历史
    session["history"].append({
        "round": request.round_number,
        "question": question.dict(),
        "answer": request.answer,
        "evaluation": evaluation.dict()
    })

    # 更新轮次
    session["current_round"] = request.round_number + 1

    # 检查是否完成
    is_complete = request.round_number >= session["total_rounds"]

    next_question = None
    next_round = request.round_number + 1

    if not is_complete:
        next_question = generate_question(next_round)

    # 构建响应数据
    response_data = {
        "evaluation": evaluation,
        "is_complete": is_complete,
        "next_round": next_round
    }

    # 只有在面试未完成时才添加 next_question
    if not is_complete:
        response_data["next_question"] = next_question

    return SubmitAnswerResponse(**response_data)

@app.get("/api/interview/session/{session_id}/status")
async def get_session_status(session_id: str):
    """获取会话状态"""
    if session_id not in interview_sessions:
        raise HTTPException(status_code=404, detail="Session not found")

    session = interview_sessions[session_id]

    return {
        "session_id": session_id,
        "status": "active" if session["current_round"] <= session["total_rounds"] else "completed",
        "current_round": session["current_round"],
        "total_rounds": session["total_rounds"],
        "started_at": session["created_at"].isoformat(),
        "resume_analysis": session["resume_analysis"].dict()
    }

@app.get("/api/interview/session/{session_id}/report")
async def get_interview_report(session_id: str):
    """获取面试报告"""
    if session_id not in interview_sessions:
        raise HTTPException(status_code=404, detail="Session not found")

    session = interview_sessions[session_id]
    history = session.get("history", [])

    # 计算平均分
    if history:
        avg_score = sum(item["evaluation"]["overall_score"] for item in history) / len(history)
    else:
        avg_score = 0.0

    return {
        "session_id": session_id,
        "resume_analysis": session["resume_analysis"].dict(),
        "interview_history": history,
        "overall_performance": {
            "average_score": avg_score,
            "best_category": "完整性",
            "worst_category": "数据支撑",
            "improvement_trend": "improving"
        },
        "career_advice": {
            "overall_performance": "整体表现良好，建议继续加强技术深度和数据支撑能力。",
            "strengths": ["表达清晰", "逻辑性强", "经验丰富"],
            "improvement_areas": [
                {
                    "area": "技术深度",
                    "current_level": 6.5,
                    "target_level": 8.0,
                    "gap_analysis": "对AI技术的理解还需要更加深入",
                    "actions": ["深入学习机器学习原理", "关注技术趋势", "参与技术讨论"],
                    "resources": ["技术博客", "在线课程", "技术书籍"],
                    "timeline": "2-3个月"
                }
            ],
            "next_steps": ["继续学习AI技术", "练习数据分析", "参与更多项目"],
            "recommended_resources": ["AI产品经理课程", "技术博客", "行业报告"]
        }
    }

if __name__ == "__main__":
    print("🚀 Starting InterviewAI Backend Server...")
    print("📍 Server will be available at: http://localhost:8000")
    print("📖 API Documentation: http://localhost:8000/docs")

    uvicorn.run(
        "simple_server:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )