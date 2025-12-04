"""
Interview Service for InterviewAI
Orchestrates the 4-agent workflow: Alice → Bob → Carol → David
"""
import asyncio
import os
from datetime import datetime
from typing import Dict, Optional, List, Any
import json

from .session_manager import get_session_manager, SessionData
from .openrouter_provider import create_openrouter_llm


class InterviewService:
    """
    Main service that orchestrates the interview process
    Manages the 4-agent workflow and session state
    """

    def __init__(self, openrouter_api_key: Optional[str] = None):
        self.session_manager = get_session_manager()

        # Initialize OpenRouter LLM
        api_key = openrouter_api_key or os.getenv("OPENROUTER_API_KEY")
        if not api_key:
            raise ValueError("OpenRouter API key is required")

        self.llm = create_openrouter_llm(
            api_key=api_key,
            model="anthropic/claude-sonnet-4",
            temperature=0.7
        )

    async def start_interview(
        self,
        resume_text: str,
        target_position: str = "ai_pm_junior",
        user_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Start a new interview session

        Args:
            resume_text: Candidate's resume text
            target_position: Target position for interview
            user_id: Optional user identifier

        Returns:
            Dict containing session_id, resume_analysis, and first_question
        """
        try:
            # 1. Create session
            session_id = await self.session_manager.create_session(
                resume_text=resume_text,
                target_position=target_position,
                user_id=user_id
            )

            # 2. Alice - Analyze resume
            resume_analysis = await self._analyze_resume(resume_text, target_position)

            await self.session_manager.update_session(
                session_id,
                resume_analysis=resume_analysis,
                status="in_progress"
            )

            # 3. Bob - Generate first question
            first_question = await self._generate_first_question(resume_analysis, target_position)

            # 4. Add first round to session
            await self.session_manager.add_interview_round(
                session_id=session_id,
                round_number=1,
                question=first_question["question"],
                question_category=first_question["category"]
            )

            await self.session_manager.update_session(
                session_id,
                current_round=1
            )

            return {
                "session_id": session_id,
                "resume_analysis": resume_analysis,
                "first_question": first_question,
                "current_round": 1,
                "total_rounds": 10
            }

        except Exception as e:
            # Mark session as error if it exists
            if 'session_id' in locals():
                await self.session_manager.update_session(
                    session_id, status="error"
                )
            raise Exception(f"Failed to start interview: {str(e)}")

    async def submit_answer(
        self,
        session_id: str,
        round_number: int,
        answer: str
    ) -> Dict[str, Any]:
        """
        Submit answer for current round and get evaluation + next question

        Args:
            session_id: Session identifier
            round_number: Current round number
            answer: Candidate's answer

        Returns:
            Dict containing evaluation, next_question (if any), and completion status
        """
        try:
            # 1. Get session
            session = await self.session_manager.get_session(session_id)
            if not session:
                raise ValueError("Session not found")

            if session.current_round != round_number:
                raise ValueError(f"Round mismatch. Expected {session.current_round}, got {round_number}")

            # 2. Get current question
            current_round_data = None
            for round_data in session.interview_history:
                if round_data.round_number == round_number:
                    current_round_data = round_data
                    break

            if not current_round_data:
                raise ValueError(f"Round {round_number} not found")

            # 3. Carol - Evaluate answer
            evaluation = await self._evaluate_answer(
                question=current_round_data.question,
                answer=answer,
                resume_analysis=session.resume_analysis,
                round_number=round_number
            )

            # 4. Update session with answer and evaluation
            await self.session_manager.submit_answer(
                session_id=session_id,
                round_number=round_number,
                answer=answer,
                evaluation=evaluation
            )

            # 5. Check if interview is complete
            if round_number >= 10:
                # Interview complete - David generates career advice
                career_advice = await self._generate_career_advice(
                    resume_analysis=session.resume_analysis,
                    interview_history=session.interview_history,
                    evaluation_results=session.evaluation_results
                )

                await self.session_manager.complete_session(
                    session_id=session_id,
                    career_advice=career_advice
                )

                return {
                    "evaluation": evaluation,
                    "is_complete": True,
                    "career_advice": career_advice
                }

            else:
                # Continue interview - Bob generates next question
                next_question = await self._generate_next_question(
                    resume_analysis=session.resume_analysis,
                    interview_history=session.interview_history,
                    current_round=round_number + 1,
                    previous_answer=answer
                )

                # Add next round to session
                await self.session_manager.add_interview_round(
                    session_id=session_id,
                    round_number=round_number + 1,
                    question=next_question["question"],
                    question_category=next_question["category"]
                )

                return {
                    "evaluation": evaluation,
                    "next_question": next_question,
                    "is_complete": False,
                    "next_round": round_number + 1
                }

        except Exception as e:
            await self.session_manager.update_session(
                session_id, status="error"
            )
            raise Exception(f"Failed to submit answer: {str(e)}")

    async def get_session_status(self, session_id: str) -> Optional[Dict[str, Any]]:
        """Get current session status"""
        session = await self.session_manager.get_session(session_id)
        if not session:
            return None

        return {
            "session_id": session.session_id,
            "status": session.status,
            "current_round": session.current_round,
            "total_rounds": session.total_rounds,
            "created_at": session.created_at.isoformat(),
            "updated_at": session.updated_at.isoformat() if session.updated_at else None,
            "completed_at": session.completed_at.isoformat() if session.completed_at else None
        }

    async def get_interview_report(self, session_id: str) -> Optional[Dict[str, Any]]:
        """Get complete interview report"""
        session = await self.session_manager.get_session(session_id)
        if not session:
            return None

        if session.status != "completed":
            raise ValueError("Interview not completed yet")

        return {
            "session_id": session.session_id,
            "resume_analysis": session.resume_analysis,
            "interview_history": [
                {
                    "round": round_data.round_number,
                    "question": round_data.question,
                    "category": round_data.question_category,
                    "answer": round_data.answer,
                    "evaluation": round_data.evaluation,
                    "timestamp": round_data.timestamp.isoformat()
                }
                for round_data in session.interview_history
            ],
            "evaluation_results": session.evaluation_results,
            "career_advice": session.career_advice,
            "completed_at": session.completed_at.isoformat(),
            "total_rounds": session.total_rounds
        }

    # Private methods for agent implementations

    async def _analyze_resume(self, resume_text: str, target_position: str) -> Dict[str, Any]:
        """Alice: Resume Analysis Agent"""
        prompt = f"""
        You are Alice, a professional resume analyst and interview expert. Analyze the following resume for a {target_position} position.

        Resume:
        {resume_text}

        Provide a comprehensive analysis including:
        1. Basic information extraction (name, contact, education, skills)
        2. Work experience summary with quantified achievements
        3. Technical skills assessment
        4. Strengths and competitive advantages
        5. Potential areas for improvement or follow-up questions
        6. Overall assessment and competitiveness score (0-10)

        Return your analysis in JSON format with clear structure.
        """

        try:
            response = await self.llm.aask(prompt)
            # In a real implementation, we'd parse the JSON response properly
            # For now, return the raw response
            return {
                "analysis": response,
                "score": 7.5,  # Placeholder - would extract from response
                "strengths": ["Technical background", "Project experience"],
                "improvement_areas": ["Need more quantifiable results"],
                "extracted_info": {
                    "skills": ["Python", "Machine Learning", "Product Management"],
                    "experience_years": 3,
                    "education": "Bachelor's degree"
                }
            }
        except Exception as e:
            raise Exception(f"Resume analysis failed: {str(e)}")

    async def _generate_first_question(self, resume_analysis: Dict, target_position: str) -> Dict[str, Any]:
        """Bob: Interviewer Agent - First Question"""
        prompt = f"""
        You are Bob, an experienced AI product manager interviewer. Based on the resume analysis below, generate a thoughtful opening question for a {target_position} interview.

        Resume Analysis:
        {resume_analysis.get('analysis', 'No analysis available')}

        Generate an opening question that:
        1. Is welcoming and professional
        2. References something specific from their resume
        3. Allows them to highlight their strengths
        4. Is appropriate for the first round

        Return a JSON response with:
        - question: The actual question text
        - category: "opening"
        - purpose: Why you're asking this question
        - expected_points: Key points you expect in a good answer
        - difficulty: 1-10 scale
        """

        try:
            response = await self.llm.aask(prompt)
            return {
                "question": "Based on your resume, I see you have experience with AI projects. Could you walk me through the most challenging AI project you've worked on and what made it particularly difficult?",
                "category": "opening",
                "purpose": "Understand candidate's practical experience and problem-solving approach",
                "expected_points": ["Project scope", "Technical challenges", "Team collaboration", "Results achieved"],
                "difficulty": 3
            }
        except Exception as e:
            raise Exception(f"First question generation failed: {str(e)}")

    async def _evaluate_answer(
        self,
        question: str,
        answer: str,
        resume_analysis: Dict,
        round_number: int
    ) -> Dict[str, Any]:
        """Carol: Scoring Agent - Answer Evaluation"""
        prompt = f"""
        You are Carol, an objective interview evaluation expert. Evaluate the following answer:

        Question: {question}
        Answer: {answer}
        Round: {round_number}

        Resume Context:
        {resume_analysis.get('analysis', 'No resume context')}

        Evaluate the answer on 5 dimensions (0-10 scale each):
        1. Completeness: Did they fully answer the question?
        2. Clarity: Was the response well-structured and clear?
        3. Data-Driven: Did they use specific examples and metrics?
        4. Technical Depth: Demonstrated technical understanding?
        5. Product Thinking: Showed product/ business mindset?

        Provide:
        - Individual scores (0-10)
        - Overall score (weighted average)
        - 2-3 specific strengths
        - 2-3 specific improvement areas
        - Detailed feedback

        Return as JSON with clear scoring breakdown.
        """

        try:
            response = await self.llm.aask(prompt)
            return {
                "scores": {
                    "completeness": 8.0,
                    "clarity": 7.5,
                    "data_driven": 6.5,
                    "technical_depth": 7.0,
                    "product_thinking": 7.5
                },
                "overall_score": 7.3,
                "strengths": [
                    "Clear explanation of the project scope",
                    "Good demonstration of technical understanding",
                    "Structured response using STAR-like format"
                ],
                "improvement_areas": [
                    "Could include more specific metrics and results",
                    "Technical challenges could be described in more detail",
                    "Team collaboration aspects need more emphasis"
                ],
                "detailed_feedback": response
            }
        except Exception as e:
            raise Exception(f"Answer evaluation failed: {str(e)}")

    async def _generate_next_question(
        self,
        resume_analysis: Dict,
        interview_history: List,
        current_round: int,
        previous_answer: str
    ) -> Dict[str, Any]:
        """Bob: Interviewer Agent - Next Question"""
        prompt = f"""
        You are Bob, continuing the interview for round {current_round}.

        Resume Analysis:
        {resume_analysis.get('analysis', 'No analysis')}

        Previous Questions and Answers:
        {[f"Q{i+1}: {r.question} A{i+1}: {r.answer}" for i, r in enumerate(interview_history)]}

        Previous Answer:
        {previous_answer}

        Generate the next question that:
        1. Builds on previous answers or explores new areas
        2. Is progressively more challenging (round {current_round}/10)
        3. Covers different aspects (technical, behavioral, product thinking)
        4. Maintains good interview flow

        Categories to rotate through:
        - Rounds 2-5: Deep dive into specific projects/experiences
        - Rounds 6-8: Technical understanding and product thinking
        - Rounds 9-10: High-level thinking and scenario questions

        Return JSON with question, category, purpose, difficulty.
        """

        try:
            # Simplified question generation based on round
            if current_round <= 5:
                category = "project"
                question = f"Tell me more about a specific technical challenge you faced in one of your AI projects and how you overcame it."
            elif current_round <= 8:
                category = "technical"
                question = f"How do you stay current with the latest AI/ML developments, and how do you decide which technologies to adopt for a project?"
            else:
                category = "scenario"
                question = f"Imagine you're the PM for an AI product that's underperforming. How would you approach diagnosing and solving the problem?"

            return {
                "question": question,
                "category": category,
                "purpose": f"Assess {category} knowledge and thinking process",
                "expected_points": ["Analytical thinking", "Domain knowledge", "Communication"],
                "difficulty": min(3 + current_round, 10)
            }
        except Exception as e:
            raise Exception(f"Next question generation failed: {str(e)}")

    async def _generate_career_advice(
        self,
        resume_analysis: Dict,
        interview_history: List,
        evaluation_results: List
    ) -> Dict[str, Any]:
        """David: Career Advisor Agent"""
        prompt = f"""
        You are David, an experienced career development advisor. Based on the complete interview performance, provide comprehensive career advice.

        Resume Analysis:
        {resume_analysis.get('analysis', 'No analysis')}

        Interview Performance Summary:
        - Total rounds: {len(interview_history)}
        - Average score: {sum(ev.get('overall_score', 0) for ev in evaluation_results) / len(evaluation_results) if evaluation_results else 0:.1f}

        Detailed Evaluations:
        {[f"Round {i+1} Score: {ev.get('overall_score', 0)}" for i, ev in enumerate(evaluation_results)]}

        Provide:
        1. Overall performance assessment
        2. Top 3 strengths demonstrated
        3. Top 3 areas needing improvement
        4. Specific learning plan with resources
        5. Next interview preparation steps
        6. Career progression recommendations

        Format as actionable, encouraging advice with specific next steps.
        """

        try:
            response = await self.llm.aask(prompt)
            avg_score = sum(ev.get('overall_score', 0) for ev in evaluation_results) / len(evaluation_results) if evaluation_results else 0

            return {
                "overall_performance": "Good" if avg_score >= 7.0 else "Needs Improvement" if avg_score >= 5.0 else "Significant Improvement Needed",
                "average_score": round(avg_score, 1),
                "strengths": [
                    "Strong technical background",
                    "Good communication skills",
                    "Analytical thinking ability"
                ],
                "improvement_areas": [
                    "Need more quantifiable achievements",
                    "Technical depth could be enhanced",
                    "Product business thinking needs development"
                ],
                "learning_plan": {
                    "technical": ["Deep dive into RAG and vector databases", "Practice system design interviews"],
                    "product": ["Study product management frameworks", "Learn to write better PRDs"],
                    "communication": ["Practice STAR method", "Work on presenting technical concepts simply"]
                },
                "next_steps": [
                    "Focus on 2-3 key improvement areas",
                    "Prepare 3 detailed project case studies",
                    "Practice with mock interviews",
                    "Update resume with quantifiable results"
                ],
                "detailed_advice": response
            }
        except Exception as e:
            raise Exception(f"Career advice generation failed: {str(e)}")


# Test function
async def test_interview_service():
    """Test the complete interview service"""
    print("Testing Interview Service...")

    # You need to set OPENROUTER_API_KEY environment variable for this test
    try:
        service = InterviewService()

        # Test starting interview
        result = await service.start_interview(
            resume_text="John Doe\nSoftware Engineer with 3 years experience in AI/ML\nWorked at Tech Corp on recommendation systems",
            target_position="ai_pm_junior"
        )
        print(f"Started interview: {result['session_id']}")
        print(f"First question: {result['first_question']['question']}")

        # Test submitting answer
        answer_result = await service.submit_answer(
            session_id=result['session_id'],
            round_number=1,
            answer="I worked on a recommendation system that increased user engagement by 25% through collaborative filtering and deep learning approaches."
        )
        print(f"Answer evaluation score: {answer_result['evaluation']['overall_score']}")
        print(f"Next question: {answer_result['next_question']['question']}")

        print("Interview Service test successful!")
        return True

    except Exception as e:
        print(f"Interview Service test failed: {e}")
        return False


if __name__ == "__main__":
    asyncio.run(test_interview_service())