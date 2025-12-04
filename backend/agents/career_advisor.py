"""
Career Advisor Agent
职业发展顾问智能体，基于面试表现提供个性化职业建议
"""

import asyncio
from typing import Dict, List, Optional, Any
from datetime import datetime
import json

from metagpt.actions.action import Action
from metagpt.roles.role import Role
from metagpt.schema.message import Message

from ..models.career import (
    CareerAdvice, CareerAnalysisContext, StrengthAnalysis,
    ImprovementArea, PositionGapAnalysis, ActionPlan, LearningResource
)
from ..models.interview import InterviewSession
from ..models.resume import ResumeAnalysis
from ..services.career_service import CareerAnalysisService
from ..services.improvement_service import ImprovementPlanningService
from ..utils.logger import get_logger

logger = get_logger(__name__)


class AnalyzeCareerPerformance(Action):
    """分析职业表现Action"""

    name: str = "AnalyzeCareerPerformance"
    description: str = "分析候选人的整体面试表现，识别优势和改进领域"

    async def run(self, context: CareerAnalysisContext) -> Dict[str, Any]:
        """执行职业表现分析"""
        try:
            logger.info("Starting career performance analysis")

            career_service = CareerAnalysisService()
            comprehensive_analysis = await career_service.generate_comprehensive_analysis(context)

            logger.info("Career performance analysis completed")
            return comprehensive_analysis

        except Exception as e:
            logger.error(f"Career performance analysis failed: {str(e)}")
            raise


class GenerateCareerAdvice(Action):
    """生成职业建议Action"""

    name: str = "GenerateCareerAdvice"
    description: str = "基于分析结果生成个性化职业建议"

    async def run(self, comprehensive_analysis: Dict[str, Any],
                  context: CareerAnalysisContext) -> CareerAdvice:
        """生成职业建议"""
        try:
            logger.info("Starting career advice generation")

            # 生成改进计划
            improvement_service = ImprovementPlanningService()

            # 首先提取改进领域
            improvement_areas = await self._extract_improvement_areas(
                comprehensive_analysis, context
            )

            # 生成改进计划
            improvement_plan = await improvement_service.generate_comprehensive_improvement_plan(
                improvement_areas, context
            )

            # 构建完整的职业建议
            career_advice = await self._build_career_advice(
                comprehensive_analysis, improvement_plan, context
            )

            logger.info("Career advice generation completed")
            return career_advice

        except Exception as e:
            logger.error(f"Career advice generation failed: {str(e)}")
            raise

    async def _extract_improvement_areas(self, comprehensive_analysis: Dict[str, Any],
                                       context: CareerAnalysisContext) -> List[ImprovementArea]:
        """提取改进领域"""
        # 这里应该调用ImprovementAreaAnalyzer
        # 为了简化，暂时创建基本的改进领域
        improvement_areas = []

        performance_analysis = comprehensive_analysis.get("performance_analysis", {})
        if "dimension_stats" in performance_analysis:
            for dimension, stats in performance_analysis["dimension_stats"].items():
                avg_score = stats.get("average", 0)
                if avg_score < 7.0:  # 需要改进的阈值
                    improvement_area = ImprovementArea(
                        area=self._get_dimension_display_name(dimension),
                        current_level=avg_score,
                        target_level=min(8.5, avg_score + 1.5),
                        gap_score=min(1.5, 8.5 - avg_score),
                        priority="high" if avg_score < 6.0 else "medium",
                        gap_analysis=f"{dimension}维度表现有待提升，当前平均分{avg_score:.1f}",
                        improvement_actions=self._generate_basic_actions(dimension),
                        learning_resources=self._generate_basic_resources(dimension),
                        estimated_timeline="1-2个月",
                        success_metrics=[f"{dimension}维度提升至8分以上"]
                    )
                    improvement_areas.append(improvement_area)

        return improvement_areas

    async def _build_career_advice(self, comprehensive_analysis: Dict[str, Any],
                                 improvement_plan: Dict[str, Any],
                                 context: CareerAnalysisContext) -> CareerAdvice:
        """构建职业建议"""
        try:
            # 提取分析结果
            performance_analysis = comprehensive_analysis.get("performance_analysis", {})
            trends = comprehensive_analysis.get("trends", [])
            strengths = comprehensive_analysis.get("strengths", [])
            position_matches = comprehensive_analysis.get("position_matches", [])

            # 计算整体分数和等级
            overall_score = self._calculate_overall_score(performance_analysis)
            performance_grade = self._determine_grade(overall_score)

            # 生成候选人姓名（从简历分析中提取）
            candidate_name = self._extract_candidate_name(context.resume_analysis)

            # 构建职业建议
            career_advice = CareerAdvice(
                candidate_name=candidate_name,
                analysis_date=datetime.now(),
                total_rounds=len(context.interview_history),

                # 整体表现
                overall_performance=self._generate_overall_performance(overall_score, performance_analysis),
                overall_score=overall_score,
                performance_grade=performance_grade,
                key_highlights=self._extract_key_highlights(comprehensive_analysis),

                # 详细分析
                strengths=self._convert_strengths_to_model(strengths),
                improvement_areas=self._convert_improvements_to_model(improvement_plan.get("improvement_areas", [])),
                performance_trends=trends,

                # 职业匹配分析
                position_matches=position_matches,
                career_readiness_score=self._calculate_career_readiness(position_matches),
                recommended_positions=self._extract_recommended_positions(position_matches),

                # 改进计划
                action_plan=self._convert_actions_to_model(improvement_plan.get("action_plan", [])),
                learning_roadmap=self._convert_learning_roadmap_to_model(improvement_plan.get("learning_roadmap", {})),
                timeline_plan=improvement_plan.get("timeline_plan", {}),

                # 资源和建议
                recommended_resources=self._extract_recommended_resources(improvement_plan),
                interview_tips=self._generate_interview_tips(comprehensive_analysis),
                networking_suggestions=self._generate_networking_suggestions(),

                # 后续步骤
                immediate_next_steps=improvement_plan.get("timeline_plan", {}).get("immediate_actions", []),
                short_term_goals=improvement_plan.get("timeline_plan", {}).get("short_term_goals", []),
                long_term_goals=improvement_plan.get("timeline_plan", {}).get("long_term_goals", []),

                # 元数据
                analysis_metadata={
                    "analysis_version": "1.0",
                    "data_completeness": comprehensive_analysis.get("analysis_metadata", {}).get("data_completeness", "unknown"),
                    "confidence_level": comprehensive_analysis.get("analysis_metadata", {}).get("confidence_level", 0.5)
                },
                confidence_score=comprehensive_analysis.get("analysis_metadata", {}).get("confidence_level", 0.5),
                disclaimer="本建议基于AI分析，仅供参考，实际决策请结合个人情况和市场环境"
            )

            return career_advice

        except Exception as e:
            logger.error(f"Career advice building failed: {str(e)}")
            raise

    def _get_dimension_display_name(self, dimension: str) -> str:
        """获取维度显示名称"""
        name_mapping = {
            "completeness": "内容完整性",
            "clarity": "逻辑清晰度",
            "data_driven": "数据驱动思维",
            "technical": "技术理解深度",
            "product": "产品思维"
        }
        return name_mapping.get(dimension, dimension)

    def _generate_basic_actions(self, dimension: str) -> List[str]:
        """生成基本改进行动"""
        actions_map = {
            "completeness": [
                "学习STAR法则并练习应用",
                "准备3-5个完整的项目案例",
                "练习结构化表达"
            ],
            "clarity": [
                "学习金字塔原理",
                "练习逻辑连接词的使用",
                "多做即兴演讲练习"
            ],
            "data_driven": [
                "学习数据分析基础知识",
                "练习用数据支撑观点",
                "关注行业数据报告"
            ],
            "technical": [
                "深入学习相关技术原理",
                "参与技术讨论和分享",
                "阅读技术博客和文档"
            ],
            "product": [
                "学习用户研究方法",
                "练习商业模式分析",
                "关注竞品分析"
            ]
        }
        return actions_map.get(dimension, ["持续学习和实践"])

    def _generate_basic_resources(self, dimension: str) -> List[Dict[str, str]]:
        """生成基本学习资源"""
        resources_map = {
            "completeness": [
                {"title": "STAR面试法则详解", "type": "article", "difficulty": "beginner"},
                {"title": "结构化表达训练", "type": "course", "difficulty": "intermediate"}
            ],
            "clarity": [
                {"title": "逻辑思维训练", "type": "course", "difficulty": "intermediate"},
                {"title": "金字塔原理", "type": "book", "difficulty": "intermediate"}
            ],
            "data_driven": [
                {"title": "数据分析基础", "type": "course", "difficulty": "beginner"},
                {"title": "数据驱动决策", "type": "article", "difficulty": "intermediate"}
            ],
            "technical": [
                {"title": "AI产品经理技术指南", "type": "book", "difficulty": "intermediate"},
                {"title": "技术架构之美", "type": "book", "difficulty": "advanced"}
            ],
            "product": [
                {"title": "启示录：打造用户喜爱的产品", "type": "book", "difficulty": "intermediate"},
                {"title": "用户体验要素", "type": "book", "difficulty": "beginner"}
            ]
        }
        return resources_map.get(dimension, [])

    def _calculate_overall_score(self, performance_analysis: Dict[str, Any]) -> float:
        """计算整体分数"""
        if "overall_stats" in performance_analysis:
            return performance_analysis["overall_stats"].get("overall_mean", 0.0)
        return 0.0

    def _determine_grade(self, score: float) -> str:
        """确定表现等级"""
        if score >= 9.0:
            return "A+"
        elif score >= 8.5:
            return "A"
        elif score >= 8.0:
            return "A-"
        elif score >= 7.5:
            return "B+"
        elif score >= 7.0:
            return "B"
        elif score >= 6.5:
            return "B-"
        elif score >= 6.0:
            return "C+"
        elif score >= 5.5:
            return "C"
        elif score >= 5.0:
            return "C-"
        else:
            return "D"

    def _extract_candidate_name(self, resume_analysis: Dict) -> str:
        """提取候选人姓名"""
        if resume_analysis and "basic_info" in resume_analysis:
            return resume_analysis["basic_info"].get("name", "候选人")
        return "候选人"

    def _generate_overall_performance(self, overall_score: float, performance_analysis: Dict) -> str:
        """生成整体表现描述"""
        if overall_score >= 8.5:
            return "优秀的表现！你在面试中展现了出色的综合能力和专业素养。"
        elif overall_score >= 7.5:
            return "表现良好！你具备扎实的基础，在某些领域还有提升空间。"
        elif overall_score >= 6.5:
            return "表现中等。基础能力不错，建议针对薄弱环节进行重点改进。"
        elif overall_score >= 5.5:
            return "表现有待提升。建议系统性地加强核心能力的学习和实践。"
        else:
            return "需要重点改进。建议制定详细的学习计划，全面提升各项能力。"

    def _extract_key_highlights(self, comprehensive_analysis: Dict) -> List[str]:
        """提取关键亮点"""
        highlights = []

        # 从优势分析中提取亮点
        strengths = comprehensive_analysis.get("strengths", [])
        for strength in strengths[:3]:  # 取前3个优势
            if hasattr(strength, 'strength') and hasattr(strength, 'score'):
                highlights.append(f"{strength.strength}（得分{strength.score:.1f}）")

        # 从整体统计中提取亮点
        performance_analysis = comprehensive_analysis.get("performance_analysis", {})
        if "overall_stats" in performance_analysis:
            stats = performance_analysis["overall_stats"]
            max_score = stats.get("overall_max", 0)
            if max_score >= 8.5:
                highlights.append(f"最佳表现达到{max_score:.1f}分")

        return highlights[:5]  # 最多5个亮点

    def _convert_strengths_to_model(self, strengths: List) -> List[StrengthAnalysis]:
        """转换优势为模型格式"""
        converted_strengths = []
        for strength in strengths:
            if hasattr(strength, 'strength'):
                converted_strength = StrengthAnalysis(
                    strength=getattr(strength, 'strength', '未知优势'),
                    score=getattr(strength, 'score', 0.0),
                    evidence=getattr(strength, 'evidence', []),
                    demonstration_examples=getattr(strength, 'demonstration_examples', []),
                    utilization_suggestions=getattr(strength, 'utilization_suggestions', []),
                    related_positions=getattr(strength, 'related_positions', [])
                )
                converted_strengths.append(converted_strength)
        return converted_strengths

    def _convert_improvements_to_model(self, improvements: List[Dict]) -> List[ImprovementArea]:
        """转换改进领域为模型格式"""
        converted_improvements = []
        for improvement_data in improvements:
            improvement = ImprovementArea(
                area=improvement_data.get("area", "未知领域"),
                current_level=improvement_data.get("current_level", 0.0),
                target_level=improvement_data.get("target_level", 0.0),
                gap_score=improvement_data.get("gap_score", 0.0),
                priority=improvement_data.get("priority", "medium"),
                gap_analysis=improvement_data.get("gap_analysis", ""),
                improvement_actions=improvement_data.get("improvement_actions", []),
                learning_resources=improvement_data.get("learning_resources", []),
                estimated_timeline=improvement_data.get("estimated_timeline", ""),
                success_metrics=improvement_data.get("success_metrics", [])
            )
            converted_improvements.append(improvement)
        return converted_improvements

    def _convert_actions_to_model(self, actions: List[Dict]) -> List[ActionPlan]:
        """转换行动为模型格式"""
        converted_actions = []
        for action_data in actions:
            action = ActionPlan(
                action_id=action_data.get("action_id", ""),
                title=action_data.get("title", ""),
                description=action_data.get("description", ""),
                category=action_data.get("category", ""),
                priority=action_data.get("priority", "medium"),
                difficulty=action_data.get("difficulty", "intermediate"),
                estimated_time=action_data.get("estimated_time", ""),
                dependencies=action_data.get("dependencies", []),
                resources=action_data.get("resources", []),
                success_criteria=action_data.get("success_criteria", []),
                milestones=action_data.get("milestones", [])
            )
            converted_actions.append(action)
        return converted_actions

    def _convert_learning_roadmap_to_model(self, learning_roadmap: Dict) -> Dict[str, List[LearningResource]]:
        """转换学习路线为模型格式"""
        converted_roadmap = {}
        for area, resources in learning_roadmap.items():
            converted_resources = []
            for resource_data in resources:
                resource = LearningResource(
                    title=resource_data.get("title", ""),
                    description=resource_data.get("description", ""),
                    resource_type=resource_data.get("resource_type", ""),
                    difficulty_level=resource_data.get("difficulty_level", ""),
                    duration=resource_data.get("duration"),
                    url=resource_data.get("url"),
                    author=resource_data.get("author"),
                    rating=resource_data.get("rating"),
                    tags=resource_data.get("tags", []),
                    prerequisites=resource_data.get("prerequisites", []),
                    learning_objectives=resource_data.get("learning_objectives", [])
                )
                converted_resources.append(resource)
            converted_roadmap[area] = converted_resources
        return converted_roadmap

    def _calculate_career_readiness(self, position_matches: List[PositionGapAnalysis]) -> float:
        """计算职业准备度"""
        if not position_matches:
            return 0.0

        # 取匹配度最高的职位准备度
        return position_matches[0].overall_readiness if position_matches else 0.0

    def _extract_recommended_positions(self, position_matches: List[PositionGapAnalysis]) -> List[str]:
        """提取推荐职位"""
        if not position_matches:
            return ["AI产品经理", "数据产品经理", "策略产品经理"]

        # 提取匹配度前3的职位
        recommended = []
        for match in position_matches[:3]:
            if hasattr(match, 'position') and hasattr(match.position, 'position_name'):
                recommended.append(match.position.position_name)

        return recommended if recommended else ["AI产品经理", "数据产品经理", "策略产品经理"]

    def _extract_recommended_resources(self, improvement_plan: Dict) -> List[LearningResource]:
        """提取推荐资源"""
        recommended_resources = []
        learning_roadmap = improvement_plan.get("learning_roadmap", {})

        for area, resources in learning_roadmap.items():
            if isinstance(resources, list):
                for resource_data in resources[:2]:  # 每个领域最多取2个资源
                    if isinstance(resource_data, dict):
                        resource = LearningResource(
                            title=resource_data.get("title", ""),
                            description=resource_data.get("description", ""),
                            resource_type=resource_data.get("resource_type", ""),
                            difficulty_level=resource_data.get("difficulty_level", ""),
                            duration=resource_data.get("duration"),
                            tags=resource_data.get("tags", [])
                        )
                        recommended_resources.append(resource)

        return recommended_resources[:10]  # 最多推荐10个资源

    def _generate_interview_tips(self, comprehensive_analysis: Dict) -> List[str]:
        """生成面试技巧建议"""
        tips = []

        # 基于分析结果生成针对性建议
        performance_analysis = comprehensive_analysis.get("performance_analysis", {})
        if "dimension_stats" in performance_analysis:
            for dimension, stats in performance_analysis["dimension_stats"].items():
                avg_score = stats.get("average", 0)
                if avg_score < 6.0:
                    if dimension == "completeness":
                        tips.append("使用STAR法则结构化回答，确保包含背景、任务、行动和结果四个要素")
                    elif dimension == "clarity":
                        tips.append("在回答前先梳理思路，使用'首先、其次、最后'等连接词")
                    elif dimension == "data_driven":
                        tips.append("准备具体的数据和案例，用数字支撑你的观点")
                    elif dimension == "technical":
                        tips.append("深入理解项目中的技术原理，能够解释技术选型的原因")
                    elif dimension == "product":
                        tips.append("从用户角度思考问题，展示对产品价值的理解")

        # 通用技巧
        tips.extend([
            "保持自信和真诚，展示真实的自己",
            "提前研究目标公司和职位，准备针对性的问题",
            "在面试结束时提出有深度的问题，展示你的思考能力"
        ])

        return tips[:8]  # 最多8个建议

    def _generate_networking_suggestions(self) -> List[str]:
        """生成人脉建议"""
        return [
            "加入产品经理相关的微信群和QQ群，与同行交流",
            "参加行业会议和沙龙，扩展人脉圈",
            "在LinkedIn等平台关注行业领袖，学习他们的观点",
            "寻找导师或行业前辈，获取职业发展指导",
            "参与开源项目或志愿活动，展示你的能力和热情"
        ]


class GenerateFinalReport(Action):
    """生成最终报告Action"""

    name: str = "GenerateFinalReport"
    description: str = "生成完整的面试报告和职业建议"

    async def run(self, career_advice: CareerAdvice) -> Dict[str, Any]:
        """生成最终报告"""
        try:
            logger.info("Starting final report generation")

            # 构建结构化报告
            report = {
                "candidate_info": {
                    "name": career_advice.candidate_name,
                    "analysis_date": career_advice.analysis_date.isoformat(),
                    "interview_rounds": career_advice.total_rounds
                },
                "performance_summary": {
                    "overall_score": career_advice.overall_score,
                    "grade": career_advice.performance_grade,
                    "performance": career_advice.overall_performance,
                    "highlights": career_advice.key_highlights
                },
                "detailed_analysis": {
                    "strengths": [
                        {
                            "area": strength.strength,
                            "score": strength.score,
                            "evidence": strength.evidence
                        }
                        for strength in career_advice.strengths
                    ],
                    "improvement_areas": [
                        {
                            "area": improvement.area,
                            "current_level": improvement.current_level,
                            "target_level": improvement.target_level,
                            "priority": improvement.priority,
                            "timeline": improvement.estimated_timeline
                        }
                        for improvement in career_advice.improvement_areas
                    ]
                },
                "career_analysis": {
                    "readiness_score": career_advice.career_readiness_score,
                    "recommended_positions": career_advice.recommended_positions,
                    "position_matches": [
                        {
                            "position": match.position.position_name,
                            "readiness": match.overall_readiness,
                            "gaps": match.biggest_gaps
                        }
                        for match in career_advice.position_matches[:3]
                    ]
                },
                "action_plan": {
                    "immediate_actions": career_advice.immediate_next_steps,
                    "short_term_goals": career_advice.short_term_goals,
                    "long_term_goals": career_advice.long_term_goals,
                    "total_actions": len(career_advice.action_plan)
                },
                "learning_resources": [
                    {
                        "title": resource.title,
                        "type": resource.resource_type,
                        "difficulty": resource.difficulty_level,
                        "description": resource.description
                    }
                    for resource in career_advice.recommended_resources[:8]
                ],
                "tips_and_suggestions": {
                    "interview_tips": career_advice.interview_tips,
                    "networking_suggestions": career_advice.networking_suggestions
                },
                "metadata": {
                    "confidence_score": career_advice.confidence_score,
                    "disclaimer": career_advice.disclaimer,
                    "analysis_metadata": career_advice.analysis_metadata
                }
            }

            logger.info("Final report generation completed")
            return report

        except Exception as e:
            logger.error(f"Final report generation failed: {str(e)}")
            raise


class CareerAdvisor(Role):
    """职业发展顾问智能体"""

    name: str = "David"
    profile: str = "经验丰富的职业发展顾问，专注于AI产品经理职业规划"
    goal: str = "基于面试表现，为候选人提供个性化的职业发展建议和改进计划"
    constraints: str = "建议要具体、可执行，基于数据分析结果，提供实际可行的职业规划"

    def __init__(self, **data):
        super().__init__(**data)
        self.set_actions([AnalyzeCareerPerformance, GenerateCareerAdvice, GenerateFinalReport])
        self._watch([InterviewSession, ResumeAnalysis])  # 监听面试会话和简历分析结果

        # 统计信息
        self.advice_count = 0
        self.career_analysis_history = []

    async def _think(self) -> None:
        """思考逻辑"""
        # 获取最新的消息
        message = self.get_latest_message()
        if not message:
            return

        # 根据消息内容决定执行哪个Action
        if hasattr(message, 'content') and isinstance(message.content, dict):
            content = message.content

            if content.get("type") == "career_analysis_request":
                # 执行职业分析
                await self._handle_career_analysis_request(content)

    async def _handle_career_analysis_request(self, request_data: Dict[str, Any]) -> None:
        """处理职业分析请求"""
        try:
            logger.info("Handling career analysis request")

            # 构建分析上下文
            context = self._build_analysis_context(request_data)

            # 执行分析
            analyze_action = next(action for action in self.actions if action.name == "AnalyzeCareerPerformance")
            comprehensive_analysis = await analyze_action.run(context)

            # 生成建议
            advice_action = next(action for action in self.actions if action.name == "GenerateCareerAdvice")
            career_advice = await advice_action.run(comprehensive_analysis, context)

            # 生成报告
            report_action = next(action for action in self.actions if action.name == "GenerateFinalReport")
            final_report = await report_action.run(career_advice)

            # 更新统计信息
            self.advice_count += 1
            self.career_analysis_history.append({
                "timestamp": datetime.now().isoformat(),
                "candidate": career_advice.candidate_name,
                "overall_score": career_advice.overall_score,
                "readiness_score": career_advice.career_readiness_score
            })

            # 输出结果
            result = {
                "type": "career_analysis_result",
                "career_advice": career_advice.dict(),
                "final_report": final_report,
                "agent_stats": self.get_statistics()
            }

            # 发送结果
            await self._send_result(result)

            logger.info("Career analysis request handled successfully")

        except Exception as e:
            logger.error(f"Career analysis request handling failed: {str(e)}")
            error_result = {
                "type": "career_analysis_error",
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
            await self._send_result(error_result)

    def _build_analysis_context(self, request_data: Dict[str, Any]) -> CareerAnalysisContext:
        """构建分析上下文"""
        return CareerAnalysisContext(
            resume_analysis=request_data.get("resume_analysis", {}),
            interview_history=request_data.get("interview_history", []),
            evaluation_results=request_data.get("evaluation_results", []),
            target_positions=request_data.get("target_positions", []),
            experience_level=request_data.get("experience_level", "intermediate"),
            industry_focus=request_data.get("industry_focus"),
            career_goals=request_data.get("career_goals"),
            time_constraint=request_data.get("time_constraint"),
            learning_preference=request_data.get("learning_preference")
        )

    async def _send_result(self, result: Dict[str, Any]) -> None:
        """发送结果"""
        # 这里应该通过MetaGPT的消息机制发送结果
        # 暂时使用日志记录
        logger.info(f"Career advisor result: {result['type']}")

    def get_statistics(self) -> Dict[str, Any]:
        """获取统计信息"""
        return {
            "agent_name": self.name,
            "profile": self.profile,
            "advice_count": self.advice_count,
            "recent_analyses": self.career_analysis_history[-5:],  # 最近5次分析
            "average_score": self._calculate_average_score(),
            "success_rate": self._calculate_success_rate()
        }

    def _calculate_average_score(self) -> float:
        """计算平均分数"""
        if not self.career_analysis_history:
            return 0.0

        scores = [analysis.get("overall_score", 0) for analysis in self.career_analysis_history]
        return sum(scores) / len(scores) if scores else 0.0

    def _calculate_success_rate(self) -> float:
        """计算成功率（准备度超过70%的比例）"""
        if not self.career_analysis_history:
            return 0.0

        successful = sum(
            1 for analysis in self.career_analysis_history
            if analysis.get("readiness_score", 0) >= 70.0
        )
        return successful / len(self.career_analysis_history) if self.career_analysis_history else 0.0