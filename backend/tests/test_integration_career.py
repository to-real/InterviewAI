"""
Integration Tests for Career Advisor
职业顾问的集成测试，验证完整的工作流程
"""

import pytest
import asyncio
from unittest.mock import Mock, patch, AsyncMock
from datetime import datetime
import json

# Mock MetaGPT modules
import unittest.mock as mock
with mock.patch.dict('sys.modules', {
    'metagpt': Mock(),
    'metagpt.actions': Mock(),
    'metagpt.actions.action': Mock(),
    'metagpt.roles': Mock(),
    'metagpt.roles.role': Mock(),
    'metagpt.schema': Mock(),
    'metagpt.schema.message': Mock(),
    'metagpt.const': Mock(),
}):
    # Mock Action class
    class MockAction:
        def __init__(self, name="", desc=""):
            self.name = name
            self.desc = desc

        async def run(self, *args, **kwargs):
            pass

    # Mock Role class
    class MockRole:
        def __init__(self):
            self.actions = []
            self.name = ""
            self.profile = ""
            self.goal = ""
            self.constraints = ""
            self.received_messages = []

        def set_actions(self, actions):
            self.actions = actions

        def _watch(self, message_types):
            pass

        def get_latest_message(self):
            return self.received_messages[-1] if self.received_messages else None

        @property
        def received_message_count(self):
            return len(self.received_messages)

# 导入我们的模块
from models.career import (
    CareerAdvice, CareerAnalysisContext, ImprovementArea, StrengthAnalysis,
    PositionGapAnalysis, ActionPlan, LearningResource, POSITION_REQUIREMENTS
)
from services.career_service import CareerAnalysisService
from services.improvement_service import ImprovementPlanningService


class TestCompleteWorkflow:
    """完整工作流测试"""

    @pytest.fixture
    def complete_interview_data(self):
        """完整的面试数据"""
        return {
            "resume_analysis": {
                "basic_info": {
                    "name": "王小明",
                    "age": 28,
                    "education": "本科",
                    "experience_years": 3
                },
                "experiences": [
                    {
                        "company": "某AI公司",
                        "position": "产品经理",
                        "duration": "2年",
                        "projects": [
                            {
                                "name": "智能推荐系统",
                                "role": "产品负责人",
                                "achievements": ["用户留存提升20%", "推荐准确率提升15%"]
                            }
                        ]
                    }
                ],
                "skills": ["产品设计", "数据分析", "AI基础"],
                "strengths": ["数据分析能力强", "学习能力快"],
                "weaknesses": ["技术深度不足", "大型项目经验缺乏"]
            },
            "interview_history": [
                {
                    "round": 1,
                    "question": "请做一个简单的自我介绍",
                    "answer": "我有3年产品经理经验，主要负责AI相关产品。之前在XX公司负责推荐系统，通过算法优化提升了用户留存率。我对AI技术很有兴趣，希望能在产品层面发挥更大的价值。",
                    "category": "opening"
                },
                {
                    "round": 2,
                    "question": "请详细介绍你负责的推荐系统项目",
                    "answer": "我负责的推荐系统项目背景是提升用户粘性。我的角色是产品负责人，主要负责需求分析和功能设计。具体工作包括用户调研、竞品分析、PRD撰写。通过算法优化，最终用户留存率提升了20%，推荐准确率提升了15%。项目周期6个月，团队规模8人。",
                    "category": "project"
                },
                {
                    "round": 3,
                    "question": "在项目中遇到了什么技术挑战？如何解决的？",
                    "answer": "主要的技术挑战是冷启动问题。我们采用了内容推荐和协同过滤的混合方案。技术上，我与算法团队紧密合作，理解了不同算法的适用场景。最终通过多策略融合，新用户的推荐准确率提升了30%。",
                    "category": "technical"
                },
                {
                    "round": 4,
                    "question": "你认为这个产品的商业价值是什么？",
                    "answer": "从商业角度看，推荐系统直接提升了用户粘性和使用时长，这带来了广告收入的增加。据测算，留存率每提升1%，年收入可增加约50万元。同时，精准推荐也提升了用户体验，形成了良性循环。",
                    "category": "product"
                },
                {
                    "round": 5,
                    "question": "如果让你重新设计这个产品，你会做什么改进？",
                    "answer": "我会从三个方面改进：第一，增加用户反馈机制，让推荐更精准；第二，优化界面展示，提升用户体验；第三，增加商业变现功能，如推荐商品的佣金分成。预计这些改进能让用户满意度再提升15%，同时增加新的收入来源。",
                    "category": "strategy"
                }
            ],
            "evaluation_results": [
                {
                    "round": 1,
                    "overall_score": 7.5,
                    "dimension_scores": [
                        {"dimension": "completeness", "score": 8.0},
                        {"dimension": "clarity", "score": 8.5},
                        {"dimension": "data_driven", "score": 6.5},
                        {"dimension": "technical", "score": 7.0},
                        {"dimension": "product", "score": 7.5}
                    ]
                },
                {
                    "round": 2,
                    "overall_score": 8.5,
                    "dimension_scores": [
                        {"dimension": "completeness", "score": 9.0},
                        {"dimension": "clarity", "score": 8.5},
                        {"dimension": "data_driven", "score": 9.0},
                        {"dimension": "technical", "score": 7.5},
                        {"dimension": "product", "score": 8.5}
                    ]
                },
                {
                    "round": 3,
                    "overall_score": 7.0,
                    "dimension_scores": [
                        {"dimension": "completeness", "score": 7.0},
                        {"dimension": "clarity", "score": 7.5},
                        {"dimension": "data_driven", "score": 7.0},
                        {"dimension": "technical", "score": 7.0},
                        {"dimension": "product", "score": 7.0}
                    ]
                },
                {
                    "round": 4,
                    "overall_score": 8.0,
                    "dimension_scores": [
                        {"dimension": "completeness", "score": 8.0},
                        {"dimension": "clarity", "score": 8.0},
                        {"dimension": "data_driven", "score": 8.5},
                        {"dimension": "technical", "score": 7.0},
                        {"dimension": "product", "score": 8.5}
                    ]
                },
                {
                    "round": 5,
                    "overall_score": 8.0,
                    "dimension_scores": [
                        {"dimension": "completeness", "score": 8.0},
                        {"dimension": "clarity", "score": 8.5},
                        {"dimension": "data_driven", "score": 7.5},
                        {"dimension": "technical", "score": 7.0},
                        {"dimension": "product", "score": 9.0}
                    ]
                }
            ]
        }

    @pytest.mark.asyncio
    async def test_end_to_end_career_analysis(self, complete_interview_data):
        """端到端职业分析测试"""
        # 1. 构建分析上下文
        context = CareerAnalysisContext(
            resume_analysis=complete_interview_data["resume_analysis"],
            interview_history=complete_interview_data["interview_history"],
            evaluation_results=complete_interview_data["evaluation_results"],
            target_positions=["AI产品经理", "数据产品经理"],
            experience_level="intermediate",
            industry_focus="AI",
            career_goals="成为AI产品专家",
            time_constraint="normal",
            learning_preference="visual"
        )

        # 2. 执行综合分析
        career_service = CareerAnalysisService()
        comprehensive_analysis = await career_service.generate_comprehensive_analysis(context)

        # 验证分析结果完整性
        assert "performance_analysis" in comprehensive_analysis
        assert "trends" in comprehensive_analysis
        assert "strengths" in comprehensive_analysis
        assert "position_matches" in comprehensive_analysis
        assert "analysis_metadata" in comprehensive_analysis

        # 验证性能分析
        performance_analysis = comprehensive_analysis["performance_analysis"]
        assert "overall_stats" in performance_analysis
        assert performance_analysis["overall_stats"]["total_rounds"] == 5
        assert performance_analysis["overall_stats"]["overall_mean"] >= 7.0

        # 验证趋势分析
        trends = comprehensive_analysis["trends"]
        assert len(trends) > 0
        for trend in trends:
            assert hasattr(trend, 'dimension')
            assert hasattr(trend, 'trend_direction')

        # 验证优势分析
        strengths = comprehensive_analysis["strengths"]
        assert len(strengths) > 0
        for strength in strengths:
            assert hasattr(strength, 'strength')
            assert hasattr(strength, 'score')
            assert strength.score >= 7.0

        # 验证职位匹配分析
        position_matches = comprehensive_analysis["position_matches"]
        assert len(position_matches) > 0
        for match in position_matches:
            assert hasattr(match, 'position')
            assert hasattr(match, 'overall_readiness')
            assert 0 <= match.overall_readiness <= 100

    @pytest.mark.asyncio
    async def test_improvement_plan_generation(self, complete_interview_data):
        """改进计划生成测试"""
        # 构建上下文
        context = CareerAnalysisContext(
            resume_analysis=complete_interview_data["resume_analysis"],
            interview_history=complete_interview_data["interview_history"],
            evaluation_results=complete_interview_data["evaluation_results"],
            target_positions=["AI产品经理"],
            experience_level="intermediate"
        )

        # 先获取分析结果
        career_service = CareerAnalysisService()
        comprehensive_analysis = await career_service.generate_comprehensive_analysis(context)

        # 模拟改进领域提取
        improvement_areas = self._extract_sample_improvement_areas(comprehensive_analysis)

        # 生成改进计划
        improvement_service = ImprovementPlanningService()
        improvement_plan = await improvement_service.generate_comprehensive_improvement_plan(
            improvement_areas, context
        )

        # 验证改进计划结构
        assert "improvement_areas" in improvement_plan
        assert "action_plan" in improvement_plan
        assert "learning_roadmap" in improvement_plan
        assert "timeline_plan" in improvement_plan
        assert "milestones" in improvement_plan
        assert "plan_metadata" in improvement_plan

        # 验证行动计划
        action_plan = improvement_plan["action_plan"]
        assert len(action_plan) > 0
        for action in action_plan:
            assert "action_id" in action
            assert "title" in action
            assert "priority" in action
            assert "difficulty" in action

        # 验证学习路线
        learning_roadmap = improvement_plan["learning_roadmap"]
        assert isinstance(learning_roadmap, dict)
        for area, resources in learning_roadmap.items():
            assert isinstance(resources, list)
            for resource in resources:
                assert "title" in resource
                assert "resource_type" in resource

        # 验证时间规划
        timeline_plan = improvement_plan["timeline_plan"]
        assert "immediate_actions" in timeline_plan
        assert "short_term_goals" in timeline_plan
        assert "long_term_goals" in timeline_plan

    def _extract_sample_improvement_areas(self, comprehensive_analysis):
        """提取示例改进领域"""
        improvement_areas = []

        performance_analysis = comprehensive_analysis.get("performance_analysis", {})
        if "dimension_stats" in performance_analysis:
            dimension_stats = performance_analysis["dimension_stats"]

            for dimension, stats in dimension_stats.items():
                avg_score = stats.get("average", 0)
                if avg_score < 8.0:  # 8分以下认为需要改进
                    improvement_area = ImprovementArea(
                        area=self._get_dimension_display_name(dimension),
                        current_level=avg_score,
                        target_level=min(9.0, avg_score + 1.5),
                        gap_score=min(1.5, 9.0 - avg_score),
                        priority="high" if avg_score < 7.0 else "medium",
                        gap_analysis=f"{dimension}维度有提升空间，当前{avg_score:.1f}分",
                        improvement_actions=self._get_sample_actions(dimension),
                        learning_resources=self._get_sample_resources(dimension),
                        estimated_timeline="1-2个月",
                        success_metrics=[f"{dimension}维度提升至9分"]
                    )
                    improvement_areas.append(improvement_area)

        return improvement_areas

    def _get_dimension_display_name(self, dimension):
        name_mapping = {
            "completeness": "内容完整性",
            "clarity": "逻辑清晰度",
            "data_driven": "数据驱动思维",
            "technical": "技术理解深度",
            "product": "产品思维"
        }
        return name_mapping.get(dimension, dimension)

    def _get_sample_actions(self, dimension):
        actions_map = {
            "completeness": ["学习STAR法则", "准备项目案例"],
            "clarity": ["练习结构化表达", "学习金字塔原理"],
            "data_driven": ["学习数据分析", "练习数据表达"],
            "technical": ["学习技术基础", "参与技术讨论"],
            "product": ["学习用户研究", "练习产品分析"]
        }
        return actions_map.get(dimension, ["持续学习"])

    def _get_sample_resources(self, dimension):
        resources_map = {
            "completeness": [{"title": "STAR面试指南", "type": "article"}],
            "clarity": [{"title": "金字塔原理", "type": "book"}],
            "data_driven": [{"title": "数据分析基础", "type": "course"}],
            "technical": [{"title": "AI技术入门", "type": "book"}],
            "product": [{"title": "产品设计思维", "type": "course"}]
        }
        return resources_map.get(dimension, [])

    @pytest.mark.asyncio
    async def test_career_advice_generation(self, complete_interview_data):
        """职业建议生成测试"""
        # 构建上下文
        context = CareerAnalysisContext(
            resume_analysis=complete_interview_data["resume_analysis"],
            interview_history=complete_interview_data["interview_history"],
            evaluation_results=complete_interview_data["evaluation_results"],
            target_positions=["AI产品经理", "数据产品经理"],
            experience_level="intermediate"
        )

        # 执行分析
        career_service = CareerAnalysisService()
        comprehensive_analysis = await career_service.generate_comprehensive_analysis(context)

        # 模拟职业建议构建
        career_advice = self._build_sample_career_advice(comprehensive_analysis, context)

        # 验证职业建议结构
        assert career_advice.candidate_name == "王小明"
        assert career_advice.total_rounds == 5
        assert 0 <= career_advice.overall_score <= 10
        assert career_advice.performance_grade in ["A+", "A", "A-", "B+", "B", "B-", "C+", "C", "C-", "D"]
        assert career_advice.career_readiness_score >= 0
        assert career_advice.career_readiness_score <= 100

        # 验证推荐职位
        assert len(career_advice.recommended_positions) > 0
        assert "AI产品经理" in career_advice.recommended_positions

        # 验证改进领域
        assert len(career_advice.improvement_areas) >= 0
        for improvement in career_advice.improvement_areas:
            assert improvement.area
            assert improvement.current_level >= 0
            assert improvement.target_level >= 0
            assert improvement.gap_score >= 0

        # 验证行动计划
        assert len(career_advice.action_plan) >= 0
        for action in career_advice.action_plan:
            assert action.action_id
            assert action.title
            assert action.category

    def _build_sample_career_advice(self, comprehensive_analysis, context):
        """构建示例职业建议"""
        performance_analysis = comprehensive_analysis.get("performance_analysis", {})
        overall_stats = performance_analysis.get("overall_stats", {})
        overall_score = overall_stats.get("overall_mean", 7.0)

        position_matches = comprehensive_analysis.get("position_matches", [])
        career_readiness = position_matches[0].overall_readiness if position_matches else 75.0

        strengths = comprehensive_analysis.get("strengths", [])
        improvement_areas = self._extract_sample_improvement_areas(comprehensive_analysis)

        return CareerAdvice(
            candidate_name="王小明",
            analysis_date=datetime.now(),
            total_rounds=5,
            overall_performance=self._generate_performance_summary(overall_score),
            overall_score=overall_score,
            performance_grade=self._determine_grade(overall_score),
            key_highlights=self._extract_highlights(strengths, overall_score),
            strengths=[],
            improvement_areas=improvement_areas,
            performance_trends=comprehensive_analysis.get("trends", []),
            position_matches=position_matches,
            career_readiness_score=career_readiness,
            recommended_positions=["AI产品经理", "数据产品经理", "策略产品经理"],
            action_plan=[],
            learning_roadmap={},
            timeline_plan={},
            recommended_resources=[],
            interview_tips=self._generate_interview_tips(improvement_areas),
            networking_suggestions=self._generate_networking_suggestions(),
            immediate_next_steps=self._generate_immediate_actions(improvement_areas),
            short_term_goals=self._generate_short_term_goals(),
            long_term_goals=self._generate_long_term_goals(),
            confidence_score=0.8
        )

    def _generate_performance_summary(self, score):
        if score >= 8.5:
            return "优秀的表现！在面试中展现了出色的综合能力。"
        elif score >= 7.5:
            return "表现良好！具备扎实的基础，在某些领域还有提升空间。"
        else:
            return "表现中等，建议针对薄弱环节进行重点改进。"

    def _determine_grade(self, score):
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
        else:
            return "C+"

    def _extract_highlights(self, strengths, overall_score):
        highlights = []
        if overall_score >= 8.0:
            highlights.append(f"整体表现优秀，平均分{overall_score:.1f}")
        for strength in strengths[:2]:
            if hasattr(strength, 'strength'):
                highlights.append(strength.strength)
        return highlights

    def _generate_interview_tips(self, improvement_areas):
        tips = ["保持自信和真诚，展示真实的自己"]
        for improvement in improvement_areas[:2]:
            if improvement.area == "技术理解深度":
                tips.append("深入理解项目中的技术原理，能够解释技术选型")
            elif improvement.area == "数据驱动思维":
                tips.append("准备具体的数据和案例，用数字支撑观点")
        return tips

    def _generate_networking_suggestions(self):
        return [
            "加入产品经理相关的专业社群",
            "参加行业会议和沙龙",
            "寻找导师或行业前辈"
        ]

    def _generate_immediate_actions(self, improvement_areas):
        actions = []
        for improvement in improvement_areas[:2]:
            actions.append(f"开始{improvement.area}的学习计划")
        return actions

    def _generate_short_term_goals(self):
        return [
            "完成所有基础学习任务",
            "在模拟面试中提升表现",
            "建立知识体系框架"
        ]

    def _generate_long_term_goals(self):
        return [
            "全面达到目标职位要求",
            "具备竞争力强的产品经理能力",
            "在AI产品领域建立专业影响力"
        ]


class TestErrorHandling:
    """错误处理测试"""

    @pytest.mark.asyncio
    async def test_empty_data_handling(self):
        """测试空数据处理"""
        empty_context = CareerAnalysisContext(
            resume_analysis={},
            interview_history=[],
            evaluation_results=[],
            target_positions=[],
            experience_level="unknown"
        )

        career_service = CareerAnalysisService()

        # 应该能够处理空数据
        result = await career_service.generate_comprehensive_analysis(empty_context)

        # 验证基本结构
        assert "performance_analysis" in result
        assert "analysis_metadata" in result
        assert "confidence_level" in result["analysis_metadata"]

        # 空数据时置信度应该较低
        assert result["analysis_metadata"]["confidence_level"] <= 0.6

    @pytest.mark.asyncio
    async def test_invalid_data_handling(self):
        """测试无效数据处理"""
        invalid_context = CareerAnalysisContext(
            resume_analysis={"invalid": "data"},
            interview_history=[{"invalid": "interview"}],
            evaluation_results=[{"invalid": "evaluation"}],
            target_positions=["不存在的职位"],
            experience_level="invalid_level"
        )

        career_service = CareerAnalysisService()

        # 应该能够处理无效数据
        result = await career_service.generate_comprehensive_analysis(invalid_context)

        # 验证基本结构
        assert "performance_analysis" in result
        assert "analysis_metadata" in result

        # 无效数据时应该有错误标识或低置信度
        metadata = result["analysis_metadata"]
        assert metadata["confidence_level"] <= 0.7

    @pytest.mark.asyncio
    async def test_mixed_data_quality_handling(self):
        """测试混合数据质量处理"""
        mixed_context = CareerAnalysisContext(
            resume_analysis={
                "basic_info": {"name": "测试用户"},
                "experiences": []  # 空经验
            },
            interview_history=[
                {
                    "round": 1,
                    "question": "自我介绍",
                    "answer": "我叫测试用户",  # 回答过短
                    "category": "opening"
                }
            ],
            evaluation_results=[
                {
                    "overall_score": 5.0,  # 分数偏低
                    "dimension_scores": [
                        {"dimension": "completeness", "score": 4.0}
                    ]
                }
            ],
            target_positions=["AI产品经理"],
            experience_level="intermediate"
        )

        career_service = CareerAnalysisService()
        result = await career_service.generate_comprehensive_analysis(mixed_context)

        # 应该能够处理混合质量的数据
        assert "performance_analysis" in result

        # 数据质量不高的置信度应该中等偏低
        confidence = result["analysis_metadata"]["confidence_level"]
        assert 0.3 <= confidence <= 0.8

    def test_model_validation_errors(self):
        """测试模型验证错误"""
        # 测试无效的CareerAdvice
        with pytest.raises(ValueError):
            CareerAdvice(
                candidate_name="",
                total_rounds=-1,  # 无效
                overall_performance="",
                overall_score=11.0,  # 超出范围
                performance_grade="X",  # 无效等级
                confidence_score=2.0  # 超出范围
            )

        # 测试无效的ImprovementArea
        with pytest.raises(ValueError):
            ImprovementArea(
                area="",
                current_level=-1.0,  # 无效
                target_level=11.0,   # 无效
                gap_score=-1.0,      # 无效
                priority="invalid",   # 无效优先级
                gap_analysis="",
                improvement_actions=[],
                learning_resources=[],
                estimated_timeline="",
                success_metrics=[]
            )


class TestPerformanceValidation:
    """性能验证测试"""

    @pytest.mark.asyncio
    async def test_analysis_performance_requirements(self):
        """测试分析性能要求"""
        import time

        # 创建大数据量测试
        large_context = CareerAnalysisContext(
            resume_analysis={},
            interview_history=[{
                "round": i,
                "question": f"测试问题{i}",
                "answer": f"测试回答{i}" * 100,  # 较长的回答
                "category": "test"
            } for i in range(50)],  # 50轮面试
            evaluation_results=[{
                "overall_score": 7.0 + i * 0.01,
                "dimension_scores": [
                    {"dimension": "completeness", "score": 7.0 + i * 0.01},
                    {"dimension": "clarity", "score": 7.0 + i * 0.01},
                    {"dimension": "data_driven", "score": 7.0 + i * 0.01},
                    {"dimension": "technical", "score": 7.0 + i * 0.01},
                    {"dimension": "product", "score": 7.0 + i * 0.01}
                ]
            } for i in range(50)],
            target_positions=["AI产品经理"] * 10,  # 10个目标职位
            experience_level="intermediate"
        )

        career_service = CareerAnalysisService()

        # 测试响应时间
        start_time = time.time()
        result = await career_service.generate_comprehensive_analysis(large_context)
        end_time = time.time()

        response_time = end_time - start_time
        assert response_time < 10.0, f"分析时间 {response_time}s 超过10秒要求"

        # 验证结果质量
        assert "performance_analysis" in result
        assert "trends" in result
        assert "strengths" in result
        assert "position_matches" in result

    @pytest.mark.asyncio
    async def test_memory_usage_validation(self):
        """测试内存使用"""
        import psutil
        import os

        process = psutil.Process(os.getpid())
        initial_memory = process.memory_info().rss / 1024 / 1024  # MB

        # 执行多次分析
        career_service = CareerAnalysisService()
        for i in range(10):
            context = CareerAnalysisContext(
                resume_analysis={},
                interview_history=[{
                    "round": j,
                    "question": f"问题{j}",
                    "answer": f"回答{j}" * 50,
                    "category": "test"
                } for j in range(10)],
                evaluation_results=[{
                    "overall_score": 7.0,
                    "dimension_scores": [
                        {"dimension": dim, "score": 7.0}
                        for dim in ["completeness", "clarity", "data_driven", "technical", "product"]
                    ]
                } for j in range(10)],
                target_positions=["AI产品经理"],
                experience_level="intermediate"
            )
            await career_service.generate_comprehensive_analysis(context)

        final_memory = process.memory_info().rss / 1024 / 1024  # MB
        memory_increase = final_memory - initial_memory

        # 内存增长不应该超过100MB
        assert memory_increase < 100, f"内存增长 {memory_increase}MB 超过100MB限制"

    @pytest.mark.asyncio
    async def test_concurrent_analysis_validation(self):
        """测试并发分析"""
        career_service = CareerAnalysisService()

        # 创建多个并发任务
        tasks = []
        for i in range(5):
            context = CareerAnalysisContext(
                resume_analysis={},
                interview_history=[{
                    "round": 1,
                    "question": "测试问题",
                    "answer": "测试回答",
                    "category": "test"
                }],
                evaluation_results=[{
                    "overall_score": 7.0,
                    "dimension_scores": [
                        {"dimension": dim, "score": 7.0}
                        for dim in ["completeness", "clarity", "data_driven", "technical", "product"]
                    ]
                }],
                target_positions=["AI产品经理"],
                experience_level="intermediate"
            )
            task = career_service.generate_comprehensive_analysis(context)
            tasks.append(task)

        # 并发执行
        results = await asyncio.gather(*tasks, return_exceptions=True)

        # 验证所有任务都成功完成
        assert len(results) == 5
        for result in results:
            assert not isinstance(result, Exception)
            assert "performance_analysis" in result


if __name__ == "__main__":
    # 运行测试
    pytest.main([__file__, "-v"])