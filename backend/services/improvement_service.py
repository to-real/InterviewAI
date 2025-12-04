"""
Improvement Planning Service
改进规划服务，基于分析结果生成个性化的改进行动计划
"""

import asyncio
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime, timedelta
import json

from ..models.career import (
    ImprovementArea, ActionPlan, LearningResource, CareerAdvice,
    CareerAnalysisContext, POSITION_REQUIREMENTS
)
from ..utils.logger import get_logger

logger = get_logger(__name__)


class ImprovementAreaAnalyzer:
    """改进领域分析器"""

    def __init__(self):
        self.logger = get_logger(f"{__name__}.ImprovementAreaAnalyzer")

    async def analyze_improvement_areas(self, context: CareerAnalysisContext,
                                      comprehensive_analysis: Dict[str, Any]) -> List[ImprovementArea]:
        """分析需要改进的领域"""
        try:
            improvement_areas = []

            # 基于表现分析识别改进领域
            performance_improvements = await self._analyze_performance_based_improvements(
                comprehensive_analysis.get("performance_analysis", {})
            )

            # 基于趋势分析识别改进领域
            trend_improvements = await self._analyze_trend_based_improvements(
                comprehensive_analysis.get("trends", [])
            )

            # 基于职位匹配分析识别改进领域
            position_improvements = await self._analyze_position_based_improvements(
                comprehensive_analysis.get("position_matches", [])
            )

            # 合并和去重
            all_improvements = performance_improvements + trend_improvements + position_improvements
            unique_improvements = self._deduplicate_improvements(all_improvements)

            # 计算优先级和排序
            prioritized_improvements = self._prioritize_improvements(unique_improvements, context)

            return prioritized_improvements

        except Exception as e:
            self.logger.error(f"Improvement area analysis failed: {str(e)}")
            return []

    async def _analyze_performance_based_improvements(self, performance_analysis: Dict) -> List[ImprovementArea]:
        """基于表现分析识别改进领域"""
        improvements = []

        if not performance_analysis or "dimension_stats" not in performance_analysis:
            return improvements

        dimension_stats = performance_analysis["dimension_stats"]

        # 识别低分维度
        for dimension, stats in dimension_stats.items():
            avg_score = stats.get("average", 0)
            std_score = stats.get("std", 0)

            # 平均分低或波动大的维度需要改进
            if avg_score < 6.5 or std_score > 1.2:
                current_level = avg_score
                target_level = min(8.5, avg_score + 2.0)
                gap_score = target_level - current_level

                # 确定优先级
                if avg_score < 5.0:
                    priority = "high"
                elif avg_score < 6.5:
                    priority = "medium"
                else:
                    priority = "low"

                improvement = ImprovementArea(
                    area=self._get_dimension_display_name(dimension),
                    current_level=current_level,
                    target_level=target_level,
                    gap_score=gap_score,
                    priority=priority,
                    gap_analysis=self._generate_gap_analysis(dimension, stats),
                    improvement_actions=self._generate_improvement_actions(dimension, current_level),
                    learning_resources=self._get_learning_resources_for_dimension(dimension),
                    estimated_timeline=self._estimate_timeline_for_dimension(dimension, gap_score),
                    success_metrics=self._generate_success_metrics(dimension)
                )

                improvements.append(improvement)

        return improvements

    async def _analyze_trend_based_improvements(self, trends: List) -> List[ImprovementArea]:
        """基于趋势分析识别改进领域"""
        improvements = []

        for trend in trends:
            if trend.trend_direction == "declining" and trend.trend_strength > 0.5:
                dimension = trend.dimension

                # 获取当前水平
                current_level = sum(trend.scores) / len(trend.scores) if trend.scores else 0
                target_level = min(8.5, current_level + 1.5)
                gap_score = target_level - current_level

                improvement = ImprovementArea(
                    area=self._get_dimension_display_name(dimension),
                    current_level=current_level,
                    target_level=target_level,
                    gap_score=gap_score,
                    priority="medium",  # 趋势下降通常需要关注
                    gap_analysis=f"{trend.change_analysis}需要重点关注和改进。",
                    improvement_actions=self._generate_trend_based_actions(dimension, trend),
                    learning_resources=self._get_learning_resources_for_dimension(dimension),
                    estimated_timeline="1-2个月",
                    success_metrics=self._generate_success_metrics(dimension)
                )

                improvements.append(improvement)

        return improvements

    async def _analyze_position_based_improvements(self, position_matches: List) -> List[ImprovementArea]:
        """基于职位匹配分析识别改进领域"""
        improvements = []

        if not position_matches:
            return improvements

        # 重点关注匹配度最高的目标职位
        target_position = position_matches[0]
        biggest_gaps = target_position.biggest_gaps

        for dimension in biggest_gaps:
            current_level = target_position.current_scores.get(dimension, 0)
            required_level = target_position.position.required_dimensions.get(dimension, 7.0)
            gap_score = required_level - current_level

            improvement = ImprovementArea(
                area=self._get_dimension_display_name(dimension),
                current_level=current_level,
                target_level=required_level,
                gap_score=gap_score,
                priority="high",  # 职位要求的差距优先级高
                gap_analysis=f"针对{target_position.position.position_name}职位要求，当前水平{current_level:.1f}，要求{required_level:.1f}。",
                improvement_actions=target_position.bridging_plan.get(dimension, []),
                learning_resources=self._get_learning_resources_for_dimension(dimension),
                estimated_timeline=self._estimate_timeline_for_dimension(dimension, gap_score),
                success_metrics=[
                    f"在{dimension}维度达到{required_level:.1f}分以上",
                    f"能够通过{target_position.position.position_name}的相关面试问题"
                ]
            )

            improvements.append(improvement)

        return improvements

    def _deduplicate_improvements(self, improvements: List[ImprovementArea]) -> List[ImprovementArea]:
        """去重改进领域"""
        seen_areas = set()
        unique_improvements = []

        for improvement in improvements:
            if improvement.area not in seen_areas:
                seen_areas.add(improvement.area)
                unique_improvements.append(improvement)
            else:
                # 合并相同领域的改进建议
                existing = next((imp for imp in unique_improvements if imp.area == improvement.area), None)
                if existing:
                    # 合并改进行动
                    existing.improvement_actions.extend(improvement.improvement_actions)
                    existing.improvement_actions = list(set(existing.improvement_actions))  # 去重

                    # 合并学习资源
                    existing.learning_resources.extend(improvement.learning_resources)
                    existing.learning_resources = list({r["title"]: r for r in existing.learning_resources}.values())

                    # 更新优先级（取更高的）
                    if self._priority_to_value(improvement.priority) > self._priority_to_value(existing.priority):
                        existing.priority = improvement.priority

        return unique_improvements

    def _prioritize_improvements(self, improvements: List[ImprovementArea],
                               context: CareerAnalysisContext) -> List[ImprovementArea]:
        """对改进领域进行优先级排序"""
        def sort_key(improvement):
            # 优先级分数
            priority_score = self._priority_to_value(improvement.priority)

            # 差距分数
            gap_score = improvement.gap_score

            # 时间紧急性（如果有时间约束）
            urgency_score = 1.0
            if context.time_constraint:
                if context.time_constraint == "urgent":
                    urgency_score = 1.5
                elif context.time_constraint == "normal":
                    urgency_score = 1.0
                else:
                    urgency_score = 0.8

            # 综合评分（越高越优先）
            total_score = priority_score * 3 + gap_score * 2 + urgency_score
            return total_score

        return sorted(improvements, key=sort_key, reverse=True)

    def _priority_to_value(self, priority: str) -> float:
        """将优先级转换为数值"""
        mapping = {"high": 3.0, "medium": 2.0, "low": 1.0}
        return mapping.get(priority, 1.0)

    def _get_dimension_display_name(self, dimension: str) -> str:
        """获取维度的显示名称"""
        name_mapping = {
            "completeness": "内容完整性",
            "clarity": "逻辑清晰度",
            "data_driven": "数据驱动思维",
            "technical": "技术理解深度",
            "product": "产品思维"
        }
        return name_mapping.get(dimension, dimension)

    def _generate_gap_analysis(self, dimension: str, stats: Dict) -> str:
        """生成差距分析"""
        avg_score = stats.get("average", 0)
        std_score = stats.get("std", 0)
        min_score = stats.get("min", 0)
        max_score = stats.get("max", 0)

        analysis_parts = []

        if avg_score < 5.0:
            analysis_parts.append("该维度表现明显不足")
        elif avg_score < 6.5:
            analysis_parts.append("该维度表现有待提升")
        else:
            analysis_parts.append("该维度表现尚可进一步优化")

        if std_score > 1.0:
            analysis_parts.append("表现波动较大，稳定性需要加强")

        if max_score - min_score > 2.0:
            analysis_parts.append("最佳表现与最差表现差距明显")

        if avg_score < 6.0:
            analysis_parts.append("需要系统性的学习和练习")

        return "，".join(analysis_parts) + "。"

    def _generate_improvement_actions(self, dimension: str, current_level: float) -> List[str]:
        """生成改进行动"""
        base_actions = {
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

        actions = base_actions.get(dimension, ["持续学习和实践"])

        # 根据当前水平调整建议
        if current_level < 5.0:
            # 基础薄弱，需要从基础开始
            actions.insert(0, f"重点学习{self._get_dimension_display_name(dimension)}的基础知识")
        elif current_level < 7.0:
            # 中等水平，需要提升应用能力
            actions.append(f"加强{self._get_dimension_display_name(dimension)}的实战应用")

        return actions

    def _generate_trend_based_actions(self, dimension: str, trend) -> List[str]:
        """生成基于趋势的改进行动"""
        actions = self._generate_improvement_actions(dimension, sum(trend.scores) / len(trend.scores) if trend.scores else 0)

        # 针对趋势问题添加特定建议
        if trend.trend_direction == "declining":
            actions.insert(0, "重点关注并逆转下降趋势")
            actions.append("分析导致表现下降的原因并制定针对性对策")

        return actions

    def _get_learning_resources_for_dimension(self, dimension: str) -> List[Dict[str, str]]:
        """获取维度相关的学习资源"""
        resources_map = {
            "completeness": [
                {"title": "STAR面试法则详解", "type": "article", "difficulty": "beginner"},
                {"title": "结构化表达训练", "type": "course", "difficulty": "intermediate"},
                {"title": "麦肯锡金字塔原理", "type": "book", "difficulty": "intermediate"}
            ],
            "clarity": [
                {"title": "逻辑思维训练", "type": "course", "difficulty": "intermediate"},
                {"title": "演讲与口才", "type": "video", "difficulty": "beginner"},
                {"title": "批判性思维", "type": "book", "difficulty": "advanced"}
            ],
            "data_driven": [
                {"title": "数据分析基础", "type": "course", "difficulty": "beginner"},
                {"title": "SQL必知必会", "type": "book", "difficulty": "beginner"},
                {"title": "数据驱动决策", "type": "article", "difficulty": "intermediate"}
            ],
            "technical": [
                {"title": "AI产品经理技术指南", "type": "book", "difficulty": "intermediate"},
                {"title": "技术架构之美", "type": "book", "difficulty": "advanced"},
                {"title": "RAG技术实战", "type": "course", "difficulty": "advanced"}
            ],
            "product": [
                {"title": "启示录：打造用户喜爱的产品", "type": "book", "difficulty": "intermediate"},
                {"title": "用户体验要素", "type": "book", "difficulty": "beginner"},
                {"title": "精益创业", "type": "book", "difficulty": "intermediate"}
            ]
        }

        return resources_map.get(dimension, [])

    def _estimate_timeline_for_dimension(self, dimension: str, gap_score: float) -> str:
        """估算改进时间"""
        if gap_score >= 2.5:
            return "3-6个月"
        elif gap_score >= 1.5:
            return "1-3个月"
        elif gap_score >= 0.8:
            return "2-4周"
        else:
            return "1-2周"

    def _generate_success_metrics(self, dimension: str) -> List[str]:
        """生成成功指标"""
        base_metrics = {
            "completeness": [
                "回答问题时涵盖背景、任务、行动、结果四个要素",
                "能够在3分钟内完整阐述一个项目经历",
                "回答的字数控制在200-400字之间"
            ],
            "clarity": [
                "使用逻辑连接词组织回答结构",
                "能够清晰表达复杂概念",
                "回答思路清晰，层次分明"
            ],
            "data_driven": [
                "在回答中引用具体数据支撑观点",
                "能够分析数据的含义和影响",
                "展示基于数据的决策过程"
            ],
            "technical": [
                "能够解释技术原理和设计思路",
                "理解技术选型的权衡因素",
                "能够讨论技术实现细节"
            ],
            "product": [
                "从用户角度思考产品设计",
                "平衡技术可行性和商业价值",
                "展示对产品商业模式的理解"
            ]
        }

        return base_metrics.get(dimension, ["在相关维度有明显提升"])


class ActionPlanGenerator:
    """行动计划生成器"""

    def __init__(self):
        self.logger = get_logger(f"{__name__}.ActionPlanGenerator")

    async def generate_action_plan(self, improvement_areas: List[ImprovementArea],
                                 context: CareerAnalysisContext) -> List[ActionPlan]:
        """生成行动计划"""
        try:
            action_plans = []

            for improvement_area in improvement_areas:
                # 将每个改进领域分解为具体行动
                area_actions = await self._generate_actions_for_area(improvement_area, context)
                action_plans.extend(area_actions)

            # 分配优先级和依赖关系
            prioritized_actions = self._prioritize_actions(action_plans)

            # 生成里程碑
            actions_with_milestones = self._add_milestones(prioritized_actions)

            return actions_with_milestones

        except Exception as e:
            self.logger.error(f"Action plan generation failed: {str(e)}")
            return []

    async def _generate_actions_for_area(self, improvement_area: ImprovementArea,
                                       context: CareerAnalysisContext) -> List[ActionPlan]:
        """为特定改进领域生成行动"""
        actions = []
        base_id = improvement_area.area.replace(" ", "_")

        # 学习类行动
        learning_actions = self._generate_learning_actions(improvement_area, base_id)
        actions.extend(learning_actions)

        # 练习类行动
        practice_actions = self._generate_practice_actions(improvement_area, base_id)
        actions.extend(practice_actions)

        # 应用类行动
        application_actions = self._generate_application_actions(improvement_area, base_id)
        actions.extend(application_actions)

        return actions

    def _generate_learning_actions(self, improvement_area: ImprovementArea, base_id: str) -> List[ActionPlan]:
        """生成学习类行动"""
        actions = []
        resources = improvement_area.learning_resources

        for i, resource in enumerate(resources[:3]):  # 最多推荐3个资源
            action = ActionPlan(
                action_id=f"{base_id}_learn_{i+1}",
                title=f"学习：{resource['title']}",
                description=f"通过{resource['type']}学习{improvement_area.area}相关知识",
                category="学习",
                priority=self._map_priority_to_action_priority(improvement_area.priority),
                difficulty=self._map_difficulty(resource['difficulty']),
                estimated_time=self._estimate_learning_time(resource),
                resources=[resource['title']],
                success_criteria=[
                    f"完成{resource['title']}的学习",
                    f"能够总结{improvement_area.area}的关键要点"
                ],
                milestones=[
                    {
                        "title": "完成50%",
                        "description": f"完成{resource['title']}的一半内容",
                        "estimated_date": (datetime.now() + timedelta(days=7)).isoformat()
                    },
                    {
                        "title": "完成100%",
                        "description": f"完成{resource['title']}的全部内容",
                        "estimated_date": (datetime.now() + timedelta(days=14)).isoformat()
                    }
                ]
            )
            actions.append(action)

        return actions

    def _generate_practice_actions(self, improvement_area: ImprovementArea, base_id: str) -> List[ActionPlan]:
        """生成练习类行动"""
        actions = []

        # 模拟面试练习
        mock_interview = ActionPlan(
            action_id=f"{base_id}_practice_mock",
            title=f"模拟面试练习：{improvement_area.area}",
            description=f"针对{improvement_area.area}进行专项模拟面试练习",
            category="练习",
            priority=self._map_priority_to_action_priority(improvement_area.priority),
            difficulty="intermediate",
            estimated_time="每周2-3次，每次1小时",
            resources=["模拟面试伙伴", "录音设备", "面试问题库"],
            success_criteria=[
                f"在{improvement_area.area}相关问题得分达到{improvement_area.target_level:.1f}分",
                "能够自信回答相关问题"
            ],
            milestones=[
                {
                    "title": "首次练习",
                    "description": "完成第一次专项练习",
                    "estimated_date": (datetime.now() + timedelta(days=3)).isoformat()
                },
                {
                    "title": "持续改进",
                    "description": "完成5次练习，看到明显进步",
                    "estimated_date": (datetime.now() + timedelta(days=21)).isoformat()
                }
            ]
        )
        actions.append(mock_interview)

        # 自我反思练习
        reflection = ActionPlan(
            action_id=f"{base_id}_practice_reflection",
            title=f"自我反思：{improvement_area.area}",
            description=f"定期反思{improvement_area.area}的进步和不足",
            category="练习",
            priority="medium",
            difficulty="beginner",
            estimated_time="每周30分钟",
            resources=["反思日志", "进步记录表"],
            success_criteria=[
                "建立持续反思的习惯",
                "能够识别进步和不足"
            ],
            milestones=[
                {
                    "title": "建立习惯",
                    "description": "连续3周进行反思",
                    "estimated_date": (datetime.now() + timedelta(days=21)).isoformat()
                }
            ]
        )
        actions.append(reflection)

        return actions

    def _generate_application_actions(self, improvement_area: ImprovementArea, base_id: str) -> List[ActionPlan]:
        """生成应用类行动"""
        actions = []

        # 实际项目应用
        if improvement_area.area in ["技术理解深度", "产品思维"]:
            project_application = ActionPlan(
                action_id=f"{base_id}_apply_project",
                title=f"项目应用：{improvement_area.area}",
                description=f"在实际项目中应用{improvement_area.area}相关技能",
                category="应用",
                priority="medium",
                difficulty="advanced",
                estimated_time="根据项目需要",
                resources=["实际项目", "团队协作"],
                success_criteria=[
                    f"在项目成功应用{improvement_area.area}技能",
                    "获得团队或领导的正面反馈"
                ],
                milestones=[
                    {
                        "title": "识别机会",
                        "description": "在当前项目中找到应用机会",
                        "estimated_date": (datetime.now() + timedelta(days=7)).isoformat()
                    },
                    {
                        "title": "成功应用",
                        "description": "完成技能应用并取得效果",
                        "estimated_date": (datetime.now() + timedelta(days=30)).isoformat()
                    }
                ]
            )
            actions.append(project_application)

        # 知识分享
        knowledge_sharing = ActionPlan(
            action_id=f"{base_id}_apply_sharing",
            title=f"知识分享：{improvement_area.area}",
            description=f"通过分享巩固{improvement_area.area}的学习成果",
            category="应用",
            priority="low",
            difficulty="intermediate",
            estimated_time="准备2-3小时，分享1小时",
            resources=["分享材料", "听众"],
            success_criteria=[
                f"完成{improvement_area.area}的知识分享",
                "获得听众的正面反馈"
            ],
            milestones=[
                {
                    "title": "准备分享",
                    "description": "完成分享材料准备",
                    "estimated_date": (datetime.now() + timedelta(days=14)).isoformat()
                },
                {
                    "title": "完成分享",
                    "description": "成功进行知识分享",
                    "estimated_date": (datetime.now() + timedelta(days=21)).isoformat()
                }
            ]
        )
        actions.append(knowledge_sharing)

        return actions

    def _map_priority_to_action_priority(self, improvement_priority: str) -> str:
        """将改进优先级映射为行动优先级"""
        mapping = {
            "high": "high",
            "medium": "medium",
            "low": "medium"  # 即使改进优先级低，行动也应该保持中等优先级
        }
        return mapping.get(improvement_priority, "medium")

    def _map_difficulty(self, resource_difficulty: str) -> str:
        """映射难度级别"""
        return resource_difficulty

    def _estimate_learning_time(self, resource: Dict[str, str]) -> str:
        """估算学习时间"""
        difficulty = resource.get("difficulty", "intermediate")
        resource_type = resource.get("type", "course")

        time_mapping = {
            ("beginner", "article"): "2-3小时",
            ("beginner", "video"): "1-2小时",
            ("beginner", "book"): "5-10小时",
            ("beginner", "course"): "3-5小时",
            ("intermediate", "article"): "3-4小时",
            ("intermediate", "video"): "2-3小时",
            ("intermediate", "book"): "10-20小时",
            ("intermediate", "course"): "8-15小时",
            ("advanced", "article"): "4-6小时",
            ("advanced", "video"): "3-4小时",
            ("advanced", "book"): "20-30小时",
            ("advanced", "course"): "15-25小时"
        }

        return time_mapping.get((difficulty, resource_type), "5-10小时")

    def _prioritize_actions(self, actions: List[ActionPlan]) -> List[ActionPlan]:
        """对行动进行优先级排序"""
        def sort_key(action):
            priority_values = {"high": 3, "medium": 2, "low": 1}
            difficulty_values = {"beginner": 3, "intermediate": 2, "advanced": 1}

            # 优先级高的排前面，难度低的排前面（容易实现）
            return (
                priority_values.get(action.priority, 1),
                difficulty_values.get(action.difficulty, 1)
            )

        return sorted(actions, key=sort_key, reverse=True)

    def _add_milestones(self, actions: List[ActionPlan]) -> List[ActionPlan]:
        """为行动添加里程碑"""
        # 这里可以添加更复杂的里程碑逻辑
        # 目前已经在生成行动时添加了基本里程碑
        return actions


class LearningRecommendationService:
    """学习推荐服务"""

    def __init__(self):
        self.logger = get_logger(f"{__name__}.LearningRecommendationService")

    async def generate_learning_recommendations(self, improvement_areas: List[ImprovementArea],
                                              context: CareerAnalysisContext) -> Dict[str, List[LearningResource]]:
        """生成学习推荐"""
        try:
            learning_roadmap = {}

            for improvement_area in improvement_areas:
                # 生成该领域的学习路线
                area_resources = await self._generate_area_roadmap(improvement_area, context)
                learning_roadmap[improvement_area.area] = area_resources

            # 生成通用推荐资源
            general_resources = await self._generate_general_recommendations(context)

            if general_resources:
                learning_roadmap["通用技能"] = general_resources

            return learning_roadmap

        except Exception as e:
            self.logger.error(f"Learning recommendation generation failed: {str(e)}")
            return {}

    async def _generate_area_roadmap(self, improvement_area: ImprovementArea,
                                   context: CareerAnalysisContext) -> List[LearningResource]:
        """生成特定领域的学习路线"""
        resources = []

        # 基础资源（如果当前水平较低）
        if improvement_area.current_level < 6.0:
            basic_resources = self._get_basic_resources(improvement_area.area)
            resources.extend(basic_resources)

        # 进阶资源
        intermediate_resources = self._get_intermediate_resources(improvement_area.area)
        resources.extend(intermediate_resources)

        # 高级资源（如果目标较高）
        if improvement_area.target_level > 8.0:
            advanced_resources = self._get_advanced_resources(improvement_area.area)
            resources.extend(advanced_resources)

        # 根据学习偏好调整
        if context.learning_preference:
            resources = self._filter_by_learning_preference(resources, context.learning_preference)

        return resources

    async def _generate_general_recommendations(self, context: CareerAnalysisContext) -> List[LearningResource]:
        """生成通用推荐资源"""
        general_resources = [
            LearningResource(
                title="面试技巧宝典",
                description="全面的面试技巧和策略指南",
                resource_type="book",
                difficulty_level="intermediate",
                duration="10-15小时",
                tags=["面试", "技巧", "求职"],
                learning_objectives=["掌握面试技巧", "提升面试成功率"]
            ),
            LearningResource(
                title="产品经理必备技能",
                description="产品经理核心技能全面提升",
                resource_type="course",
                difficulty_level="intermediate",
                duration="20-25小时",
                tags=["产品经理", "技能", "职业发展"],
                learning_objectives=["全面了解产品经理技能", "制定个人提升计划"]
            ),
            LearningResource(
                title="AI产品经理实战指南",
                description="AI时代产品经理的实战手册",
                resource_type="book",
                difficulty_level="advanced",
                duration="15-20小时",
                tags=["AI", "产品经理", "实战"],
                learning_objectives=["了解AI产品特点", "掌握AI产品管理方法"]
            )
        ]

        return general_resources

    def _get_basic_resources(self, area: str) -> List[LearningResource]:
        """获取基础资源"""
        basic_resources_map = {
            "内容完整性": [
                LearningResource(
                    title="STAR面试法则入门",
                    description="学习STAR法则的基本概念和应用",
                    resource_type="article",
                    difficulty_level="beginner",
                    duration="2-3小时",
                    tags=["STAR", "面试", "结构化表达"]
                )
            ],
            "逻辑清晰度": [
                LearningResource(
                    title="逻辑思维基础",
                    description="培养基本逻辑思维能力",
                    resource_type="video",
                    difficulty_level="beginner",
                    duration="1-2小时",
                    tags=["逻辑思维", "清晰表达"]
                )
            ],
            "数据驱动思维": [
                LearningResource(
                    title="数据分析入门",
                    description="数据分析基础知识介绍",
                    resource_type="course",
                    difficulty_level="beginner",
                    duration="5-8小时",
                    tags=["数据分析", "基础", "入门"]
                )
            ],
            "技术理解深度": [
                LearningResource(
                    title="技术概念扫盲",
                    description="产品经理需要了解的技术概念",
                    resource_type="article",
                    difficulty_level="beginner",
                    duration="3-4小时",
                    tags=["技术", "产品经理", "概念"]
                )
            ],
            "产品思维": [
                LearningResource(
                    title="产品思维启蒙",
                    description="产品经理思维方式培养",
                    resource_type="book",
                    difficulty_level="beginner",
                    duration="8-12小时",
                    tags=["产品思维", "启蒙", "基础"]
                )
            ]
        }

        return basic_resources_map.get(area, [])

    def _get_intermediate_resources(self, area: str) -> List[LearningResource]:
        """获取进阶资源"""
        intermediate_resources_map = {
            "内容完整性": [
                LearningResource(
                    title="结构化表达进阶",
                    description="提升表达的结构性和说服力",
                    resource_type="course",
                    difficulty_level="intermediate",
                    duration="6-8小时",
                    tags=["结构化表达", "进阶", "说服力"]
                )
            ],
            "逻辑清晰度": [
                LearningResource(
                    title="金字塔原理实践",
                    description="深入学习金字塔原理的应用",
                    resource_type="book",
                    difficulty_level="intermediate",
                    duration="10-15小时",
                    tags=["金字塔原理", "实践", "应用"]
                )
            ],
            "数据驱动思维": [
                LearningResource(
                    title="数据驱动决策",
                    description="学习如何用数据指导决策",
                    resource_type="course",
                    difficulty_level="intermediate",
                    duration="8-12小时",
                    tags=["数据驱动", "决策", "实践"]
                )
            ],
            "技术理解深度": [
                LearningResource(
                    title="技术架构详解",
                    description="深入理解技术架构设计",
                    resource_type="course",
                    difficulty_level="intermediate",
                    duration="15-20小时",
                    tags=["技术架构", "深入理解", "设计"]
                )
            ],
            "产品思维": [
                LearningResource(
                    title="产品方法论",
                    description="系统学习产品设计方法论",
                    resource_type="course",
                    difficulty_level="intermediate",
                    duration="12-18小时",
                    tags=["产品方法论", "系统学习", "实践"]
                )
            ]
        }

        return intermediate_resources_map.get(area, [])

    def _get_advanced_resources(self, area: str) -> List[LearningResource]:
        """获取高级资源"""
        advanced_resources_map = {
            "内容完整性": [
                LearningResource(
                    title="高级沟通技巧",
                    description="职场高级沟通和表达技巧",
                    resource_type="course",
                    difficulty_level="advanced",
                    duration="8-10小时",
                    tags=["沟通技巧", "高级", "职场"]
                )
            ],
            "逻辑清晰度": [
                LearningResource(
                    title="批判性思维",
                    description="培养深度思考和批判性分析能力",
                    resource_type="book",
                    difficulty_level="advanced",
                    duration="15-20小时",
                    tags=["批判性思维", "深度思考", "分析"]
                )
            ],
            "数据驱动思维": [
                LearningResource(
                    title="高级数据分析",
                    description="复杂数据分析技术",
                    resource_type="course",
                    difficulty_level="advanced",
                    duration="20-25小时",
                    tags=["高级数据分析", "复杂技术", "专业"]
                )
            ],
            "技术理解深度": [
                LearningResource(
                    title="AI技术前沿",
                    description="了解最新AI技术发展趋势",
                    resource_type="course",
                    difficulty_level="advanced",
                    duration="25-30小时",
                    tags=["AI技术", "前沿", "趋势"]
                )
            ],
            "产品思维": [
                LearningResource(
                    title="产品战略思维",
                    description="培养产品层面的战略思考能力",
                    resource_type="book",
                    difficulty_level="advanced",
                    duration="18-25小时",
                    tags=["产品战略", "思维", "高级"]
                )
            ]
        }

        return advanced_resources_map.get(area, [])

    def _filter_by_learning_preference(self, resources: List[LearningResource],
                                      preference: str) -> List[LearningResource]:
        """根据学习偏好过滤资源"""
        if preference == "visual":
            # 偏好视觉学习
            return [r for r in resources if r.resource_type in ["video", "course"]]
        elif preference == "reading":
            # 偏好阅读学习
            return [r for r in resources if r.resource_type in ["book", "article"]]
        elif preference == "practical":
            # 偏好实践学习
            return [r for r in resources if r.resource_type in ["course", "workshop"]]
        else:
            # 返回所有资源
            return resources


class ImprovementPlanningService:
    """改进规划服务主类"""

    def __init__(self):
        self.improvement_analyzer = ImprovementAreaAnalyzer()
        self.action_plan_generator = ActionPlanGenerator()
        self.learning_recommendation_service = LearningRecommendationService()
        self.logger = get_logger(__name__)

    async def generate_comprehensive_improvement_plan(self,
                                                     improvement_areas: List[ImprovementArea],
                                                     context: CareerAnalysisContext) -> Dict[str, Any]:
        """生成综合改进计划"""
        try:
            self.logger.info("Starting comprehensive improvement plan generation")

            # 生成行动计划
            action_plan = await self.action_plan_generator.generate_action_plan(improvement_areas, context)

            # 生成学习推荐
            learning_roadmap = await self.learning_recommendation_service.generate_learning_recommendations(
                improvement_areas, context
            )

            # 生成时间规划
            timeline_plan = self._generate_timeline_plan(action_plan, improvement_areas)

            # 生成里程碑
            milestones = self._generate_major_milestones(improvement_areas, action_plan)

            # 整合计划
            improvement_plan = {
                "improvement_areas": [area.dict() for area in improvement_areas],
                "action_plan": [action.dict() for action in action_plan],
                "learning_roadmap": {
                    area: [resource.dict() for resource in resources]
                    for area, resources in learning_roadmap.items()
                },
                "timeline_plan": timeline_plan,
                "milestones": milestones,
                "plan_metadata": {
                    "total_actions": len(action_plan),
                    "estimated_total_time": self._calculate_total_time(action_plan),
                    "focus_areas": len(improvement_areas),
                    "plan_generated_at": datetime.now().isoformat()
                }
            }

            self.logger.info("Comprehensive improvement plan generated successfully")
            return improvement_plan

        except Exception as e:
            self.logger.error(f"Improvement plan generation failed: {str(e)}")
            raise

    def _generate_timeline_plan(self, action_plan: List[ActionPlan],
                               improvement_areas: List[ImprovementArea]) -> Dict[str, List[str]]:
        """生成时间规划"""
        timeline = {
            "immediate_actions": [],
            "short_term_goals": [],
            "medium_term_goals": [],
            "long_term_goals": []
        }

        # 立即行动（1周内）
        immediate_actions = [
            action.title for action in action_plan
            if action.priority == "high" and action.difficulty in ["beginner", "intermediate"]
        ][:5]  # 最多5个立即行动

        # 短期目标（1个月）
        short_term_goals = [
            f"完成{area.area}的基础学习"
            for area in improvement_areas
            if area.priority in ["high", "medium"]
        ]

        # 中期目标（3个月）
        medium_term_goals = [
            f"在{area.area}维度达到{area.target_level:.1f}分"
            for area in improvement_areas
            if area.priority == "high"
        ]

        # 长期目标（6个月）
        long_term_goals = [
            "全面达到目标职位要求",
            "具备竞争力强的产品经理能力"
        ]

        timeline["immediate_actions"] = immediate_actions
        timeline["short_term_goals"] = short_term_goals
        timeline["medium_term_goals"] = medium_term_goals
        timeline["long_term_goals"] = long_term_goals

        return timeline

    def _generate_major_milestones(self, improvement_areas: List[ImprovementArea],
                                 action_plan: List[ActionPlan]) -> List[Dict[str, Any]]:
        """生成主要里程碑"""
        milestones = []

        # 基础学习完成里程碑
        basic_learning_milestone = {
            "title": "基础学习完成",
            "description": "完成所有优先级高的基础学习任务",
            "target_date": (datetime.now() + timedelta(days=30)).isoformat(),
            "success_criteria": [
                "完成至少3个基础学习资源",
                "通过基础知识点测试"
            ]
        }
        milestones.append(basic_learning_milestone)

        # 实践能力提升里程碑
        practice_milestone = {
            "title": "实践能力提升",
            "description": "通过练习显著提升实践能力",
            "target_date": (datetime.now() + timedelta(days=60)).isoformat(),
            "success_criteria": [
                "完成10次以上模拟面试练习",
                "在重点领域得分提升2分以上"
            ]
        }
        milestones.append(practice_milestone)

        # 综合能力达标里程碑
        comprehensive_milestone = {
            "title": "综合能力达标",
            "description": "全面达到目标职位能力要求",
            "target_date": (datetime.now() + timedelta(days=90)).isoformat(),
            "success_criteria": [
                "所有改进领域达到目标水平",
                "能够自信应对各类面试问题"
            ]
        }
        milestones.append(comprehensive_milestone)

        return milestones

    def _calculate_total_time(self, action_plan: List[ActionPlan]) -> str:
        """计算总预估时间"""
        total_hours = 0

        for action in action_plan:
            time_str = action.estimated_time
            # 提取数字并计算时间
            import re
            numbers = re.findall(r'\d+', time_str)
            if numbers:
                # 取第一个数字作为小时数
                total_hours += int(numbers[0])

        if total_hours < 20:
            return "少于20小时"
        elif total_hours < 50:
            return f"约{total_hours}小时"
        elif total_hours < 100:
            return f"约{total_hours}小时（1-2周全职学习）"
        else:
            return f"约{total_hours}小时（3-4周全职学习）"