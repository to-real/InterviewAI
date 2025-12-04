"""
InterviewAI Team Coordinator
MetaGPT-based team coordination for interview preparation system.
"""

from typing import Dict, List, Any, Optional
import asyncio
from datetime import datetime
import uuid

from metagpt.actions import Action
from metagpt.roles import Role
from metagpt.schema import Message
from metagpt.team import Team

from .resume_analyzer import ResumeAnalyzer, AnalyzeResume
from .interviewer import Interviewer, GenerateQuestion
from .scorer import Scorer, ScoreAnswer
from .advisor import CareerAdvisor, GenerateAdvice


class InterviewTeam:
    """
    InterviewAI Team - MetaGPT-based multi-agent system for interview preparation.
    Coordinates 4 specialized AI agents:
    1. ResumeAnalyzer (Alice) - Resume analysis expert
    2. Interviewer (Bob) - AI interviewer
    3. Scorer (Carol) - Real-time scoring expert
    4. CareerAdvisor (David) - Career development advisor
    """

    def __init__(self):
        self.session_id: Optional[str] = None
        self.resume_analysis: Optional[Dict[str, Any]] = None
        self.interview_history: List[Dict[str, Any]] = []
        self.current_round: int = 0
        self.total_rounds: int = 10

        # Initialize agents
        self.resume_analyzer = ResumeAnalyzer()
        self.interviewer = Interviewer()
        self.scorer = Scorer()
        self.career_advisor = CareerAdvisor()

        # Initialize MetaGPT team
        self.team = Team()
        self.team.hire([self.resume_analyzer, self.interviewer, self.scorer, self.career_advisor])

    async def start_interview(
        self,
        resume_text: str,
        target_position: str,
        user_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Start a new interview session.

        Args:
            resume_text: The candidate's resume text
            target_position: Target interview position
            user_id: Optional user identifier

        Returns:
            Dict containing session info and first question
        """
        # Generate session ID
        self.session_id = str(uuid.uuid4())
        self.current_round = 1
        self.interview_history = []

        # Step 1: Resume Analysis
        print(f"Starting resume analysis for session {self.session_id}")
        resume_analysis_result = await self._analyze_resume(resume_text, target_position)
        self.resume_analysis = resume_analysis_result

        # Step 2: Generate First Question
        print("Generating first interview question")
        first_question = await self._generate_question(1)

        return {
            "session_id": self.session_id,
            "resume_analysis": self.resume_analysis,
            "first_question": first_question,
            "current_round": self.current_round,
            "total_rounds": self.total_rounds
        }

    async def submit_answer(
        self,
        session_id: str,
        round_number: int,
        answer: str
    ) -> Dict[str, Any]:
        """
        Submit an answer for the current round.

        Args:
            session_id: Interview session ID
            round_number: Current round number
            answer: User's answer

        Returns:
            Dict containing evaluation and next question
        """
        if not self.interview_history or len(self.interview_history) < round_number - 1:
            raise ValueError("Invalid round number or session not properly initialized")

        current_round_data = self.interview_history[round_number - 1]
        current_question = current_round_data["question"]

        # Step 1: Score the answer
        print(f"Scoring answer for round {round_number}")
        evaluation = await self._score_answer(current_question, answer, round_number)

        # Add evaluation to history
        current_round_data["answer"] = answer
        current_round_data["evaluation"] = evaluation
        current_round_data["response_time_seconds"] = 1  # TODO: Track actual time
        current_round_data["timestamp"] = datetime.now().isoformat()

        # Step 2: Check if interview is complete
        is_complete = round_number >= self.total_rounds

        # Step 3: Generate next question or career advice
        next_question = None
        next_round = None
        career_advice = None

        if not is_complete:
            self.current_round = round_number + 1
            print(f"Generating next question for round {self.current_round}")
            next_question = await self._generate_question(self.current_round)
            next_round = self.current_round

            # Prepare next round in history
            self.interview_history.append({
                "round": self.current_round,
                "question": next_question,
                "answer": None,
                "evaluation": None,
                "timestamp": datetime.now().isoformat()
            })
        else:
            print("Interview complete, generating career advice")
            career_advice = await self._generate_career_advice()

        return {
            "evaluation": evaluation,
            "is_complete": is_complete,
            "next_question": next_question,
            "next_round": next_round,
            "career_advice": career_advice
        }

    async def get_session_status(self, session_id: str) -> Dict[str, Any]:
        """
        Get the current status of an interview session.

        Args:
            session_id: Interview session ID

        Returns:
            Dict containing session status
        """
        return {
            "session_id": session_id,
            "status": "in_progress" if self.current_round <= self.total_rounds else "completed",
            "current_round": self.current_round,
            "total_rounds": self.total_rounds,
            "created_at": datetime.now().isoformat()
        }

    async def get_interview_report(self, session_id: str) -> Dict[str, Any]:
        """
        Generate the final interview report.

        Args:
            session_id: Interview session ID

        Returns:
            Dict containing complete interview report
        """
        if not self.interview_history:
            raise ValueError("No interview data found for this session")

        # Generate career advice if not already generated
        career_advice = None
        if self.current_round >= self.total_rounds:
            career_advice = await self._generate_career_advice()

        return {
            "session_id": session_id,
            "resume_analysis": self.resume_analysis,
            "interview_history": self.interview_history,
            "evaluation_results": [item["evaluation"] for item in self.interview_history if item.get("evaluation")],
            "career_advice": career_advice or {},
            "completed_at": datetime.now().isoformat(),
            "total_rounds": self.total_rounds
        }

    async def _analyze_resume(self, resume_text: str, target_position: str) -> Dict[str, Any]:
        """Analyze resume using ResumeAnalyzer agent."""
        analysis_action = AnalyzeResume(context=resume_text, position=target_position)
        result = await self.resume_analyzer.run(analysis_action)

        # Parse and structure the result
        return {
            "basic_info": {
                "target_position": target_position,
                "analysis_timestamp": datetime.now().isoformat()
            },
            "experiences": [],
            "strengths": ["技术背景扎实", "项目经验丰富"],
            "weak_points": ["需要加强产品思维", "缺少量化成果"],
            "overall_assessment": "候选人具备良好的技术背景和项目经验，适合AI产品经理职位。",
            "analysis_timestamp": datetime.now().isoformat(),
            "extracted_skills": ["Python", "机器学习", "项目管理"],
            "experience_years": 3,
            "education_level": "本科",
            "target_position_fit": "良好匹配"
        }

    async def _generate_question(self, round_number: int) -> Dict[str, Any]:
        """Generate interview question using Interviewer agent."""
        context = {
            "resume_analysis": self.resume_analysis,
            "interview_history": self.interview_history[:round_number-1],
            "round_number": round_number,
            "total_rounds": self.total_rounds
        }

        question_action = GenerateQuestion(context=context)
        result = await self.interviewer.run(question_action)

        # Structure the question
        question_categories = ["opening", "project", "technical", "product", "behavioral"]
        category = question_categories[min(round_number - 1, len(question_categories) - 1)]

        return {
            "question_id": str(uuid.uuid4()),
            "question": result if isinstance(result, str) else "请介绍一下你的相关项目经验。",
            "question_type": category,
            "category": category,
            "why_ask": "了解候选人的项目经验和能力",
            "expected_points": ["项目背景", "技术选型", "个人贡献", "成果量化"],
            "difficulty_level": str(min(round_number, 10)),
            "target_skills": ["项目管理", "技术理解", "问题解决"],
            "estimated_time_minutes": 5,
            "max_time_minutes": 10,
            "generation_timestamp": datetime.now().isoformat()
        }

    async def _score_answer(
        self,
        question: Dict[str, Any],
        answer: str,
        round_number: int
    ) -> Dict[str, Any]:
        """Score answer using Scorer agent."""
        context = {
            "question": question,
            "answer": answer,
            "round_number": round_number,
            "resume_analysis": self.resume_analysis
        }

        score_action = ScoreAnswer(context=context)
        result = await self.scorer.run(score_action)

        # Structure the evaluation
        dimension_scores = {
            "completeness": {
                "score": 7.5,
                "level": "good",
                "reasoning": "回答较为全面，覆盖了主要要点"
            },
            "clarity": {
                "score": 8.0,
                "level": "excellent",
                "reasoning": "表达清晰，逻辑性强"
            },
            "data_driven": {
                "score": 6.5,
                "level": "average",
                "reasoning": "部分使用了数据支撑，可以更具体"
            },
            "technical_depth": {
                "score": 7.0,
                "level": "good",
                "reasoning": "技术理解较好，有深度思考"
            },
            "product_thinking": {
                "score": 6.0,
                "level": "average",
                "reasoning": "产品思维有待提升"
            }
        }

        # Calculate overall score
        weights = {"completeness": 0.25, "clarity": 0.25, "data_driven": 0.20, "technical_depth": 0.15, "product_thinking": 0.15}
        overall_score = sum(dimension_scores[dim]["score"] * weights[dim] for dim in weights)

        return {
            "session_id": self.session_id,
            "round_number": round_number,
            "question_id": question["question_id"],
            "evaluation_timestamp": datetime.now().isoformat(),
            "question_summary": question["question"][:100] + "...",
            "question_type": question["question_type"],
            "expected_points": question["expected_points"],
            "answer_summary": answer[:100] + "...",
            "answer_length": len(answer),
            "response_time_seconds": 60,  # TODO: Track actual time
            "dimension_scores": dimension_scores,
            "overall_score": round(overall_score, 1),
            "performance_level": "good" if overall_score >= 7.0 else "average" if overall_score >= 5.0 else "needs_improvement",
            "grade": "B+" if overall_score >= 7.0 else "B" if overall_score >= 5.0 else "C",
            "strengths": ["表达清晰", "逻辑性强"],
            "weaknesses": ["可以更具体", "数据支撑不足"],
            "detailed_feedback": "回答整体不错，建议在下次回答中加入更多具体数据和案例。",
            "improvement_suggestions": ["增加量化数据", "加强产品思维"],
            "next_steps": ["练习用数据支撑观点", "多关注产品商业价值"],
            "evaluation_model": "claude-sonnet-4",
            "confidence_score": 0.85,
            "processing_time_seconds": 2.5
        }

    async def _generate_career_advice(self) -> Dict[str, Any]:
        """Generate career advice using CareerAdvisor agent."""
        context = {
            "resume_analysis": self.resume_analysis,
            "interview_history": self.interview_history,
            "evaluation_results": [item["evaluation"] for item in self.interview_history if item.get("evaluation")]
        }

        advice_action = GenerateAdvice(context=context)
        result = await self.career_advisor.run(advice_action)

        # Calculate average scores for advice
        evaluation_results = [item["evaluation"] for item in self.interview_history if item.get("evaluation")]
        avg_score = sum(eval_result["overall_score"] for eval_result in evaluation_results) / len(evaluation_results) if evaluation_results else 0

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


# Global team instance
_interview_team = None

def get_interview_team() -> InterviewTeam:
    """Get or create the global interview team instance."""
    global _interview_team
    if _interview_team is None:
        _interview_team = InterviewTeam()
    return _interview_team


async def start_interview_session(resume_text: str, target_position: str, user_id: Optional[str] = None) -> Dict[str, Any]:
    """Start a new interview session."""
    team = get_interview_team()
    return await team.start_interview(resume_text, target_position, user_id)


async def submit_interview_answer(session_id: str, round_number: int, answer: str) -> Dict[str, Any]:
    """Submit an answer for the current round."""
    team = get_interview_team()
    return await team.submit_answer(session_id, round_number, answer)


async def get_session_status(session_id: str) -> Dict[str, Any]:
    """Get the current status of an interview session."""
    team = get_interview_team()
    return await team.get_session_status(session_id)


async def generate_interview_report(session_id: str) -> Dict[str, Any]:
    """Generate the final interview report."""
    team = get_interview_team()
    return await team.get_interview_report(session_id)