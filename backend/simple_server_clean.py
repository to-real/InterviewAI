#!/usr/bin/env python3
"""
 InterviewAI 
 
"""

import asyncio
import json
import uuid
from datetime import datetime
from typing import Dict, List, Any, Optional
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn

#  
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

#  
MOCK_QUESTIONS = [
    {
        "question": " ",
        "category": "opening",
        "purpose": " ",
        "expected_points": [" ", " ", " ", " "],
        "difficulty": 1
    },
    {
        "question": " AI ",
        "category": "project",
        "purpose": " ",
        "expected_points": [" ", " ", " ", " ", " "],
        "difficulty": 3
    },
    {
        "question": " AI ",
        "category": "technical",
        "purpose": " ",
        "expected_points": [" ", " ", " ", " "],
        "difficulty": 4
    }
]

#  
interview_sessions: Dict[str, Dict] = {}

app = FastAPI(
    title="InterviewAI Backend",
    description="AI API",
    version="1.0.0"
)

# CORS 
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3001", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def analyze_resume(resume_text: str) -> ResumeAnalysis:
    """ """
    return ResumeAnalysis(
        basic_info={
            "name": " ",
            "experience_years": "3-5 ",
            "current_role": "AI "
        },
        experiences=[
            {
                "title": "AI ",
                "company": " ",
                "duration": "2022- ",
                "description": " AI ",
                "achievements": [" 25%", " 3 "]
            }
        ],
        strengths=[
            " AI ",
            " ",
            " "
        ],
        weak_points=[
            " ",
            " "
        ],
        overall_assessment=" AI ",
        score=7.5
    )

def generate_question(round_num: int) -> InterviewQuestion:
    """ """
    if round_num <= len(MOCK_QUESTIONS):
        q_data = MOCK_QUESTIONS[round_num - 1]
        return InterviewQuestion(**q_data)
    else:
        #  
        return InterviewQuestion(
            question=" ",
            category="closing",
            purpose=" ",
            expected_points=[" ", " ", " "],
            difficulty=1
        )

def evaluate_answer(question: InterviewQuestion, answer: str, round_num: int) -> Evaluation:
    """ """
    import random

    base_score = 6.0 + random.random() * 3  # 6.0-9.0 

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
            " ",
            " ",
            " "
        ],
        improvement_areas=[
            " ",
            " ",
            " "
        ],
        detailed_feedback=f" {round_num} "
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
    """ """
    session_id = str(uuid.uuid4())

    #  
    resume_analysis = analyze_resume(request.resume_text)

    #  
    first_question = generate_question(1)

    #  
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
    """ """
    if request.session_id not in interview_sessions:
        raise HTTPException(status_code=404, detail="Session not found")

    session = interview_sessions[request.session_id]

    #  
    question = generate_question(request.round_number)
    evaluation = evaluate_answer(question, request.answer, request.round_number)

    #  
    session["history"].append({
        "round": request.round_number,
        "question": question.dict(),
        "answer": request.answer,
        "evaluation": evaluation.dict()
    })

    #  
    session["current_round"] = request.round_number + 1

    #  
    is_complete = request.round_number >= session["total_rounds"]

    next_question = None
    next_round = request.round_number + 1

    if not is_complete:
        next_question = generate_question(next_round)

    return SubmitAnswerResponse(
        evaluation=evaluation,
        is_complete=is_complete,
        next_question=next_question,
        next_round=next_round
    )

@app.get("/api/interview/session/{session_id}/status")
async def get_session_status(session_id: str):
    """ """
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
    """ """
    if session_id not in interview_sessions:
        raise HTTPException(status_code=404, detail="Session not found")

    session = interview_sessions[session_id]
    history = session.get("history", [])

    #  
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
            "best_category": " ",
            "worst_category": " ",
            "improvement_trend": "improving"
        },
        "career_advice": {
            "overall_performance": " ",
            "strengths": [" ", " ", " "],
            "improvement_areas": [
                {
                    "area": " ",
                    "current_level": 6.5,
                    "target_level": 8.0,
                    "gap_analysis": " AI ",
                    "actions": [" ", " ", " "],
                    "resources": [" ", " ", " "],
                    "timeline": "2-3 "
                }
            ],
            "next_steps": [" AI ", " ", " "],
            "recommended_resources": ["AI ", " ", " "]
        }
    }

if __name__ == "__main__":
    print("  Starting InterviewAI Backend Server...")
    print("  Server will be available at: http://localhost:8000")
    print("  API Documentation: http://localhost:8000/docs")

    uvicorn.run(
        "simple_server:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )