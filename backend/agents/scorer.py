"""
Scorer Agent - Carol
客观的面试评估专家，负责多维度评估候选人回答质量并提供专业反馈。
"""

import json
import uuid
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime

from metagpt.actions.action import Action
from metagpt.roles.role import Role
from metagpt.schema.message import Message
from metagpt.const import MESSAGE_ROUTE_TO_ALL

from ..models.interview import (
    InterviewQuestion, UserAnswer, ConversationRound, InterviewState,
    QuestionType, InterviewPhase, DifficultyLevel
)
from ..models.resume import ResumeAnalysis
from ..models.evaluation import EvaluationResult, DimensionScore as EvalDimensionScore, EvaluationDimension
from ..services.evaluation_service import EvaluationService, EvaluationContext
from ..services.feedback_service import FeedbackService
from ..utils.logger import get_logger
from ..exceptions.custom_exceptions import EvaluationError
from ..utils.cost_tracker import CostTracker
from ..config.settings import settings

logger = get_logger(__name__)
cost_tracker = CostTracker()


class ScoreAnswer(Action):
    """
    评分Action - 实现具体的回答评分逻辑
    使用PRP五层上下文Prompt设计
    """

    def __init__(self):
        super().__init__()
        self.name = "ScoreAnswer"
        self.desc = "评估候选人回答质量，提供多维度评分和专业反馈"

    async def run(
        self,
        question: InterviewQuestion,
        answer: str,
        context: Dict[str, Any],
        **kwargs
    ) -> EvaluationResult:
        """
        执行回答评分

        Args:
            question: 面试问题
            answer: 用户回答
            context: 上下文信息（简历分析、对话历史等）

        Returns:
            EvaluationResult: 结构化的评分结果

        Raises:
            EvaluationError: 评分失败时抛出
        """
        try:
            logger.info(f"Starting answer evaluation for question {question.question_id}")

            # 记录成本追踪开始
            start_time = datetime.now()

            # 输入验证
            if not answer or len(answer.strip()) < 5:
                raise EvaluationError("回答内容过短，无法进行有效评估")

            # 构建评估上下文
            evaluation_context = EvaluationContext(
                question=question,
                answer=answer,
                resume_analysis=context.get("resume_analysis"),
                conversation_history=context.get("conversation_history", []),
                current_round=context.get("current_round", 1),
                follow_up_count=context.get("follow_up_count", 0)
            )

            # 执行评估
            evaluation_result = await self._perform_evaluation(evaluation_context)

            # 生成反馈
            feedback_result = await self._generate_feedback(evaluation_result)

            # 构建最终结果
            result = self._build_evaluation_result(
                question=question,
                answer=answer,
                evaluation_data=evaluation_result,
                feedback_data=feedback_result,
                processing_time=(datetime.now() - start_time).total_seconds()
            )

            # 记录成本追踪
            cost_tracker.record_call(
                agent="Scorer",
                action="ScoreAnswer",
                input_tokens=len(answer) // 4,  # 粗略估算
                output_tokens=300  # 粗略估算
            )

            logger.info(f"Answer evaluation completed in {result.processing_time:.2f}s")
            return result

        except Exception as e:
            logger.error(f"Answer evaluation failed: {str(e)}")
            raise EvaluationError(f"回答评估失败: {str(e)}")

    async def _perform_evaluation(self, context: EvaluationContext) -> Dict[str, Any]:
        """执行核心评估逻辑"""
        evaluation_service = EvaluationService()

        # 执行评估
        evaluation_data = await evaluation_service.evaluate_answer(context)

        return evaluation_data

    async def _generate_feedback(self, evaluation_data: Dict[str, Any]) -> Dict[str, Any]:
        """生成反馈"""
        feedback_service = FeedbackService()

        # 提取维度评分
        dimension_scores = []
        for score_data in evaluation_data["dimension_scores"]:
            dimension_scores.append(EvalDimensionScore(
                dimension=score_data["dimension"],
                score=score_data["score"],
                reasons=score_data["reasons"],
                confidence=score_data["confidence"]
            ))

        # 生成反馈
        feedback_data = await feedback_service.generate_feedback(
            dimension_scores=dimension_scores,
            overall_score=evaluation_data["overall_score"],
            use_llm=True  # 使用混合模式
        )

        return feedback_data

    def _build_evaluation_result(
        self,
        question: InterviewQuestion,
        answer: str,
        evaluation_data: Dict[str, Any],
        feedback_data: Dict[str, Any],
        processing_time: float
    ) -> EvaluationResult:
        """构建最终评估结果 - 适配现有EvaluationResult模型"""

        # 转换维度评分格式为EvaluationDimension枚举
        dimension_scores = {}
        dimension_name_mapping = {
            "completeness": EvaluationDimension.COMPLETENESS,
            "clarity": EvaluationDimension.CLARITY,
            "data_driven": EvaluationDimension.DATA_DRIVEN,
            "technical": EvaluationDimension.TECHNICAL_DEPTH,
            "product": EvaluationDimension.PRODUCT_THINKING
        }

        for score_data in evaluation_data["dimension_scores"]:
            dimension_key = score_data["dimension"]
            if dimension_key in dimension_name_mapping:
                dimension_enum = dimension_name_mapping[dimension_key]
                dimension_scores[dimension_enum] = EvalDimensionScore(
                    dimension=dimension_enum,
                    score=score_data["score"],
                    reasoning="; ".join(score_data["reasons"]),
                    evidence=[],
                    weight=1.0,
                    strength_indicators=score_data["reasons"][:2],  # 前两个作为优势指标
                    weakness_indicators=[] if score_data["score"] >= 6.0 else score_data["reasons"]
                )

        # 确定性能等级
        performance_level = self._determine_performance_level(evaluation_data["overall_score"])

        # 提取优势和改进建议
        strengths = [s.get("description", "") for s in feedback_data.get("strengths", [])]
        weaknesses = [w.get("description", "") for w in feedback_data.get("improvement_areas", [])]

        # 改进建议
        improvement_suggestions = feedback_data.get("personalized_suggestions", [])
        next_steps = [f"重点提升: {self._get_dimension_name(dim)}" for dim in evaluation_data.get("weak_dimensions", [])]

        return EvaluationResult(
            # 识别信息
            session_id=f"session_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            round_number=1,  # 默认值，可以从context获取
            question_id=question.question_id,
            evaluation_timestamp=datetime.now(),

            # 问题上下文
            question_summary=question.question[:100] + "..." if len(question.question) > 100 else question.question,
            question_type=question.question_type.value,
            expected_points=question.expected_points,

            # 回答上下文
            answer_summary=answer[:100] + "..." if len(answer) > 100 else answer,
            answer_length=len(answer.split()),
            response_time_seconds=60,  # 默认值，可以从context获取

            # 维度评分
            dimension_scores=dimension_scores,

            # 整体评估
            overall_score=evaluation_data["overall_score"],
            performance_level=performance_level,
            grade=evaluation_data["grade"],

            # 详细反馈
            strengths=strengths,
            weaknesses=weaknesses,
            detailed_feedback=feedback_data["overall_assessment"],

            # 可操作建议
            improvement_suggestions=improvement_suggestions,
            next_steps=next_steps,

            # 评估元数据
            evaluation_model="Claude Sonnet 4 + Rules",
            confidence_score=self._calculate_overall_confidence(dimension_scores),
            processing_time_seconds=processing_time
        )

    def _calculate_overall_confidence(self, dimension_scores: Dict[EvaluationDimension, EvalDimensionScore]) -> float:
        """计算整体置信度"""
        if not dimension_scores:
            return 0.0

        # 取各维度置信度的平均值
        total_confidence = sum(score.confidence for score in dimension_scores.values())
        average_confidence = total_confidence / len(dimension_scores)

        return round(average_confidence, 2)

    def _determine_performance_level(self, score: float) -> str:
        """确定性能等级"""
        if score >= 8.5:
            return "excellent"
        elif score >= 7.0:
            return "good"
        elif score >= 5.5:
            return "average"
        else:
            return "poor"


class BatchEvaluate(Action):
    """
    批量评估Action - 支持批量评分多个回答
    """

    def __init__(self):
        super().__init__()
        self.name = "BatchEvaluate"
        self.desc = "批量评估多个回答，提供整体分析和趋势"

    async def run(
        self,
        evaluation_requests: List[Dict[str, Any]],
        **kwargs
    ) -> List[EvaluationResult]:
        """
        执行批量评估

        Args:
            evaluation_requests: 评估请求列表

        Returns:
            List[EvaluationResult]: 评估结果列表
        """
        try:
            logger.info(f"Starting batch evaluation of {len(evaluation_requests)} answers")

            results = []
            score_answer = ScoreAnswer()

            for i, request in enumerate(evaluation_requests):
                logger.info(f"Processing answer {i+1}/{len(evaluation_requests)}")

                result = await score_answer.run(
                    question=request["question"],
                    answer=request["answer"],
                    context=request.get("context", {})
                )

                results.append(result)

            logger.info(f"Batch evaluation completed: {len(results)} results")
            return results

        except Exception as e:
            logger.error(f"Batch evaluation failed: {str(e)}")
            raise EvaluationError(f"批量评估失败: {str(e)}")


class Scorer(Role):
    """
    评分专家Agent - Carol
    客观的面试评估专家，专门负责多维度评分和反馈生成
    """

    def __init__(self):
        super().__init__()
        self.set_actions([ScoreAnswer, BatchEvaluate])
        self._watch({Message})

        # Agent配置
        self.name = "Carol"
        self.profile = "客观的面试评估专家"
        self.goal = "多维度评估候选人回答质量，提供专业反馈和改进建议"
        self.constraints = "评分要有依据，反馈要具体可执行，保持客观公正"

        # 评分服务
        self.evaluation_service = EvaluationService()
        self.feedback_service = FeedbackService()

        # 状态管理
        self.evaluation_count = 0
        self.total_evaluations_completed = 0
        self.evaluation_history: List[EvaluationResult] = []

        # 统计信息
        self.score_distribution = {
            "A": 0, "A-": 0, "B+": 0, "B": 0, "B-": 0, "C+": 0, "C": 0, "D": 0
        }
        self.average_scores = {
            "overall": 0.0,
            "completeness": 0.0,
            "clarity": 0.0,
            "data_driven": 0.0,
            "technical": 0.0,
            "product": 0.0
        }

        logger.info(f"Scorer agent '{self.name}' initialized")

    async def _think(self) -> None:
        """Agent思考逻辑 - 决定执行哪种评估"""
        if not self.received_messages:
            return

        latest_message = self.get_latest_message()
        if not latest_message:
            return

        # 根据消息内容决定评估类型
        message_content = getattr(latest_message, 'content', str(latest_message))

        if "batch" in message_content.lower():
            logger.info("Preparing for batch evaluation")
        else:
            logger.info("Preparing for single answer evaluation")

    async def _act(self) -> Message:
        """Agent行动逻辑 - 执行评估任务"""
        logger.info("Scorer starting action")

        message = self.get_latest_message()
        if not message:
            return Message(content="No evaluation request received", send_to="User")

        try:
            # 解析评估请求
            request_data = self._parse_evaluation_request(message)

            if request_data.get("evaluation_type") == "batch":
                response = await self._handle_batch_evaluation(request_data)
            else:
                response = await self._handle_single_evaluation(request_data)

            return Message(
                content=response,
                send_to=MESSAGE_ROUTE_TO_ALL,
                cause_by=type(self).__name__
            )

        except Exception as e:
            error_msg = f"Scorer action failed: {str(e)}"
            logger.error(error_msg)
            return Message(content=error_msg, send_to="User")

    async def _handle_single_evaluation(self, request_data: Dict[str, Any]) -> str:
        """处理单个回答评估请求"""
        try:
            question = request_data["question"]
            answer = request_data["answer"]
            context = request_data.get("context", {})

            # 执行评估
            result = await ScoreAnswer().run(question, answer, context)

            # 更新统计
            self._update_statistics(result)

            # 格式化响应
            return self._format_evaluation_response(result)

        except Exception as e:
            logger.error(f"Single evaluation failed: {str(e)}")
            return f"评估失败: {str(e)}"

    async def _handle_batch_evaluation(self, request_data: Dict[str, Any]) -> str:
        """处理批量评估请求"""
        try:
            evaluation_requests = request_data["requests"]

            # 执行批量评估
            results = await BatchEvaluate().run(evaluation_requests)

            # 更新统计
            for result in results:
                self._update_statistics(result)

            # 生成批量报告
            return self._format_batch_evaluation_response(results)

        except Exception as e:
            logger.error(f"Batch evaluation failed: {str(e)}")
            return f"批量评估失败: {str(e)}"

    def _parse_evaluation_request(self, message: Message) -> Dict[str, Any]:
        """解析评估请求"""
        try:
            content = getattr(message, 'content', str(message))

            # 尝试解析JSON
            if content.startswith('{'):
                request_data = json.loads(content)
                return request_data
            else:
                # 简单解析（用于测试）
                return {
                    "evaluation_type": "single",
                    "question": {
                        "question_id": "test_q001",
                        "question": "请介绍你的项目经验",
                        "question_type": "project",
                        "difficulty_level": "medium"
                    },
                    "answer": content,
                    "context": {}
                }

        except Exception as e:
            logger.error(f"Failed to parse evaluation request: {str(e)}")
            raise EvaluationError(f"评估请求解析失败: {str(e)}")

    def _update_statistics(self, result: EvaluationResult) -> None:
        """更新统计信息"""
        self.evaluation_count += 1
        self.total_evaluations_completed += 1
        self.evaluation_history.append(result)

        # 更新分数分布
        self.score_distribution[result.grade] += 1

        # 更新平均分（简单移动平均）
        alpha = 0.1  # 平滑因子

        # 整体平均分
        self.average_scores["overall"] = (
            (1 - alpha) * self.average_scores["overall"] +
            alpha * result.overall_score
        )

        # 各维度平均分
        for dim_score in result.dimension_scores:
            if dim_score.dimension in self.average_scores:
                self.average_scores[dim_score.dimension] = (
                    (1 - alpha) * self.average_scores[dim_score.dimension] +
                    alpha * dim_score.score
                )

    def _format_evaluation_response(self, result: EvaluationResult) -> str:
        """格式化单个评估响应"""
        response = f"""
# 面试回答评估报告

## 总体评分
- **综合得分**: {result.overall_score}/10 ({result.grade}级)
- **置信度**: {result.evaluator_confidence:.2f}
- **评估时间**: {result.evaluation_timestamp.strftime('%Y-%m-%d %H:%M:%S')}

## 各维度评分
"""

        for dim_score in result.dimension_scores:
            response += f"### {self._get_dimension_name(dim_score.dimension)}\n"
            response += f"- **得分**: {dim_score.score}/10\n"
            response += f"- **理由**: {'; '.join(dim_score.reasons[:2])}\n"
            response += f"- **置信度**: {dim_score.confidence:.2f}\n\n"

        response += f"## 综合评价\n{result.detailed_feedback}\n\n"

        if result.strengths:
            response += "## 💪 优势表现\n"
            for strength in result.strengths:
                response += f"- {strength['description']}\n"
            response += "\n"

        if result.weaknesses:
            response += "## 🎯 改进建议\n"
            for weakness in result.weaknesses:
                response += f"- {weakness['description']}\n"
            response += "\n"

        if result.personalized_suggestions:
            response += "## 📚 个性化建议\n"
            for suggestion in result.personalized_suggestions:
                response += f"- {suggestion}\n"
            response += "\n"

        if result.learning_resources:
            response += "## 📖 学习资源推荐\n"
            for resource in result.learning_resources[:3]:  # 最多显示3个
                response += f"- **{resource['title']}**: {resource['description']}\n"
            response += "\n"

        response += f"---\n*评估ID: {result.evaluation_id} | 处理时间: {result.processing_time:.2f}秒*\n"

        return response

    def _format_batch_evaluation_response(self, results: List[EvaluationResult]) -> str:
        """格式化批量评估响应"""
        if not results:
            return "批量评估完成，但没有找到有效的评估结果。"

        # 计算统计信息
        total_score = sum(r.overall_score for r in results)
        avg_score = total_score / len(results)

        grade_counts = {}
        for result in results:
            grade_counts[result.grade] = grade_counts.get(result.grade, 0) + 1

        response = f"""
# 批量评估报告

## 总体统计
- **评估数量**: {len(results)}个回答
- **平均得分**: {avg_score:.2f}/10
- **评估时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## 分数分布
"""

        for grade in ["A", "A-", "B+", "B", "B-", "C+", "C", "D"]:
            count = grade_counts.get(grade, 0)
            if count > 0:
                percentage = (count / len(results)) * 100
                response += f"- **{grade}级**: {count}个 ({percentage:.1f}%)\n"

        response += "\n## 详细结果\n"

        for i, result in enumerate(results, 1):
            response += f"""
### 回答 {i}
- **得分**: {result.overall_score}/10 ({result.grade}级)
- **主要优势**: {result.strengths[0]['description'] if result.strengths else '无'}
- **改进重点**: {result.weaknesses[0]['description'] if result.weaknesses else '无'}
"""

        response += f"\n---\n*批量评估完成 | 总处理时间: {sum(r.processing_time for r in results):.2f}秒*\n"

        return response

    def _get_dimension_name(self, dimension: str) -> str:
        """获取维度中文名称"""
        dimension_names = {
            "completeness": "内容完整性",
            "clarity": "逻辑清晰度",
            "data_driven": "数据支撑",
            "technical": "技术深度",
            "product": "产品思维"
        }
        return dimension_names.get(dimension, dimension)

    def get_statistics(self) -> Dict[str, Any]:
        """获取Agent统计信息"""
        return {
            "agent_name": self.name,
            "evaluations_completed": self.evaluation_count,
            "total_evaluations_completed": self.total_evaluations_completed,
            "score_distribution": self.score_distribution.copy(),
            "average_scores": self.average_scores.copy(),
            "profile": self.profile,
            "goal": self.goal,
            "recent_evaluations": len([
                r for r in self.evaluation_history
                if (datetime.now() - r.evaluation_timestamp).seconds < 3600
            ])
        }

    def get_evaluation_history(self, limit: int = 10) -> List[Dict[str, Any]]:
        """获取评估历史"""
        recent_evaluations = self.evaluation_history[-limit:]
        return [
            {
                "evaluation_id": eval_result.evaluation_id,
                "question_type": eval_result.question_type,
                "overall_score": eval_result.overall_score,
                "grade": eval_result.grade,
                "evaluation_timestamp": eval_result.evaluation_timestamp.isoformat()
            }
            for eval_result in recent_evaluations
        ]