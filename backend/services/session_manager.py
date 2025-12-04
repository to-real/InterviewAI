"""
Session Manager for InterviewAI
Manages interview sessions in memory (MVP version)
"""
import asyncio
from datetime import datetime, timedelta
from typing import Dict, Optional, List
from uuid import uuid4
from pydantic import BaseModel
import json


class InterviewRound(BaseModel):
    """Single interview round data"""
    round_number: int
    question: str
    question_category: str  # opening, project, technical, scenario
    answer: Optional[str] = None
    evaluation: Optional[Dict] = None
    timestamp: datetime


class SessionData(BaseModel):
    """Complete interview session data"""
    session_id: str
    resume_text: str
    target_position: str = "ai_pm_junior"

    # Status and progress
    status: str = "initializing"  # initializing, in_progress, completed, error
    current_round: int = 0
    total_rounds: int = 10

    # Agent results
    resume_analysis: Optional[Dict] = None
    interview_history: List[InterviewRound] = []
    evaluation_results: List[Dict] = []
    career_advice: Optional[Dict] = None

    # Timestamps
    created_at: datetime
    updated_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None

    # Session metadata
    user_id: Optional[str] = None
    metadata: Dict = {}

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class SessionManager:
    """
    Session Manager for InterviewAI
    Handles session lifecycle and data persistence (MVP: in-memory)
    """

    def __init__(self, session_timeout_hours: int = 24):
        self._sessions: Dict[str, SessionData] = {}
        self._lock = asyncio.Lock()
        self.session_timeout_hours = session_timeout_hours

        # Start background cleanup task
        asyncio.create_task(self._cleanup_expired_sessions())

    async def create_session(
        self,
        resume_text: str,
        target_position: str = "ai_pm_junior",
        user_id: Optional[str] = None,
        **metadata
    ) -> str:
        """
        Create a new interview session

        Args:
            resume_text: The candidate's resume text
            target_position: Target position for interview
            user_id: Optional user identifier
            **metadata: Additional session metadata

        Returns:
            Session ID
        """
        session_id = str(uuid4())

        session = SessionData(
            session_id=session_id,
            resume_text=resume_text,
            target_position=target_position,
            user_id=user_id,
            created_at=datetime.now(),
            metadata=metadata
        )

        async with self._lock:
            self._sessions[session_id] = session

        return session_id

    async def get_session(self, session_id: str) -> Optional[SessionData]:
        """Get session by ID"""
        async with self._lock:
            return self._sessions.get(session_id)

    async def update_session(
        self,
        session_id: str,
        **kwargs
    ) -> bool:
        """
        Update session data

        Args:
            session_id: Session identifier
            **kwargs: Fields to update

        Returns:
            True if updated successfully, False if session not found
        """
        async with self._lock:
            if session_id not in self._sessions:
                return False

            session = self._sessions[session_id]

            # Update fields
            for key, value in kwargs.items():
                if hasattr(session, key):
                    setattr(session, key, value)

            session.updated_at = datetime.now()
            return True

    async def add_interview_round(
        self,
        session_id: str,
        round_number: int,
        question: str,
        question_category: str = "technical"
    ) -> bool:
        """
        Add a new interview round

        Args:
            session_id: Session identifier
            round_number: Round number
            question: Question text
            question_category: Type of question

        Returns:
            True if added successfully
        """
        async with self._lock:
            if session_id not in self._sessions:
                return False

            session = self._sessions[session_id]

            interview_round = InterviewRound(
                round_number=round_number,
                question=question,
                question_category=question_category,
                timestamp=datetime.now()
            )

            session.interview_history.append(interview_round)
            session.current_round = round_number
            session.updated_at = datetime.now()

            return True

    async def submit_answer(
        self,
        session_id: str,
        round_number: int,
        answer: str,
        evaluation: Optional[Dict] = None
    ) -> bool:
        """
        Submit answer for an interview round

        Args:
            session_id: Session identifier
            round_number: Round number
            answer: Answer text
            evaluation: Optional evaluation data

        Returns:
            True if submitted successfully
        """
        async with self._lock:
            if session_id not in self._sessions:
                return False

            session = self._sessions[session_id]

            # Find the correct round
            for round_data in session.interview_history:
                if round_data.round_number == round_number:
                    round_data.answer = answer
                    round_data.evaluation = evaluation
                    round_data.timestamp = datetime.now()

                    if evaluation:
                        session.evaluation_results.append(evaluation)

                    session.updated_at = datetime.now()
                    return True

            return False

    async def complete_session(
        self,
        session_id: str,
        career_advice: Optional[Dict] = None
    ) -> bool:
        """
        Mark session as completed

        Args:
            session_id: Session identifier
            career_advice: Optional career advice data

        Returns:
            True if completed successfully
        """
        return await self.update_session(
            session_id,
            status="completed",
            career_advice=career_advice,
            completed_at=datetime.now()
        )

    async def delete_session(self, session_id: str) -> bool:
        """Delete a session"""
        async with self._lock:
            if session_id in self._sessions:
                del self._sessions[session_id]
                return True
            return False

    async def get_all_sessions(self) -> List[SessionData]:
        """Get all sessions (for admin/debug purposes)"""
        async with self._lock:
            return list(self._sessions.values())

    async def get_active_sessions(self) -> List[SessionData]:
        """Get all active (non-completed) sessions"""
        async with self._lock:
            return [
                session for session in self._sessions.values()
                if session.status in ["initializing", "in_progress"]
            ]

    async def get_session_count(self) -> Dict[str, int]:
        """Get session statistics"""
        async with self._lock:
            total = len(self._sessions)
            active = len([
                s for s in self._sessions.values()
                if s.status in ["initializing", "in_progress"]
            ])
            completed = len([
                s for s in self._sessions.values()
                if s.status == "completed"
            ])

            return {
                "total": total,
                "active": active,
                "completed": completed
            }

    async def _cleanup_expired_sessions(self):
        """Background task to clean up expired sessions"""
        while True:
            try:
                await asyncio.sleep(3600)  # Check every hour

                now = datetime.now()
                expired_threshold = now - timedelta(hours=self.session_timeout_hours)

                async with self._lock:
                    expired_ids = [
                        session_id for session_id, session in self._sessions.items()
                        if session.created_at < expired_threshold and session.status != "completed"
                    ]

                    for session_id in expired_ids:
                        del self._sessions[session_id]

                    if expired_ids:
                        print(f"Cleaned up {len(expired_ids)} expired sessions")

            except Exception as e:
                print(f"Error in session cleanup: {e}")
                await asyncio.sleep(300)  # Wait 5 minutes on error


# Singleton instance for the application
_session_manager: Optional[SessionManager] = None


def get_session_manager() -> SessionManager:
    """Get the global session manager instance"""
    global _session_manager
    if _session_manager is None:
        _session_manager = SessionManager()
    return _session_manager


# Test function
async def test_session_manager():
    """Test the session manager functionality"""
    print("Testing Session Manager...")

    sm = SessionManager()

    # Test session creation
    session_id = await sm.create_session(
        resume_text="Test resume content",
        target_position="ai_pm_junior"
    )
    print(f"Created session: {session_id}")

    # Test session retrieval
    session = await sm.get_session(session_id)
    print(f"Retrieved session status: {session.status if session else 'Not found'}")

    # Test adding interview round
    await sm.add_interview_round(
        session_id=session_id,
        round_number=1,
        question="Tell me about your experience with AI projects",
        question_category="opening"
    )
    print("Added interview round")

    # Test submitting answer
    await sm.submit_answer(
        session_id=session_id,
        round_number=1,
        answer="I have worked on several AI projects including...",
        evaluation={"score": 8.5, "feedback": "Good answer"}
    )
    print("Submitted answer")

    # Test session completion
    await sm.complete_session(
        session_id=session_id,
        career_advice={"advice": "Focus on technical depth"}
    )
    print("Completed session")

    # Test statistics
    stats = await sm.get_session_count()
    print(f"Session stats: {stats}")

    print("Session Manager test complete!")
    return True


if __name__ == "__main__":
    asyncio.run(test_session_manager())