"""
Interview API Routes
Handles interview session management and interaction
"""
from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
import logging

from services.interview_service import InterviewService
from config.settings import settings

logger = logging.getLogger(__name__)

# Create router
router = APIRouter(prefix="/api/interview", tags=["interview"])

# Initialize interview service (will be initialized with API key)
interview_service: Optional[InterviewService] = None


def get_interview_service() -> InterviewService:
    """Get or create interview service instance"""
    global interview_service
    if interview_service is None:
        interview_service = InterviewService(openrouter_api_key=settings.openrouter_api_key)
    return interview_service


# Request/Response Models
class StartInterviewRequest(BaseModel):
    """Request to start a new interview"""
    resume_text: str = Field(..., description="Candidate's resume text", min_length=50, max_length=10000)
    target_position: str = Field(default="ai_pm_junior", description="Target position for interview")
    user_id: Optional[str] = Field(None, description="Optional user identifier")


class StartInterviewResponse(BaseModel):
    """Response when starting an interview"""
    session_id: str
    resume_analysis: Dict[str, Any]
    first_question: Dict[str, Any]
    current_round: int
    total_rounds: int


class SubmitAnswerRequest(BaseModel):
    """Request to submit an answer"""
    session_id: str = Field(..., description="Session identifier")
    round_number: int = Field(..., ge=1, le=10, description="Current round number")
    answer: str = Field(..., description="Candidate's answer", min_length=10, max_length=2000)


class SubmitAnswerResponse(BaseModel):
    """Response after submitting answer"""
    evaluation: Dict[str, Any]
    is_complete: bool
    next_question: Optional[Dict[str, Any]] = None
    next_round: Optional[int] = None
    career_advice: Optional[Dict[str, Any]] = None


class SessionStatusResponse(BaseModel):
    """Response with session status"""
    session_id: str
    status: str
    current_round: int
    total_rounds: int
    created_at: str
    updated_at: Optional[str] = None
    completed_at: Optional[str] = None


class InterviewReportResponse(BaseModel):
    """Complete interview report"""
    session_id: str
    resume_analysis: Dict[str, Any]
    interview_history: List[Dict[str, Any]]
    evaluation_results: List[Dict[str, Any]]
    career_advice: Dict[str, Any]
    completed_at: str
    total_rounds: int


# API Routes
@router.post("/start", response_model=StartInterviewResponse, status_code=status.HTTP_201_CREATED)
async def start_interview(request: StartInterviewRequest):
    """
    Start a new interview session

    This endpoint:
    1. Creates a new session
    2. Runs resume analysis (Alice)
    3. Generates first question (Bob)
    4. Returns session info and first question
    """
    try:
        service = get_interview_service()

        logger.info(f"Starting interview for position: {request.target_position}")

        result = await service.start_interview(
            resume_text=request.resume_text,
            target_position=request.target_position,
            user_id=request.user_id
        )

        logger.info(f"Interview started successfully: {result['session_id']}")

        return StartInterviewResponse(**result)

    except ValueError as e:
        logger.error(f"Validation error starting interview: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Error starting interview: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to start interview: {str(e)}"
        )


@router.post("/answer", response_model=SubmitAnswerResponse)
async def submit_answer(request: SubmitAnswerRequest):
    """
    Submit answer for current round

    This endpoint:
    1. Evaluates the answer (Carol)
    2. Generates next question if not complete (Bob)
    3. Generates career advice if complete (David)
    4. Returns evaluation and next steps
    """
    try:
        service = get_interview_service()

        logger.info(f"Submitting answer for session {request.session_id}, round {request.round_number}")

        result = await service.submit_answer(
            session_id=request.session_id,
            round_number=request.round_number,
            answer=request.answer
        )

        logger.info(f"Answer submitted successfully for session {request.session_id}")

        return SubmitAnswerResponse(**result)

    except ValueError as e:
        logger.error(f"Validation error submitting answer: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Error submitting answer: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to submit answer: {str(e)}"
        )


@router.get("/session/{session_id}/status", response_model=SessionStatusResponse)
async def get_session_status(session_id: str):
    """Get current session status"""
    try:
        service = get_interview_service()

        status = await service.get_session_status(session_id)
        if status is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Session not found"
            )

        return SessionStatusResponse(**status)

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting session status: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get session status: {str(e)}"
        )


@router.get("/session/{session_id}/report", response_model=InterviewReportResponse)
async def get_interview_report(session_id: str):
    """Get complete interview report (only for completed sessions)"""
    try:
        service = get_interview_service()

        report = await service.get_interview_report(session_id)
        if report is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Session not found"
            )

        return InterviewReportResponse(**report)

    except ValueError as e:
        if "not completed" in str(e):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Interview not completed yet"
            )
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting interview report: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get interview report: {str(e)}"
        )


@router.delete("/session/{session_id}")
async def delete_session(session_id: str):
    """Delete a session (for cleanup/testing)"""
    try:
        from services.session_manager import get_session_manager
        session_manager = get_session_manager()

        success = await session_manager.delete_session(session_id)
        if not success:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Session not found"
            )

        logger.info(f"Session {session_id} deleted successfully")

        return {"message": "Session deleted successfully"}

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting session: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete session: {str(e)}"
        )


@router.get("/sessions")
async def list_sessions():
    """List all sessions (for admin/debug purposes)"""
    try:
        from services.session_manager import get_session_manager
        session_manager = get_session_manager()

        sessions = await session_manager.get_all_sessions()
        stats = await session_manager.get_session_count()

        return {
            "sessions": [
                {
                    "session_id": session.session_id,
                    "status": session.status,
                    "current_round": session.current_round,
                    "total_rounds": session.total_rounds,
                    "created_at": session.created_at.isoformat(),
                    "target_position": session.target_position
                }
                for session in sessions
            ],
            "statistics": stats
        }

    except Exception as e:
        logger.error(f"Error listing sessions: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to list sessions: {str(e)}"
        )


# Health check for interview service
@router.get("/health")
async def interview_health():
    """Health check for interview service"""
    try:
        service = get_interview_service()
        # Test if service is working by checking if LLM is accessible
        return {
            "status": "healthy",
            "service": "Interview Service",
            "llm_provider": "OpenRouter",
            "model": settings.metagpt_model_name
        }
    except Exception as e:
        logger.error(f"Interview service health check failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Interview service unavailable: {str(e)}"
        )