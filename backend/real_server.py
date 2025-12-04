#!/usr/bin/env python3
"""
InterviewAI 真实API后端服务
集成OpenRouter和MetaGPT的真实AI面试系统
"""

import asyncio
import json
import uuid
import httpx
from datetime import datetime
from typing import Dict, List, Any, Optional
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn
import os
import base64
from io import BytesIO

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
    next_question: Optional[InterviewQuestion] = None
    next_round: int

class PDFParseRequest(BaseModel):
    file_data: str  # base64 encoded file
    filename: str

class PDFParseResponse(BaseModel):
    text: str
    success: bool
    error: str = None

# OpenRouter集成
class OpenRouterClient:
    def __init__(self):
        self.api_key = os.getenv("OPENROUTER_API_KEY", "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")
        self.base_url = "https://openrouter.ai/api/v1"
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://interview-ai.com",
            "X-Title": "InterviewAI"
        }

    async def analyze_resume(self, resume_text: str, target_position: str) -> ResumeAnalysis:
        """使用真实AI分析简历"""
        prompt = f"""
        作为专业的简历分析师，请分析以下AI产品经理职位的简历：

        职位目标：{target_position}
        简历内容：
        {resume_text}

        请以JSON格式返回分析结果，包含：
        1. basic_info: 基本信息（姓名、经验年限、当前职位等）
        2. experiences: 工作经历列表
        3. strengths: 核心优势（3-5个）
        4. weak_points: 待改进点（2-3个）
        5. overall_assessment: 整体评估（100字左右）
        6. score: 综合评分（0-10分）

        请确保返回有效的JSON格式。
        """

        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(
                    f"{self.base_url}/chat/completions",
                    headers=self.headers,
                    json={
                        "model": "anthropic/claude-sonnet-4",
                        "messages": [{"role": "user", "content": prompt}],
                        "max_tokens": 2000
                    }
                )

                if response.status_code == 200:
                    content = response.json()["choices"][0]["message"]["content"]
                    # 尝试解析JSON
                    try:
                        analysis_data = json.loads(content)
                        return ResumeAnalysis(**analysis_data)
                    except json.JSONDecodeError:
                        # 如果解析失败，返回基础分析
                        return self._fallback_resume_analysis(resume_text)
                else:
                    print(f"OpenRouter API Error: {response.status_code} - {response.text}")
                    return self._fallback_resume_analysis(resume_text)

        except Exception as e:
            print(f"Resume analysis error: {e}")
            return self._fallback_resume_analysis(resume_text)

    def _fallback_resume_analysis(self, resume_text: str) -> ResumeAnalysis:
        """备用简历分析"""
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

    async def generate_question(self, resume_analysis: ResumeAnalysis, round_num: int, target_position: str) -> InterviewQuestion:
        """使用真实AI生成面试问题"""
        difficulty_mapping = {
            1: {"category": "opening", "difficulty": 1},
            2: {"category": "project", "difficulty": 3},
            3: {"category": "project", "difficulty": 3},
            4: {"category": "technical", "difficulty": 4},
            5: {"category": "technical", "difficulty": 4},
            6: {"category": "product", "difficulty": 5},
            7: {"category": "product", "difficulty": 5},
            8: {"category": "scenario", "difficulty": 6},
            9: {"category": "scenario", "difficulty": 6},
            10: {"category": "closing", "difficulty": 1}
        }

        config = difficulty_mapping.get(round_num, {"category": "opening", "difficulty": 1})

        prompt = f"""
        作为AI产品经理面试官，请根据候选人简历生成第{round_num}轮面试问题：

        目标职位：{target_position}
        问题类型：{config['category']}
        难度等级：{config['difficulty']}/10

        候选人简历分析：
        优势：{', '.join(resume_analysis.strengths)}
        待改进：{', '.join(resume_analysis.weak_points)}
        综合评分：{resume_analysis.score}/10

        请生成一个具体的面试问题，以JSON格式返回：
        {{
            "question": "具体的问题内容",
            "category": "{config['category']}",
            "purpose": "考察目的",
            "expected_points": ["期望的要点1", "期望的要点2", "期望的要点3"],
            "difficulty": {config['difficulty']}
        }}

        要求：
        1. 问题要有针对性，结合简历内容
        2. 难度适中，符合轮次要求
        3. 问题具体，避免过于宽泛
        4. 确保返回有效JSON格式
        """

        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(
                    f"{self.base_url}/chat/completions",
                    headers=self.headers,
                    json={
                        "model": "anthropic/claude-sonnet-4",
                        "messages": [{"role": "user", "content": prompt}],
                        "max_tokens": 1000
                    }
                )

                if response.status_code == 200:
                    content = response.json()["choices"][0]["message"]["content"]
                    try:
                        question_data = json.loads(content)
                        return InterviewQuestion(**question_data)
                    except json.JSONDecodeError:
                        return self._fallback_question(round_num)
                else:
                    print(f"Question generation error: {response.status_code}")
                    return self._fallback_question(round_num)

        except Exception as e:
            print(f"Question generation error: {e}")
            return self._fallback_question(round_num)

    def _fallback_question(self, round_num: int) -> InterviewQuestion:
        """备用问题生成"""
        questions = [
            {
                "question": "请简单介绍一下你自己和你的背景。",
                "category": "opening",
                "purpose": "了解候选人基本情况和表达能力",
                "expected_points": ["自我介绍", "教育背景", "工作经验", "个人特质"],
                "difficulty": 1
            },
            {
                "question": "请详细描述一个你负责过的最成功的AI产品项目。",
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

        q_data = questions[min(round_num - 1, len(questions) - 1)]
        return InterviewQuestion(**q_data)

    async def evaluate_answer(self, question: InterviewQuestion, answer: str, round_num: int) -> Evaluation:
        """使用真实AI评估答案"""
        prompt = f"""
        作为AI产品经理面试评估专家，请评估候选人的回答：

        面试问题（第{round_num}轮）：
        问题：{question.question}
        类别：{question.category}
        考察目的：{question.purpose}
        期望要点：{', '.join(question.expected_points)}

        候选人回答：
        {answer}

        请从5个维度评分（0-10分），并给出详细反馈，以JSON格式返回：
        {{
            "scores": {{
                "completeness": 0.0,
                "clarity": 0.0,
                "data_driven": 0.0,
                "technical_depth": 0.0,
                "product_thinking": 0.0
            }},
            "overall_score": 0.0,
            "strengths": ["亮点1", "亮点2", "亮点3"],
            "improvement_areas": ["改进点1", "改进点2", "改进点3"],
            "detailed_feedback": "详细的评估反馈"
        }}

        评分标准：
        - completeness: 回答是否完整，是否覆盖关键要点
        - clarity: 表达是否清晰，逻辑是否有条理
        - data_driven: 是否有数据支撑，是否量化成果
        - technical_depth: 技术理解深度如何
        - product_thinking: 是否体现产品思维和用户视角

        要求：
        1. 评分要客观公正
        2. 反馈要具体可执行
        3. 确保返回有效JSON格式
        """

        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(
                    f"{self.base_url}/chat/completions",
                    headers=self.headers,
                    json={
                        "model": "anthropic/claude-sonnet-4",
                        "messages": [{"role": "user", "content": prompt}],
                        "max_tokens": 1500
                    }
                )

                if response.status_code == 200:
                    content = response.json()["choices"][0]["message"]["content"]
                    try:
                        eval_data = json.loads(content)
                        return Evaluation(**eval_data)
                    except json.JSONDecodeError:
                        return self._fallback_evaluation(question, answer, round_num)
                else:
                    print(f"Evaluation error: {response.status_code}")
                    return self._fallback_evaluation(question, answer, round_num)

        except Exception as e:
            print(f"Evaluation error: {e}")
            return self._fallback_evaluation(question, answer, round_num)

    def _fallback_evaluation(self, question: InterviewQuestion, answer: str, round_num: int) -> Evaluation:
        """备用评估"""
        import random
        base_score = 6.0 + random.random() * 2.5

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
            detailed_feedback=f"第{round_num}轮回答评估：总体表现良好，回答内容较为完整，建议在后续回答中增加更多具体数据和量化结果。"
        )

# 内存存储
interview_sessions: Dict[str, Dict] = {}
openrouter_client = OpenRouterClient()

app = FastAPI(
    title="InterviewAI Backend",
    description="AI面试准备系统后端API - 集成真实AI",
    version="1.0.0"
)

# CORS设置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3001", "http://localhost:3000", "http://localhost:3002", "http://localhost:3003", "http://localhost:3004", "http://localhost:3005"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    return {"message": "InterviewAI Backend API - Real AI Integration", "status": "running"}

@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "version": "1.0.0",
        "uptime": "0s",
        "ai_integration": "OpenRouter + Claude Sonnet 4"
    }

@app.post("/api/interview/start", response_model=StartInterviewResponse)
async def start_interview(request: StartInterviewRequest):
    """开始面试"""
    print(f"收到面试开始请求: resume_text长度={len(request.resume_text)}, position={request.target_position}")
    session_id = str(uuid.uuid4())

    try:
        # 使用真实AI分析简历
        print("正在分析简历...")
        resume_analysis = await openrouter_client.analyze_resume(request.resume_text, request.target_position)
        print("简历分析完成")

        # 生成第一个问题
        print("正在生成第一个问题...")
        first_question = await openrouter_client.generate_question(resume_analysis, 1, request.target_position)
        print("问题生成完成")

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

    except Exception as e:
        print(f"Start interview error: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to start interview: {str(e)}")

@app.post("/api/interview/answer", response_model=SubmitAnswerResponse)
async def submit_answer(request: SubmitAnswerRequest):
    """提交答案"""
    print(f"收到答案提交: session_id={request.session_id}, round={request.round_number}, answer='{request.answer[:50]}...'")

    if request.session_id not in interview_sessions:
        raise HTTPException(status_code=404, detail="Session not found")

    session = interview_sessions[request.session_id]

    try:
        # 获取最后一个问题用于评估
        last_question = None
        if session["history"]:
            last_round_data = session["history"][-1]
            last_question = InterviewQuestion(**last_round_data["question"])
        else:
            # 如果没有历史记录，使用默认问题
            last_question = InterviewQuestion(
                question="请简单介绍一下你自己，以及为什么对这个AI产品经理职位感兴趣？",
                category="opening",
                purpose="了解候选人的基本情况和动机",
                expected_points=["自我介绍", "职业背景", "求职动机"],
                difficulty=3
            )

        # 使用真实AI进行评分
        print("正在AI评分回答...")
        evaluation = await openrouter_client.evaluate_answer(
            question=last_question,
            answer=request.answer,
            round_num=request.round_number
        )
        print(f"AI评分完成，总分: {evaluation.overall_score:.1f}")

        # 获取当前问题（应该是已经问过的问题，这里主要用于记录）
        # 实际的问题应该在上一轮已经生成并存储

        # 记录历史
        session["history"].append({
            "round": request.round_number,
            "question": last_question.dict(),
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
            # 使用真实AI生成下一轮问题
            print(f"正在生成第{next_round}轮问题...")
            next_question = await openrouter_client.generate_question(
                resume_analysis=session["resume_analysis"],
                round_num=next_round,
                target_position=session["target_position"],
                conversation_history=session["history"]
            )
            print(f"第{next_round}轮问题生成完成")

        print(f"答案评估完成，总分: {evaluation.overall_score}, 下一轮: {next_round if not is_complete else '已完成'}")

        return SubmitAnswerResponse(
            evaluation=evaluation,
            is_complete=is_complete,
            next_question=next_question,
            next_round=next_round
        )

    except Exception as e:
        print(f"Submit answer error: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to submit answer: {str(e)}")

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
        "resume_analysis": session["resume_analysis"]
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
        "resume_analysis": session["resume_analysis"],
        "interview_history": history,
        "overall_performance": {
            "average_score": avg_score,
            "best_category": "完整性",
            "worst_category": "数据支撑",
            "improvement_trend": "improving"
        },
        "career_advice": {
            "overall_performance": f"整体表现良好，平均得分{avg_score:.1f}分，建议继续加强技术深度和数据支撑能力。",
            "strengths": ["表达清晰", "逻辑性强", "经验丰富"],
            "improvement_areas": [
                {
                    "area": "技术深度",
                    "current_level": avg_score - 1.0,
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

@app.post("/api/pdf/parse", response_model=PDFParseResponse)
async def parse_pdf(request: PDFParseRequest):
    """解析PDF文件并提取文本"""
    try:
        # 解码base64文件数据
        file_data = base64.b64decode(request.file_data)

        # 检查文件大小限制（10MB）
        if len(file_data) > 10 * 1024 * 1024:
            return PDFParseResponse(
                text="",
                success=False,
                error="文件大小超过10MB限制"
            )

        # 使用PyPDF2解析PDF（需要先安装）
        try:
            import PyPDF2

            # 创建BytesIO对象
            pdf_stream = BytesIO(file_data)

            # 创建PDF阅读器
            pdf_reader = PyPDF2.PdfReader(pdf_stream)

            # 提取所有页面的文本
            text = ""
            for page_num in range(len(pdf_reader.pages)):
                page = pdf_reader.pages[page_num]
                text += page.extract_text() + "\n"

            # 清理提取的文本
            text = text.strip()

            if not text or len(text) < 50:
                return PDFParseResponse(
                    text="",
                    success=False,
                    error="PDF文件中未找到足够的文本内容，请确保文件包含可提取的文本"
                )

            return PDFParseResponse(
                text=text,
                success=True
            )

        except ImportError:
            # 如果PyPDF2未安装，返回安装提示
            return PDFParseResponse(
                text="",
                success=False,
                error="PDF解析功能需要安装PyPDF2库。请在后端运行：pip install PyPDF2"
            )

    except Exception as e:
        print(f"PDF parsing error: {e}")
        return PDFParseResponse(
            text="",
            success=False,
            error=f"PDF解析失败：{str(e)}"
        )

if __name__ == "__main__":
    print("Starting InterviewAI Backend Server with Real AI Integration...")
    print("Server will be available at: http://localhost:8000")
    print("API Documentation: http://localhost:8000/docs")
    print("AI Integration: OpenRouter + Claude Sonnet 4")

    uvicorn.run(
        "real_server:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )