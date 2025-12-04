"""
InterviewAI Interview Data Models
Pydantic models for interview session management and conversation.
"""

from pydantic import BaseModel, Field
from typing import List, Dict, Optional, Any
from datetime import datetime
from enum import Enum

from .resume import ResumeAnalysis


class QuestionType(str, Enum):
    """Types of interview questions."""
    OPENING = "opening"                    # Opening questions
    PROJECT_DEEP_DIVE = "project"         # Project deep dive
    TECHNICAL_UNDERSTANDING = "technical" # Technical understanding
    PRODUCT_THINKING = "product"          # Product thinking
    SITUATIONAL = "situational"           # Situational questions
    BEHAVIORAL = "behavioral"             # Behavioral questions
    CLOSING = "closing"                   # Closing questions


class InterviewPhase(str, Enum):
    """Interview phases."""
    WELCOME = "welcome"                   # Welcome and introduction
    RESUME_REVIEW = "resume_review"       # Resume review phase
    TECHNICAL_ASSESSMENT = "technical"    # Technical assessment
    PRODUCT_SCENARIOS = "product"         # Product scenarios
    CLOSING = "closing"                   # Closing phase
    COMPLETED = "completed"               # Interview completed


class DifficultyLevel(str, Enum):
    """Question difficulty levels."""
    EASY = "easy"
    MEDIUM = "medium"
    HARD = "hard"
    EXPERT = "expert"


class InterviewQuestion(BaseModel):
    """Individual interview question."""
    question_id: str = Field(..., description="Unique question identifier")
    question: str = Field(..., description="Question text")
    question_type: QuestionType = Field(..., description="Type of question")

    # Question metadata
    category: str = Field(..., description="Question category")
    why_ask: str = Field(..., description="Why this question is being asked")
    expected_points: List[str] = Field(default_factory=list, description="Expected key points in answer")

    # Difficulty and targeting
    difficulty_level: DifficultyLevel = Field(DifficultyLevel.MEDIUM, description="Question difficulty")
    target_skills: List[str] = Field(default_factory=list, description="Skills this question targets")

    # Personalization
    resume_reference: Optional[str] = Field(None, description="Reference to resume content")
    follow_up_to: Optional[str] = Field(None, description="If this is a follow-up, reference to previous question")

    # Timing
    estimated_time_minutes: int = Field(5, description="Estimated time to answer (minutes)")
    max_time_minutes: int = Field(10, description="Maximum time allowed (minutes)")

    # Question generation metadata
    generation_timestamp: datetime = Field(default_factory=datetime.now)
    llm_model_used: Optional[str] = Field(None, description="LLM model used to generate this question")


class UserAnswer(BaseModel):
    """User's answer to an interview question."""
    answer_text: str = Field(..., min_length=10, description="User's answer text")
    answer_timestamp: datetime = Field(default_factory=datetime.now)
    time_spent_seconds: int = Field(..., description="Time spent answering (seconds)")

    # Answer characteristics
    word_count: int = Field(..., description="Word count of the answer")
    structured_response: bool = Field(False, description="Whether response appears structured (STAR, etc.)")
    contains_data: bool = Field(False, description="Whether answer contains quantifiable data")
    contains_technical_details: bool = Field(False, description="Whether answer contains technical details")

    # User confidence (if provided)
    confidence_level: Optional[int] = Field(None, ge=1, le=10, description="User's confidence in answer")


class ConversationRound(BaseModel):
    """Single round of interview conversation."""
    round_number: int = Field(..., ge=1, le=10, description="Round number (1-10)")
    session_id: str = Field(..., description="Interview session ID")
    phase: InterviewPhase = Field(..., description="Interview phase")

    # Question and answer
    question: InterviewQuestion = Field(..., description="Interview question asked")
    user_answer: Optional[UserAnswer] = Field(None, description="User's answer")

    # Timing
    start_time: datetime = Field(default_factory=datetime.now)
    end_time: Optional[datetime] = Field(None, description="When the round ended")

    # Follow-up information
    follow_up_count: int = Field(0, description="Number of follow-up questions asked")
    is_follow_up: bool = Field(False, description="Whether this is a follow-up question")

    # System evaluation (filled by Scoring Agent)
    evaluation_completed: bool = Field(False, description="Whether evaluation is completed")
    evaluation_summary: Optional[str] = Field(None, description="Brief evaluation summary")

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class InterviewState(BaseModel):
    """Complete interview session state."""
    # Session identification
    session_id: str = Field(..., description="Unique session identifier")
    created_at: datetime = Field(default_factory=datetime.now)
    last_updated: datetime = Field(default_factory=datetime.now)

    # Interview configuration
    target_role: str = Field(..., description="Target role for interview")
    max_rounds: int = Field(10, description="Maximum number of rounds")
    current_round: int = Field(1, description="Current round number")
    total_duration_minutes: int = Field(60, description="Total interview duration in minutes")

    # Resume context
    resume_analysis: ResumeAnalysis = Field(..., description="Resume analysis results")

    # Interview progress
    current_phase: InterviewPhase = Field(InterviewPhase.WELCOME, description="Current interview phase")
    is_completed: bool = Field(False, description="Whether interview is completed")
    completion_reason: Optional[str] = Field(None, description="Reason for completion")

    # Conversation history
    conversation_history: List[ConversationRound] = Field(default_factory=list, description="Complete conversation history")

    # Interview strategy and adaptation
    difficulty_progression: List[float] = Field(default_factory=list, description="Difficulty progression by round")
    focus_areas: List[str] = Field(default_factory=list, description="Current focus areas")
    user_strengths: List[str] = Field(default_factory=list, description="Identified user strengths")
    user_weaknesses: List[str] = Field(default_factory=list, description="Identified user weaknesses")

    # Performance metrics
    average_response_time: float = Field(0.0, description="Average response time in seconds")
    total_words_spoken: int = Field(0, description="Total words spoken by user")
    engagement_score: float = Field(0.0, ge=0, le=10, description="User engagement score")

    # System metrics
    questions_generated: int = Field(0, description="Total questions generated")
    evaluations_completed: int = Field(0, description="Total evaluations completed")
    api_calls_made: int = Field(0, description="Total API calls made")

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class InterviewRequest(BaseModel):
    """Request to start or continue an interview."""
    session_id: Optional[str] = Field(None, description="Existing session ID (for continuing)")
    resume_text: str = Field(..., min_length=100, description="Resume text content")
    target_role: str = Field(..., description="Target role for interview")
    interview_duration_minutes: int = Field(60, description="Desired interview duration")
    focus_areas: List[str] = Field(default_factory=list, description="Specific areas to focus on")


class InterviewResponse(BaseModel):
    """Response from interview operations."""
    success: bool = Field(..., description="Whether operation was successful")
    session_id: str = Field(..., description="Interview session ID")
    message: str = Field(..., description="Status message")

    # For question responses
    question: Optional[InterviewQuestion] = Field(None, description="Generated question")
    round_number: Optional[int] = Field(None, description="Current round number")

    # For state responses
    interview_state: Optional[InterviewState] = Field(None, description="Current interview state")

    # Processing metrics
    processing_time: float = Field(..., description="Processing time in seconds")
    cost_used: float = Field(..., description="API cost used")


class InterviewSummary(BaseModel):
    """Summary of completed interview."""
    session_id: str = Field(..., description="Interview session ID")
    completion_time: datetime = Field(default_factory=datetime.now)
    total_duration_minutes: float = Field(..., description="Total interview duration")

    # Session statistics
    total_rounds: int = Field(..., description="Total rounds completed")
    questions_asked: int = Field(..., description="Total questions asked")
    user_responses: int = Field(..., description="Total user responses")

    # Performance overview
    overall_performance_score: float = Field(..., ge=0, le=10, description="Overall performance score")
    key_strengths: List[str] = Field(default_factory=list, description="Identified key strengths")
    improvement_areas: List[str] = Field(default_factory=list, description="Areas for improvement")

    # Question type performance
    performance_by_type: Dict[str, float] = Field(default_factory=dict, description="Performance by question type")

    # Engagement metrics
    average_response_time: float = Field(..., description="Average response time")
    engagement_level: str = Field(..., description="Engagement level (high/medium/low)")

    # Next steps
    recommendations: List[str] = Field(default_factory=list, description="Recommendations for improvement")
    next_interview_prep: List[str] = Field(default_factory=list, description="Next interview preparation steps")


# Utility functions for interview models
class InterviewModelUtils:
    """Utility functions for interview models."""

    @staticmethod
    def calculate_engagement_score(
        response_times: List[float],
        answer_lengths: List[int],
        participation_rate: float
    ) -> float:
        """Calculate user engagement score."""
        # Normalize response times (lower is better, but not too low)
        avg_response_time = sum(response_times) / len(response_times) if response_times else 0
        response_score = max(0, 10 - (avg_response_time / 60))  # 60 seconds = 0 score

        # Normalize answer lengths
        avg_length = sum(answer_lengths) / len(answer_lengths) if answer_lengths else 0
        length_score = min(10, avg_length / 50)  # 50 words = full score

        # Combine scores
        engagement_score = (response_score * 0.4 + length_score * 0.3 + participation_rate * 10 * 0.3)
        return round(engagement_score, 2)

    @staticmethod
    def determine_next_phase(current_phase: InterviewPhase, round_number: int) -> InterviewPhase:
        """Determine next interview phase based on current state."""
        phase_transitions = {
            1: InterviewPhase.WELCOME,
            2: InterviewPhase.RESUME_REVIEW,
            4: InterviewPhase.TECHNICAL_ASSESSMENT,
            7: InterviewPhase.PRODUCT_SCENARIOS,
            9: InterviewPhase.CLOSING,
            10: InterviewPhase.COMPLETED
        }

        for threshold, phase in sorted(phase_transitions.items(), reverse=True):
            if round_number >= threshold:
                return phase

        return current_phase

    @staticmethod
    def assess_difficulty_progression(
        performance_scores: List[float],
        current_difficulty: DifficultyLevel
    ) -> DifficultyLevel:
        """Assess whether to increase, maintain, or decrease difficulty."""
        if len(performance_scores) < 2:
            return current_difficulty

        recent_scores = performance_scores[-2:]
        avg_recent = sum(recent_scores) / len(recent_scores)

        difficulty_levels = [DifficultyLevel.EASY, DifficultyLevel.MEDIUM, DifficultyLevel.HARD, DifficultyLevel.EXPERT]
        current_index = difficulty_levels.index(current_difficulty)

        if avg_recent >= 8.0 and current_index < len(difficulty_levels) - 1:
            return difficulty_levels[current_index + 1]
        elif avg_recent <= 4.0 and current_index > 0:
            return difficulty_levels[current_index - 1]

        return current_difficulty