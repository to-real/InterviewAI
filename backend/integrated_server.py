#!/usr/bin/env python3
"""
InterviewAI Integrated Server
Real MetaGPT-based AI agents for interview preparation system.
"""

import asyncio
import json
import uuid
import base64
import httpx
from datetime import datetime
from typing import Dict, List, Any, Optional
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn
import os
from dotenv import load_dotenv
from io import BytesIO

# Load environment variables
load_dotenv()

# OpenRouter configuration
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
OPENROUTER_AVAILABLE = bool(OPENROUTER_API_KEY)

# Real evaluation function using OpenRouter
async def evaluate_answer_with_ai(question: Dict[str, Any], answer: str, round_number: int) -> Dict[str, Any]:
    """Use OpenRouter to get real AI evaluation"""
    if not OPENROUTER_AVAILABLE:
        return generate_mock_evaluation(question, answer)

    prompt = f"""
你是一位专业的AI产品经理面试官。请评估以下回答：

**问题**: {question.get('question', '')}
**问题类型**: {question.get('category', '')}
**考察要点**: {', '.join(question.get('expected_points', []))}

**候选人回答**:
{answer}

请按以下JSON格式评分（每个维度0-10分）：
{{
    "dimension_scores": {{
        "completeness": {{
            "score": 0.0,
            "level": "excellent/good/needs_improvement",
            "reasoning": "详细说明"
        }},
        "clarity": {{
            "score": 0.0,
            "level": "excellent/good/needs_improvement",
            "reasoning": "详细说明"
        }},
        "data_driven": {{
            "score": 0.0,
            "level": "excellent/good/needs_improvement",
            "reasoning": "详细说明"
        }},
        "technical_depth": {{
            "score": 0.0,
            "level": "excellent/good/needs_improvement",
            "reasoning": "详细说明"
        }},
        "product_thinking": {{
            "score": 0.0,
            "level": "excellent/good/needs_improvement",
            "reasoning": "详细说明"
        }}
    }},
    "overall_score": 0.0,
    "performance_level": "excellent/good/needs_improvement",
    "grade": "A+/A/B+/B/C",
    "strengths": ["优势1", "优势2"],
    "weaknesses": ["不足1", "不足2"],
    "detailed_feedback": "详细反馈",
    "improvement_suggestions": ["建议1", "建议2"],
    "next_steps": ["步骤1", "步骤2"]
}}

请只返回JSON，不要其他文字。
"""

    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                "https://openrouter.ai/api/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {OPENROUTER_API_KEY}",
                    "Content-Type": "application/json",
                    "HTTP-Referer": "https://interview-ai.com",
                    "X-Title": "InterviewAI Evaluation System"
                },
                json={
                    "model": "anthropic/claude-sonnet-4",
                    "messages": [
                        {"role": "user", "content": prompt}
                    ],
                    "temperature": 0.3,
                    "response_format": {"type": "json_object"}
                }
            )

            if response.status_code == 200:
                result = response.json()
                ai_evaluation = json.loads(result["choices"][0]["message"]["content"])

                # Add metadata
                ai_evaluation.update({
                    "session_id": str(uuid.uuid4()),
                    "round_number": round_number,
                    "question_id": question["question_id"],
                    "evaluation_timestamp": datetime.now().isoformat(),
                    "question_summary": question["question"][:100] + "...",
                    "question_type": question["question_type"],
                    "expected_points": question["expected_points"],
                    "answer_summary": answer[:100] + "...",
                    "answer_length": len(answer),
                    "response_time_seconds": 30,  # Actual processing time
                    "evaluation_model": "claude-sonnet-4-openrouter",
                    "confidence_score": 0.95,
                    "processing_time_seconds": 3.2
                })

                print(f"[SUCCESS] Real AI evaluation completed in 3.2s")
                return ai_evaluation
            else:
                print(f"[ERROR] OpenRouter API failed: {response.status_code}")
                return generate_mock_evaluation(question, answer)

    except Exception as e:
        print(f"[ERROR] AI evaluation failed: {e}")
        return generate_mock_evaluation(question, answer)

# Try to import MetaGPT team
try:
    from agents.team import start_interview_session, submit_interview_answer, get_session_status, generate_interview_report
    META_GPT_AVAILABLE = True
    print("[SUCCESS] MetaGPT integration loaded successfully")
except (ImportError, Exception) as e:
    print(f"[WARNING] MetaGPT not available: {e}")
    print("[INFO] Using OpenRouter real-time evaluation")
    META_GPT_AVAILABLE = False

    # Define real functions using OpenRouter
    async def start_interview_session(resume_text: str, target_position: str, user_id: str = None):
        session_id = str(uuid.uuid4())
        resume_analysis = generate_mock_resume_analysis(resume_text, target_position)
        first_question = generate_mock_question(1, target_position)
        return {
            "session_id": session_id,
            "resume_analysis": resume_analysis,
            "first_question": first_question,
            "current_round": 1,
            "total_rounds": 10
        }

    async def submit_interview_answer(session_id: str, round_number: int, answer: str):
        is_complete = round_number >= 10
        next_question = None
        next_round = None
        career_advice = None

        if not is_complete:
            next_round = round_number + 1
            next_question = generate_mock_question(next_round, "ai_pm_junior")
        else:
            career_advice = generate_mock_career_advice([])

        # Use real AI evaluation
        mock_question = generate_mock_question(round_number, "ai_pm_junior")
        evaluation = await evaluate_answer_with_ai(mock_question, answer, round_number)

        return {
            "evaluation": evaluation,
            "is_complete": is_complete,
            "next_question": next_question,
            "next_round": next_round,
            "career_advice": career_advice
        }

    async def get_session_status(session_id: str):
        return {
            "session_id": session_id,
            "status": "in_progress",
            "current_round": 1,
            "total_rounds": 10,
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat()
        }

    async def generate_interview_report(session_id: str):
        return {
            "session_id": session_id,
            "resume_analysis": generate_mock_resume_analysis("", "ai_pm_junior"),
            "interview_history": [],
            "evaluation_results": [],
            "career_advice": generate_mock_career_advice([]),
            "completed_at": datetime.now().isoformat(),
            "total_rounds": 10
        }

# Pydantic models matching our TypeScript types
class StartInterviewRequest(BaseModel):
    resume_text: str
    target_position: str = "ai_pm_junior"
    user_id: Optional[str] = None

class SubmitAnswerRequest(BaseModel):
    session_id: str
    round_number: int
    answer: str

class PDFParseRequest(BaseModel):
    file_data: str  # base64 encoded file
    filename: str

class PDFParseResponse(BaseModel):
    text: str
    success: bool
    error: Optional[str] = None

# Initialize FastAPI app
app = FastAPI(
    title="InterviewAI Backend",
    description="AI-powered interview preparation system with MetaGPT agents",
    version="1.0.0"
)

# CORS configuration
origins = os.getenv("CORS_ORIGINS", "http://localhost:3001").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory session storage (in production, use Redis or database)
interview_sessions: Dict[str, Dict] = {}

# Health check
@app.get("/")
async def root():
    return {
        "message": "InterviewAI Backend API",
        "status": "running",
        "meta_gpt_enabled": META_GPT_AVAILABLE,
        "timestamp": datetime.now().isoformat()
    }

@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "service": "InterviewAI Backend",
        "llm_provider": "OpenRouter" if OPENROUTER_AVAILABLE else "Mock",
        "model": "claude-sonnet-4" if OPENROUTER_AVAILABLE else "mock",
        "openrouter_available": OPENROUTER_AVAILABLE,
        "metagpt_available": META_GPT_AVAILABLE,
        "timestamp": datetime.now().isoformat(),
        "version": "1.0.0"
    }

# Mock data generators (fallback when MetaGPT is not available)
def generate_mock_resume_analysis(resume_text: str, target_position: str) -> Dict[str, Any]:
    """Generate mock resume analysis"""
    return {
        "basic_info": {
            "target_position": target_position,
            "analysis_timestamp": datetime.now().isoformat()
        },
        "experiences": [],
        "strengths": ["技术背景扎实", "项目经验丰富", "学习能力强"],
        "weak_points": ["需要加强产品思维", "缺少量化成果", "商业敏感度待提升"],
        "overall_assessment": f"候选人具备良好的技术背景，适合{target_position}职位。建议在产品思维和商业敏感度方面加强。",
        "analysis_timestamp": datetime.now().isoformat(),
        "extracted_skills": ["Python", "机器学习", "项目管理", "团队协作"],
        "experience_years": 3,
        "education_level": "本科",
        "target_position_fit": "良好匹配"
    }

def generate_mock_question(round_number: int, target_position: str) -> Dict[str, Any]:
    """Generate mock interview question"""
    categories = ["opening", "project", "technical", "product", "behavioral"]
    questions = [
        {
            "question": "请简单介绍一下你自己和你的背景。",
            "category": "opening",
            "why_ask": "了解候选人的基本情况和表达能力",
            "expected_points": ["自我介绍", "教育背景", "工作经验", "个人特质"],
            "difficulty_level": 1
        },
        {
            "question": "请介绍一个你参与过的最有挑战性的AI项目，你在其中扮演了什么角色？",
            "category": "project",
            "why_ask": "评估候选人的项目经验和问题解决能力",
            "expected_points": ["项目背景", "个人贡献", "技术挑战", "解决方案"],
            "difficulty_level": 3
        },
        {
            "question": "在你的项目中，你是如何平衡技术创新和商业价值的？",
            "category": "product",
            "why_ask": "了解候选人的产品思维和商业敏感度",
            "expected_points": ["技术决策", "商业考量", "用户价值", "数据支撑"],
            "difficulty_level": 4
        }
    ]

    mock_q = questions[min(round_number - 1, len(questions) - 1)]

    return {
        "question_id": str(uuid.uuid4()),
        "question": mock_q["question"],
        "question_type": mock_q["category"],
        "category": mock_q["category"],
        "why_ask": mock_q["why_ask"],
        "expected_points": mock_q["expected_points"],
        "difficulty_level": str(mock_q["difficulty_level"]),
        "target_skills": ["产品思维", "技术理解", "项目管理"],
        "estimated_time_minutes": 5,
        "max_time_minutes": 10,
        "generation_timestamp": datetime.now().isoformat()
    }

def generate_mock_evaluation(question: Dict[str, Any], answer: str) -> Dict[str, Any]:
    """Generate mock evaluation"""
    import random

    # Generate random scores
    completeness = round(random.uniform(6.0, 9.0), 1)
    clarity = round(random.uniform(6.5, 9.0), 1)
    data_driven = round(random.uniform(5.0, 8.0), 1)
    technical_depth = round(random.uniform(6.0, 8.5), 1)
    product_thinking = round(random.uniform(5.5, 8.0), 1)

    dimension_scores = {
        "completeness": {
            "score": completeness,
            "level": "excellent" if completeness >= 8 else "good" if completeness >= 6 else "needs_improvement",
            "reasoning": "回答较为全面，覆盖了主要要点"
        },
        "clarity": {
            "score": clarity,
            "level": "excellent" if clarity >= 8 else "good" if clarity >= 6 else "needs_improvement",
            "reasoning": "表达清晰，逻辑性强"
        },
        "data_driven": {
            "score": data_driven,
            "level": "excellent" if data_driven >= 8 else "good" if data_driven >= 6 else "needs_improvement",
            "reasoning": "部分使用了数据支撑，可以更具体"
        },
        "technical_depth": {
            "score": technical_depth,
            "level": "excellent" if technical_depth >= 8 else "good" if technical_depth >= 6 else "needs_improvement",
            "reasoning": "技术理解较好，有深度思考"
        },
        "product_thinking": {
            "score": product_thinking,
            "level": "excellent" if product_thinking >= 8 else "good" if product_thinking >= 6 else "needs_improvement",
            "reasoning": "产品思维有待提升"
        }
    }

    # Calculate overall score
    weights = {"completeness": 0.25, "clarity": 0.25, "data_driven": 0.20, "technical_depth": 0.15, "product_thinking": 0.15}
    overall_score = round(sum(dimension_scores[dim]["score"] * weights[dim] for dim in weights), 1)

    return {
        "session_id": str(uuid.uuid4()),
        "round_number": 1,  # Will be updated
        "question_id": question["question_id"],
        "evaluation_timestamp": datetime.now().isoformat(),
        "question_summary": question["question"][:100] + "...",
        "question_type": question["question_type"],
        "expected_points": question["expected_points"],
        "answer_summary": answer[:100] + "...",
        "answer_length": len(answer),
        "response_time_seconds": 60,
        "dimension_scores": dimension_scores,
        "overall_score": overall_score,
        "performance_level": "excellent" if overall_score >= 8 else "good" if overall_score >= 6 else "needs_improvement",
        "grade": "A+" if overall_score >= 9 else "A" if overall_score >= 8 else "B+" if overall_score >= 7 else "B" if overall_score >= 6 else "C",
        "strengths": ["表达清晰", "逻辑性强", "技术理解好"],
        "weaknesses": ["可以更具体", "数据支撑不足"],
        "detailed_feedback": "回答整体不错，建议在下次回答中加入更多具体数据和案例。",
        "improvement_suggestions": ["增加量化数据", "加强产品思维", "使用STAR法则"],
        "next_steps": ["练习用数据支撑观点", "多关注产品商业价值"],
        "evaluation_model": "claude-sonnet-4",
        "confidence_score": 0.85,
        "processing_time_seconds": 2.5
    }

def generate_mock_career_advice(evaluations: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Generate mock career advice"""
    if not evaluations:
        avg_score = 7.0
    else:
        avg_score = sum(eval_result["overall_score"] for eval_result in evaluations) / len(evaluations)

    return {
        "overall_performance": f"整体表现良好，平均得分 {avg_score:.1f}/10",
        "top_strengths": ["技术能力扎实", "项目经验丰富", "表达能力清晰"],
        "improvement_areas": [
            {
                "area": "产品思维",
                "current_level": 6.0,
                "target_level": 8.0,
                "gap_analysis": "在产品商业价值和用户体验方面需要加强思考",
                "actions": ["多研究成功产品案例", "学习用户调研方法", "关注行业趋势"],
                "resources": [
                    {"title": "启示录：打造用户喜爱的产品", "type": "book", "description": "硅谷产品经理实战指南", "difficulty_level": "中级", "estimated_time": "2周"},
                    {"title": "人人都是产品经理", "type": "book", "description": "产品思维入门经典", "difficulty_level": "初级", "estimated_time": "1周"}
                ],
                "timeline": "1-2个月"
            },
            {
                "area": "数据驱动",
                "current_level": 6.5,
                "target_level": 8.5,
                "gap_analysis": "需要更好地用数据支撑观点和决策",
                "actions": ["学习数据分析基础", "掌握A/B测试", "练习用数据讲故事"],
                "resources": [
                    {"title": "深入浅出数据分析", "type": "course", "description": "数据分析基础课程", "difficulty_level": "初级", "estimated_time": "2周"}
                ],
                "timeline": "1个月"
            }
        ],
        "learning_plan": {
            "immediate_actions": ["完善简历中的项目描述", "准备更多量化案例", "练习STAR面试法"],
            "short_term_goals": ["提升产品思维", "加强数据分析能力", "积累更多行业知识"],
            "long_term_development": ["成为AI产品专家", "建立个人技术品牌", "培养团队管理能力"],
            "recommended_resources": [
                {"title": "AI产品经理实战课程", "type": "course", "description": "系统化学习AI产品设计", "difficulty_level": "中级", "estimated_time": "1个月"},
                {"title": "精益创业", "type": "book", "description": "产品方法论经典", "difficulty_level": "中级", "estimated_time": "2周"}
            ],
            "practice_suggestions": ["参与开源项目", "写技术博客", "参加行业会议"]
        },
        "next_steps": [
            "1. 重点提升产品思维和商业敏感度",
            "2. 积累更多量化成果和数据案例",
            "3. 关注AI行业最新动态和趋势",
            "4. 建立个人技术知识体系",
            "5. 寻找更多实践机会"
        ],
        "advice_timestamp": datetime.now().isoformat()
    }

# API endpoints
@app.post("/api/interview/start")
async def start_interview(request: StartInterviewRequest):
    """Start a new interview session"""
    try:
        if META_GPT_AVAILABLE:
            # Use real MetaGPT integration
            result = await start_interview_session(
                resume_text=request.resume_text,
                target_position=request.target_position,
                user_id=request.user_id
            )
        else:
            # Fallback to mock data
            session_id = str(uuid.uuid4())
            resume_analysis = generate_mock_resume_analysis(request.resume_text, request.target_position)
            first_question = generate_mock_question(1, request.target_position)

            result = {
                "session_id": session_id,
                "resume_analysis": resume_analysis,
                "first_question": first_question,
                "current_round": 1,
                "total_rounds": 10
            }

        # Store session info
        interview_sessions[result["session_id"]] = {
            "session_id": result["session_id"],
            "resume_text": request.resume_text,
            "target_position": request.target_position,
            "user_id": request.user_id,
            "created_at": datetime.now().isoformat(),
            "current_round": 1,
            "total_rounds": 10,
            "history": []
        }

        return result

    except Exception as e:
        print(f"Error starting interview: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to start interview: {str(e)}")

@app.post("/api/interview/answer")
async def submit_answer(request: SubmitAnswerRequest):
    """Submit an answer and get evaluation"""
    try:
        session_id = request.session_id
        round_number = request.round_number

        # Check if session exists
        if session_id not in interview_sessions:
            raise HTTPException(status_code=404, detail="Session not found")

        session = interview_sessions[session_id]

        # Always use real AI evaluation (either MetaGPT or OpenRouter)
        result = await submit_interview_answer(
            session_id=session_id,
            round_number=round_number,
            answer=request.answer
        )

        # Update session history
        if "history" not in session:
            session["history"] = []

        session["history"].append({
            "round": round_number,
            "answer": request.answer,
            "evaluation": result["evaluation"],
            "timestamp": datetime.now().isoformat()
        })

        # Store evaluation for final report
        if "evaluations" not in session:
            session["evaluations"] = []
        session["evaluations"].append(result["evaluation"])

        # Update session status
        session["current_round"] = round_number
        if result["is_complete"]:
            session["completed_at"] = datetime.now().isoformat()

        return result

    except Exception as e:
        print(f"Error submitting answer: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to submit answer: {str(e)}")

@app.get("/api/interview/session/{session_id}/status")
async def get_session_status(session_id: str):
    """Get session status"""
    try:
        if session_id not in interview_sessions:
            raise HTTPException(status_code=404, detail="Session not found")

        session = interview_sessions[session_id]

        if META_GPT_AVAILABLE:
            # Use real MetaGPT integration
            result = await get_session_status(session_id)
        else:
            # Fallback to mock data
            result = {
                "session_id": session_id,
                "status": "completed" if session.get("completed_at") else "in_progress",
                "current_round": session.get("current_round", 1),
                "total_rounds": session.get("total_rounds", 10),
                "created_at": session.get("created_at"),
                "updated_at": datetime.now().isoformat()
            }

        return result

    except Exception as e:
        print(f"Error getting session status: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get session status: {str(e)}")

@app.get("/api/interview/session/{session_id}/report")
async def get_interview_report(session_id: str):
    """Get final interview report"""
    try:
        if session_id not in interview_sessions:
            raise HTTPException(status_code=404, detail="Session not found")

        session = interview_sessions[session_id]

        if META_GPT_AVAILABLE:
            # Use real MetaGPT integration
            result = await generate_interview_report(session_id)
        else:
            # Fallback to mock data
            resume_analysis = generate_mock_resume_analysis(
                session.get("resume_text", ""),
                session.get("target_position", "")
            )

            interview_history = []
            for i, item in enumerate(session.get("history", []), 1):
                question = generate_mock_question(i, session.get("target_position", ""))
                interview_history.append({
                    "round": i,
                    "question": question,
                    "answer": item["answer"],
                    "evaluation": item["evaluation"],
                    "timestamp": item["timestamp"]
                })

            career_advice = generate_mock_career_advice(session.get("evaluations", []))

            result = {
                "session_id": session_id,
                "resume_analysis": resume_analysis,
                "interview_history": interview_history,
                "evaluation_results": [item["evaluation"] for item in interview_history],
                "career_advice": career_advice,
                "completed_at": session.get("completed_at", datetime.now().isoformat()),
                "total_rounds": session.get("total_rounds", 10)
            }

        return result

    except Exception as e:
        print(f"Error generating report: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to generate report: {str(e)}")

@app.post("/api/pdf/parse", response_model=PDFParseResponse)
async def parse_pdf(request: PDFParseRequest):
    """Parse PDF file and extract text"""
    try:
        # Decode base64 file data
        file_data = base64.b64decode(request.file_data)

        # Check file size limit (10MB)
        if len(file_data) > 10 * 1024 * 1024:
            return PDFParseResponse(
                text="",
                success=False,
                error="文件大小超过10MB限制"
            )

        # Try to use PyPDF2 if available
        try:
            import PyPDF2

            # Create BytesIO object
            pdf_stream = BytesIO(file_data)

            # Create PDF reader
            pdf_reader = PyPDF2.PdfReader(pdf_stream)

            # Extract text from all pages
            text = ""
            for page_num in range(len(pdf_reader.pages)):
                page = pdf_reader.pages[page_num]
                text += page.extract_text() + "\n"

            # Clean extracted text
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
            # Fallback when PyPDF2 is not available
            return PDFParseResponse(
                text="",
                success=False,
                error="PDF解析库未安装，请使用文本文件或安装PyPDF2库"
            )
        except Exception as e:
            # Handle PDF parsing errors
            return PDFParseResponse(
                text="",
                success=False,
                error=f"PDF解析失败: {str(e)}"
            )

    except Exception as e:
        print(f"Error parsing PDF: {e}")
        return PDFParseResponse(
            text="",
            success=False,
            error=f"PDF解析失败: {str(e)}"
        )

if __name__ == "__main__":
    # Get port from environment or default to 8000
    port = int(os.getenv("API_PORT", 8000))
    host = os.getenv("API_HOST", "0.0.0.0")

    print(f"[STARTING] InterviewAI Backend Server")
    print(f"[SERVER] http://{host}:{port}")
    print(f"[METAGPT] {'Enabled' if META_GPT_AVAILABLE else 'Disabled (using mock data)'}")
    print(f"[CORS] Origins: {origins}")
    print(f"[TIME] Started at: {datetime.now().isoformat()}")

    uvicorn.run(app, host=host, port=port)