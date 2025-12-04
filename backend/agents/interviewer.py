"""
Interviewer Agent - Bob
严谨但友好的AI产品经理面试官，负责通过结构化提问全面评估候选人能力。
"""

import json
import uuid
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime, timedelta

from metagpt.actions.action import Action
from metagpt.roles.role import Role
from metagpt.schema.message import Message
from metagpt.const import MESSAGE_ROUTE_TO_ALL

from ..models.interview import (
    InterviewQuestion, UserAnswer, ConversationRound, InterviewState,
    QuestionType, InterviewPhase, DifficultyLevel
)
from ..models.resume import ResumeAnalysis
from ..utils.logger import get_logger
from ..exceptions.custom_exceptions import InterviewError
from ..utils.cost_tracker import CostTracker
from ..config.settings import settings

logger = get_logger(__name__)
cost_tracker = CostTracker()


class GenerateQuestion(Action):
    """
    生成面试问题Action
    基于简历分析、面试轮次和对话历史生成针对性问题
    """

    def __init__(self):
        super().__init__()
        self.name = "GenerateQuestion"
        self.desc = "基于候选人简历和面试进度生成针对性问题"

    async def run(
        self,
        resume_analysis: ResumeAnalysis,
        interview_state: InterviewState,
        **kwargs
    ) -> InterviewQuestion:
        """
        生成面试问题

        Args:
            resume_analysis: 简历分析结果
            interview_state: 当前面试状态

        Returns:
            InterviewQuestion: 生成的面试问题
        """
        try:
            logger.info(f"Generating question for round {interview_state.current_round}")

            # 确定问题类型和策略
            question_strategy = self._determine_question_strategy(interview_state)

            # 生成问题内容
            question_content = self._generate_question_content(
                resume_analysis, interview_state, question_strategy
            )

            # 创建问题对象
            question = InterviewQuestion(
                question_id=str(uuid.uuid4()),
                question=question_content["question"],
                question_type=question_strategy["question_type"],
                category=question_content["category"],
                why_ask=question_content["why_ask"],
                expected_points=question_content["expected_points"],
                difficulty_level=question_strategy["difficulty_level"],
                target_skills=question_content["target_skills"],
                resume_reference=question_content.get("resume_reference"),
                follow_up_to=question_content.get("follow_up_to"),
                estimated_time_minutes=question_content["estimated_time_minutes"],
                max_time_minutes=question_content["max_time_minutes"],
                llm_model_used="claude-sonnet-4"
            )

            # 记录成本
            cost_tracker.record_call(
                agent="Interviewer",
                action="GenerateQuestion",
                input_tokens=1000,  # 估算
                output_tokens=200   # 估算
            )

            logger.info(f"Generated {question.question_type} question: {question.question[:50]}...")
            return question

        except Exception as e:
            logger.error(f"Question generation failed: {str(e)}")
            raise InterviewError(f"问题生成失败: {str(e)}")

    def _determine_question_strategy(self, state: InterviewState) -> Dict[str, Any]:
        """确定问题策略"""
        round_num = state.current_round

        # 基础策略映射
        if round_num == 1:
            return {
                "question_type": QuestionType.OPENING,
                "difficulty_level": DifficultyLevel.EASY,
                "focus": "self_introduction",
                "category": "开场和自我介绍"
            }
        elif round_num <= 3:
            return {
                "question_type": QuestionType.PROJECT_DEEP_DIVE,
                "difficulty_level": DifficultyLevel.MEDIUM,
                "focus": "project_experience",
                "category": "项目经历深挖"
            }
        elif round_num <= 5:
            return {
                "question_type": QuestionType.TECHNICAL_UNDERSTANDING,
                "difficulty_level": DifficultyLevel.MEDIUM,
                "focus": "technical_knowledge",
                "category": "技术理解"
            }
        elif round_num <= 7:
            return {
                "question_type": QuestionType.PRODUCT_THINKING,
                "difficulty_level": DifficultyLevel.HARD,
                "focus": "product_sense",
                "category": "产品思维"
            }
        elif round_num <= 9:
            return {
                "question_type": QuestionType.SITUATIONAL,
                "difficulty_level": DifficultyLevel.HARD,
                "focus": "problem_solving",
                "category": "情景案例"
            }
        else:
            return {
                "question_type": QuestionType.CLOSING,
                "difficulty_level": DifficultyLevel.EASY,
                "focus": "wrap_up",
                "category": "收尾和总结"
            }

    def _generate_question_content(
        self,
        resume_analysis: ResumeAnalysis,
        state: InterviewState,
        strategy: Dict[str, Any]
    ) -> Dict[str, Any]:
        """生成具体问题内容"""

        # 根据不同策略生成不同类型的问题
        if strategy["focus"] == "self_introduction":
            return self._generate_opening_question(resume_analysis)
        elif strategy["focus"] == "project_experience":
            return self._generate_project_question(resume_analysis, state)
        elif strategy["focus"] == "technical_knowledge":
            return self._generate_technical_question(resume_analysis, state)
        elif strategy["focus"] == "product_sense":
            return self._generate_product_question(resume_analysis, state)
        elif strategy["focus"] == "problem_solving":
            return self._generate_situational_question(resume_analysis, state)
        else:
            return self._generate_closing_question(resume_analysis, state)

    def _generate_opening_question(self, resume: ResumeAnalysis) -> Dict[str, Any]:
        """生成开场问题"""
        name = resume.basic_info.name or "候选人"

        return {
            "question": f"你好{name}！欢迎参加今天的面试。请先用2-3分钟做个自我介绍，重点讲讲你的背景和为什么对这个AI产品经理岗位感兴趣。",
            "category": "开场和自我介绍",
            "why_ask": "了解候选人的背景、动机和沟通表达能力",
            "expected_points": ["个人背景", "核心优势", "求职动机", "表达能力"],
            "target_skills": ["沟通表达", "自我认知", "职业规划"],
            "estimated_time_minutes": 3,
            "max_time_minutes": 5,
            "resume_reference": f"候选人姓名: {resume.basic_info.name}"
        }

    def _generate_project_question(self, resume: ResumeAnalysis, state: InterviewState) -> Dict[str, Any]:
        """生成项目深挖问题"""
        # 选择一个项目来深挖
        projects = resume.experiences
        if not projects:
            return {
                "question": "请详细介绍一下你最熟悉的一个项目，包括你在其中的角色、主要工作和遇到的挑战。",
                "category": "项目经历深挖",
                "why_ask": "了解候选人的项目经验和实际工作能力",
                "expected_points": ["项目背景", "个人角色", "具体工作", "遇到的挑战", "解决方案"],
                "target_skills": ["项目经验", "问题解决", "表达能力"],
                "estimated_time_minutes": 5,
                "max_time_minutes": 8
            }

        # 选择最有意思的项目
        project = max(projects, key=lambda p: len(p.technologies) + len(p.achievements))

        return {
            "question": f"你在简历中提到了'{project.project_name}'项目，这个项目很有意思。能否详细讲讲：1) 项目的核心目标是什么？2) 你在这个项目中具体负责什么？3) 遇到的最大挑战是什么，怎么解决的？",
            "category": "项目经历深挖",
            "why_ask": f"深入了解候选人在{project.project_name}项目中的实际表现",
            "expected_points": ["项目目标理解", "职责明确性", "挑战分析", "解决思路", "结果导向"],
            "target_skills": ["项目管理", "技术理解", "问题解决"],
            "estimated_time_minutes": 6,
            "max_time_minutes": 10,
            "resume_reference": f"项目经历: {project.project_name}"
        }

    def _generate_technical_question(self, resume: ResumeAnalysis, state: InterviewState) -> Dict[str, Any]:
        """生成技术理解问题"""
        tech_skills = resume.basic_info.technical_skills

        # 基于候选人的技术背景生成问题
        if "Python" in tech_skills or "机器学习" in tech_skills:
            return {
                "question": "你在技术方面有不错的背景。能否解释一下你对AI大模型技术栈的理解？比如Transformer架构、RAG技术，以及这些技术在AI产品中的应用场景？",
                "category": "技术理解",
                "why_ask": "评估候选人对AI技术的理解深度和应用能力",
                "expected_points": ["技术原理理解", "应用场景认知", "技术发展趋势", "产品化思考"],
                "target_skills": ["技术理解", "产品思维", "学习能力"],
                "estimated_time_minutes": 5,
                "max_time_minutes": 8,
                "resume_reference": f"技术技能: {', '.join(tech_skills[:3])}"
            }
        else:
            return {
                "question": "作为AI产品经理，你认为技术理解有多重要？请举例说明技术理解如何帮助你做出更好的产品决策。",
                "category": "技术理解",
                "why_ask": "评估候选人对技术和产品关系的理解",
                "expected_points": ["技术重要性认知", "实际案例", "决策过程", "价值体现"],
                "target_skills": ["技术产品思维", "决策能力", "案例分析"],
                "estimated_time_minutes": 4,
                "max_time_minutes": 7
            }

    def _generate_product_question(self, resume: ResumeAnalysis, state: InterviewState) -> Dict[str, Any]:
        """生成产品思维问题"""
        return {
            "question": "假设我们要为中小企业开发一个智能客服产品。请描述一下：1) 你会如何做需求调研？2) 核心功能应该如何设计？3) 如何评估产品的成功？",
            "category": "产品思维",
            "why_ask": "评估候选人的产品思维和系统化思考能力",
            "expected_points": ["需求分析", "功能设计", "成功指标", "用户体验", "商业价值"],
            "target_skills": ["产品思维", "用户洞察", "商业敏感度"],
            "estimated_time_minutes": 6,
            "max_time_minutes": 10
        }

    def _generate_situational_question(self, resume: ResumeAnalysis, state: InterviewState) -> Dict[str, Any]:
        """生成情景问题"""
        return {
            "question": "想象一下：你的团队正在开发一个AI功能，但工程师告诉你技术上实现难度很大，需要延期2个月。同时业务方希望下个月就能上线。你会怎么处理这个情况？",
            "category": "情景案例",
            "why_ask": "评估候选人的复杂问题处理和多方协调能力",
            "expected_points": ["问题分析", "利益相关方管理", "解决方案", "沟通技巧", "风险控制"],
            "target_skills": ["问题解决", "沟通协调", "决策能力"],
            "estimated_time_minutes": 5,
            "max_time_minutes": 8
        }

    def _generate_closing_question(self, resume: ResumeAnalysis, state: InterviewState) -> Dict[str, Any]:
        """生成收尾问题"""
        return {
            "question": "今天的面试差不多就到这里了。你有什么问题想问我吗？另外，请简单总结一下你认为自己在这个岗位上的优势和需要提升的地方。",
            "category": "收尾和总结",
            "why_ask": "了解候选人的求职意愿和自我认知",
            "expected_points": ["提问质量", "自我认知", "总结能力", "求职意愿"],
            "target_skills": ["自我认知", "表达能力", "求职规划"],
            "estimated_time_minutes": 4,
            "max_time_minutes": 6
        }


class EvaluateAndFollowUp(Action):
    """
    评估回答并决定追问Action
    """

    def __init__(self):
        super().__init__()
        self.name = "EvaluateAndFollowUp"
        self.desc = "评估用户回答并决定是否追问"

    async def run(
        self,
        question: InterviewQuestion,
        answer: str,
        context: Dict[str, Any],
        **kwargs
    ) -> Tuple[bool, Optional[str]]:
        """
        评估回答并决定追问

        Args:
            question: 当前问题
            answer: 用户回答
            context: 上下文信息

        Returns:
            Tuple[bool, Optional[str]]: (是否追问, 追问内容)
        """
        try:
            logger.info(f"Evaluating answer for question {question.question_id}")

            # 评估回答质量
            answer_quality = self._evaluate_answer_quality(question, answer, context)

            # 决定是否追问
            should_follow_up = self._should_ask_follow_up(question, answer_quality, context)

            if should_follow_up:
                follow_up_question = self._generate_follow_up_question(
                    question, answer, answer_quality, context
                )
                return True, follow_up_question
            else:
                return False, None

        except Exception as e:
            logger.error(f"Answer evaluation failed: {str(e)}")
            return False, None

    def _evaluate_answer_quality(self, question: InterviewQuestion, answer: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """评估回答质量"""

        # 基础指标
        word_count = len(answer.split())
        sentence_count = answer.count('。') + answer.count('!') + answer.count('?') + 1

        # 结构化评估
        has_star_structure = self._check_star_structure(answer)
        has_data_points = self._check_data_points(answer)
        has_technical_details = self._check_technical_details(answer)

        # 内容相关性
        relevance_score = self._assess_relevance(question, answer)

        # 综合质量评分
        quality_score = self._calculate_quality_score(
            word_count, has_star_structure, has_data_points,
            has_technical_details, relevance_score
        )

        return {
            "word_count": word_count,
            "sentence_count": sentence_count,
            "has_star_structure": has_star_structure,
            "has_data_points": has_data_points,
            "has_technical_details": has_technical_details,
            "relevance_score": relevance_score,
            "quality_score": quality_score,
            "overall_assessment": self._get_quality_assessment(quality_score)
        }

    def _check_star_structure(self, answer: str) -> bool:
        """检查是否使用STAR结构"""
        star_indicators = [
            "背景", "情况", "任务", "目标", "行动", "措施", "结果", "成果",
            "background", "situation", "task", "action", "result"
        ]
        return any(indicator in answer for indicator in star_indicators)

    def _check_data_points(self, answer: str) -> bool:
        """检查是否包含数据点"""
        import re
        data_patterns = [
            r'\d+%', r'\d+倍', r'\d+个', r'\d+次', r'\d+万', r'\d+千'
        ]
        return any(re.search(pattern, answer) for pattern in data_patterns)

    def _check_technical_details(self, answer: str) -> bool:
        """检查是否包含技术细节"""
        tech_keywords = [
            "算法", "模型", "架构", "API", "数据库", "前端", "后端",
            "AI", "机器学习", "深度学习", "数据分析", "用户体验"
        ]
        return any(keyword in answer for keyword in tech_keywords)

    def _assess_relevance(self, question: InterviewQuestion, answer: str) -> float:
        """评估回答相关性"""
        # 简化的相关性评估
        question_words = set(question.question.split())
        answer_words = set(answer.split())

        if not question_words:
            return 0.5

        overlap = len(question_words & answer_words)
        relevance = overlap / len(question_words)
        return min(relevance * 2, 1.0)  # 放大相关性分数

    def _calculate_quality_score(
        self,
        word_count: int,
        has_star: bool,
        has_data: bool,
        has_tech: bool,
        relevance: float
    ) -> float:
        """计算综合质量分数"""
        score = 0.0

        # 长度适中 (50-200字为最佳)
        if 50 <= word_count <= 200:
            score += 2.0
        elif 20 <= word_count < 50 or 200 < word_count <= 300:
            score += 1.0
        else:
            score += 0.5

        # 结构化加分
        if has_star:
            score += 1.5
        if has_data:
            score += 1.0
        if has_tech:
            score += 0.5

        # 相关性权重最大
        score += relevance * 3.0

        return min(score, 10.0)

    def _get_quality_assessment(self, score: float) -> str:
        """获取质量评估描述"""
        if score >= 8.0:
            return "excellent"
        elif score >= 6.0:
            return "good"
        elif score >= 4.0:
            return "acceptable"
        else:
            return "needs_improvement"

    def _should_ask_follow_up(
        self,
        question: InterviewQuestion,
        quality: Dict[str, Any],
        context: Dict[str, Any]
    ) -> bool:
        """决定是否追问"""

        # 收尾问题不追问
        if question.question_type == QuestionType.CLOSING:
            return False

        # 质量不好需要追问
        if quality["quality_score"] < 5.0:
            return True

        # 缺少关键信息需要追问
        if not quality["has_star_structure"] and question.question_type == QuestionType.PROJECT_DEEP_DIVE:
            return True

        # 回答太短需要追问
        if quality["word_count"] < 30:
            return True

        # 追问次数限制
        current_round = context.get("current_round", 1)
        follow_up_count = context.get("follow_up_count", 0)
        if follow_up_count >= 2:  # 最多追问2次
            return False

        return False

    def _generate_follow_up_question(
        self,
        question: InterviewQuestion,
        answer: str,
        quality: Dict[str, Any],
        context: Dict[str, Any]
    ) -> str:
        """生成追问问题"""

        if quality["quality_score"] < 4.0:
            return "能再详细说明一下吗？比如具体的例子或数据？"

        elif not quality["has_star_structure"] and question.question_type == QuestionType.PROJECT_DEEP_DIVE:
            return "能否按照'背景-任务-行动-结果'的结构来重新组织一下你的回答？"

        elif quality["word_count"] < 30:
            return "这个回答很有意思，能展开说说具体的情况吗？"

        elif not quality["has_data_points"] and question.question_type in [QuestionType.PROJECT_DEEP_DIVE, QuestionType.PRODUCT_THINKING]:
            return "有没有具体的数据或指标来支撑你的观点？"

        else:
            return "还有其他补充吗？"


class Interviewer(Role):
    """
    面试官Agent - Bob
    严谨但友好的AI产品经理面试官，专门负责结构化面试
    """

    def __init__(self):
        super().__init__()
        self.set_actions([GenerateQuestion, EvaluateAndFollowUp])
        self._watch({Message})

        # Agent配置
        self.name = "Bob"
        self.profile = "严谨但友好的AI产品经理面试官"
        self.goal = "通过结构化提问，全面评估候选人能力"
        self.constraints = "问题要有针对性，难度要递进，氛围要友好"

        # 面试状态管理
        self.current_interview_state: Optional[InterviewState] = None
        self.resume_context: Optional[ResumeAnalysis] = None
        self.question_history: List[InterviewQuestion] = []
        self.current_follow_up_count = 0

        # 统计信息
        self.interviews_completed = 0
        self.total_questions_generated = 0
        self.total_time_spent = 0.0

        logger.info(f"Interviewer agent '{self.name}' initialized")

    async def _think(self) -> None:
        """Agent思考逻辑 - 决定下一步行动"""
        if not self.received_messages:
            return

        latest_message = self.get_latest_message()
        if not latest_message:
            return

        # 解析消息类型和内容
        message_type = self._determine_message_type(latest_message)

        logger.info(f"Interviewer received {message_type} message, ready to respond")

    async def _act(self) -> Message:
        """Agent行动逻辑 - 执行面试官行动"""
        logger.info("Interviewer starting action")

        message = self.get_latest_message()
        if not message:
            return Message(content="No message received", send_to="User")

        try:
            # 解析消息
            message_data = self._parse_message(message)
            action_type = message_data.get("action_type")

            if action_type == "start_interview":
                response = await self._handle_start_interview(message_data)
            elif action_type == "submit_answer":
                response = await self._handle_submit_answer(message_data)
            elif action_type == "next_question":
                response = await self._handle_next_question(message_data)
            else:
                response = "抱歉，我没有理解你的请求。请重新尝试。"

            return Message(
                content=response,
                send_to=MESSAGE_ROUTE_TO_ALL,
                cause_by=type(self).__name__
            )

        except Exception as e:
            error_msg = f"Interviewer action failed: {str(e)}"
            logger.error(error_msg)
            return Message(content=error_msg, send_to="User")

    async def _handle_start_interview(self, message_data: Dict[str, Any]) -> str:
        """处理开始面试请求"""
        try:
            # 解析数据
            resume_text = message_data.get("resume_text", "")
            target_role = message_data.get("target_role", "AI产品经理")
            session_id = message_data.get("session_id", str(uuid.uuid4()))

            # 分析简历 (这里应该调用ResumeAnalyzer，简化处理)
            logger.info("Starting interview analysis")

            # 创建面试状态
            self.current_interview_state = InterviewState(
                session_id=session_id,
                target_role=target_role,
                max_rounds=10,
                current_round=1,
                resume_analysis=self.resume_context or ResumeAnalysis(
                    resume_text_length=len(resume_text),
                    basic_info=None,  # 简化处理
                    experiences=[],
                    strengths=[],
                    weak_points=[],
                    overall_assessment="待分析",
                    competitive_level="待评估",
                    overall_score=0.0
                )
            )

            # 生成第一个问题
            question = await GenerateQuestion().run(
                resume_analysis=self.current_interview_state.resume_analysis,
                interview_state=self.current_interview_state
            )

            self.question_history.append(question)
            self.total_questions_generated += 1

            # 返回问题
            return self._format_question_response(question, 1)

        except Exception as e:
            logger.error(f"Failed to start interview: {str(e)}")
            return f"面试启动失败: {str(e)}"

    async def _handle_submit_answer(self, message_data: Dict[str, Any]) -> str:
        """处理用户回答"""
        try:
            answer_text = message_data.get("answer_text", "")
            question_id = message_data.get("question_id", "")

            if not answer_text.strip():
                return "请提供有效的回答。"

            # 找到对应的问题
            current_question = None
            for q in self.question_history:
                if q.question_id == question_id:
                    current_question = q
                    break

            if not current_question:
                return "找不到对应的问题，请重新开始。"

            # 评估回答并决定是否追问
            should_follow, follow_up = await EvaluateAndFollowUp().run(
                question=current_question,
                answer=answer_text,
                context={
                    "current_round": self.current_interview_state.current_round if self.current_interview_state else 1,
                    "follow_up_count": self.current_follow_up_count
                }
            )

            if should_follow and follow_up:
                self.current_follow_up_count += 1
                return f"追问: {follow_up}"
            else:
                # 重置追问计数，准备下一轮
                self.current_follow_up_count = 0
                return "回答收到，点击'下一个问题'继续。"

        except Exception as e:
            logger.error(f"Failed to process answer: {str(e)}")
            return f"处理回答失败: {str(e)}"

    async def _handle_next_question(self, message_data: Dict[str, Any]) -> str:
        """处理下一个问题请求"""
        try:
            if not self.current_interview_state:
                return "请先开始面试。"

            # 检查是否已完成所有轮次
            if self.current_interview_state.current_round >= self.current_interview_state.max_rounds:
                return "面试已完成，感谢你的参与！"

            # 进入下一轮
            self.current_interview_state.current_round += 1

            # 生成新问题
            question = await GenerateQuestion().run(
                resume_analysis=self.current_interview_state.resume_analysis,
                interview_state=self.current_interview_state
            )

            self.question_history.append(question)
            self.total_questions_generated += 1

            return self._format_question_response(
                question,
                self.current_interview_state.current_round
            )

        except Exception as e:
            logger.error(f"Failed to generate next question: {str(e)}")
            return f"生成问题失败: {str(e)}"

    def _determine_message_type(self, message: Message) -> str:
        """确定消息类型"""
        content = getattr(message, 'content', str(message))

        if "start_interview" in content:
            return "start_interview"
        elif "submit_answer" in content:
            return "submit_answer"
        elif "next_question" in content:
            return "next_question"
        else:
            return "unknown"

    def _parse_message(self, message: Message) -> Dict[str, Any]:
        """解析消息内容"""
        try:
            content = getattr(message, 'content', str(message))

            # 尝试解析JSON
            if content.startswith('{'):
                return json.loads(content)
            else:
                # 简单的键值对解析
                return {"content": content, "action_type": "unknown"}
        except:
            return {"content": str(message), "action_type": "unknown"}

    def _format_question_response(self, question: InterviewQuestion, round_num: int) -> str:
        """格式化问题响应"""
        response = f"""
## 第{round_num}轮面试问题

**问题**: {question.question}

**考察目的**: {question.why_ask}

**预计时间**: {question.estimated_time_minutes}分钟 (最长{question.max_time_minutes}分钟)

**期待要点**:
"""
        for point in question.expected_points:
            response += f"- {point}\n"

        response += f"\n问题ID: {question.question_id}\n"
        response += "请准备好后开始回答。\n"

        return response

    def set_resume_context(self, resume_analysis: ResumeAnalysis) -> None:
        """设置简历上下文"""
        self.resume_context = resume_analysis
        logger.info("Resume context set for interviewer")

    def get_interview_statistics(self) -> Dict[str, Any]:
        """获取面试统计信息"""
        return {
            "agent_name": self.name,
            "interviews_completed": self.interviews_completed,
            "total_questions_generated": self.total_questions_generated,
            "current_session_id": self.current_interview_state.session_id if self.current_interview_state else None,
            "current_round": self.current_interview_state.current_round if self.current_interview_state else 0,
            "profile": self.profile,
            "goal": self.goal
        }