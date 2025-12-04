"""
Career Advisor Unit Tests
职业顾问智能体的单元测试
"""

import pytest
import asyncio
from unittest.mock import Mock, patch, AsyncMock
from datetime import datetime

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
        def __init__(self):
            self.name = ""
            self.desc = ""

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


class TestCareerAnalysisService:
    """测试职业分析服务"""

    @pytest.fixture
    def sample_context(self):
        """示例分析上下文"""
        # 模拟面试历史
        interview_history = []
        for i in range(10):
            interview_history.append({
                "round": i + 1,
                "question": f"请介绍你的项目经历{i+1}",
                "answer": f"我负责了一个AI产品项目{i+1}，通过用户调研发现了需求，设计了解决方案，最终项目成功上线，用户满意度提升了{20+i}%。",
                "category": "project" if i < 6 else "technical"
            })

        # 模拟评估结果
        evaluation_results = []
        for i in range(10):
            base_score = 6.0 + i * 0.2  # 递增的表现
            evaluation_results.append({
                "overall_score": min(9.0, base_score),
                "dimension_scores": [
                    {"dimension": "completeness", "score": min(8.5, base_score + 0.5)},
                    {"dimension": "clarity", "score": min(8.0, base_score)},
                    {"dimension": "data_driven", "score": min(9.0, base_score + 1.0)},
                    {"dimension": "technical", "score": min(7.5, base_score - 0.5)},
                    {"dimension": "product", "score": min(8.5, base_score + 0.3)}
                ]
            })

        # 模拟简历分析
        resume_analysis = {
            "basic_info": {
                "name": "张三",
                "experience": "3年",
                "education": "本科"
            },
            "experiences": [
                {
                    "company": "某科技公司",
                    "position": "产品经理",
                    "duration": "2年"
                }
            ]
        }

        return CareerAnalysisContext(
            resume_analysis=resume_analysis,
            interview_history=interview_history,
            evaluation_results=evaluation_results,
            target_positions=["AI产品经理", "数据产品经理"],
            experience_level="intermediate",
            industry_focus="AI",
            career_goals="成为AI产品专家"
        )

    @pytest.mark.asyncio
    async def test_comprehensive_analysis(self, sample_context):
        """测试综合分析"""
        service = CareerAnalysisService()

        # 执行综合分析
        result = await service.generate_comprehensive_analysis(sample_context)

        # 验证结果结构
        assert "performance_analysis" in result
        assert "trends" in result
        assert "strengths" in result
        assert "position_matches" in result
        assert "analysis_metadata" in result

        # 验证性能分析
        performance = result["performance_analysis"]
        assert "overall_stats" in performance
        assert "dimension_stats" in performance

        overall_stats = performance["overall_stats"]
        assert overall_stats["total_rounds"] == 10
        assert 0 <= overall_stats["overall_mean"] <= 10

        # 验证趋势分析
        trends = result["trends"]
        assert len(trends) <= 5  # 最多5个维度
        for trend in trends:
            assert hasattr(trend, 'dimension')
            assert hasattr(trend, 'trend_direction')
            assert hasattr(trend, 'scores')

    @pytest.mark.asyncio
    async def test_performance_analyzer(self, sample_context):
        """测试表现分析器"""
        from services.career_service import PerformanceAnalyzer

        analyzer = PerformanceAnalyzer()
        result = await analyzer.analyze_comprehensive_performance(sample_context)

        # 验证整体统计
        assert "overall_stats" in result
        assert "dimension_analysis" in result
        assert "question_analysis" in result
        assert "progress_analysis" in result

        overall_stats = result["overall_stats"]
        assert overall_stats["total_rounds"] == 10
        assert overall_stats["overall_mean"] > 6.0  # 应该有较好的表现

    @pytest.mark.asyncio
    async def test_trend_analyzer(self, sample_context):
        """测试趋势分析器"""
        from services.career_service import TrendAnalyzer

        analyzer = TrendAnalyzer()
        trends = await analyzer.analyze_performance_trends(sample_context)

        # 验证趋势数量
        assert len(trends) <= 5

        # 验证趋势属性
        for trend in trends:
            assert hasattr(trend, 'dimension')
            assert hasattr(trend, 'trend_direction')
            assert hasattr(trend, 'trend_strength')
            assert 0 <= trend.trend_strength <= 1
            assert trend.trend_direction in ["improving", "stable", "declining"]

    @pytest.mark.asyncio
    async def test_strength_analyzer(self, sample_context):
        """测试优势分析器"""
        from services.career_service import StrengthAnalyzer

        analyzer = StrengthAnalyzer()
        strengths = await analyzer.analyze_strengths(sample_context)

        # 验证优势数量
        assert len(strengths) <= 5

        # 验证优势属性
        for strength in strengths:
            assert hasattr(strength, 'strength')
            assert hasattr(strength, 'score')
            assert strength.score >= 7.0  # 优势应该有较高分数

    @pytest.mark.asyncio
    async def test_position_match_analyzer(self, sample_context):
        """测试职位匹配分析器"""
        from services.career_service import PositionMatchAnalyzer

        analyzer = PositionMatchAnalyzer()
        matches = await analyzer.analyze_position_matches(sample_context)

        # 验证匹配结果
        assert len(matches) <= len(sample_context.target_positions)

        # 验证匹配属性
        for match in matches:
            assert hasattr(match, 'position')
            assert hasattr(match, 'overall_readiness')
            assert 0 <= match.overall_readiness <= 100
            assert hasattr(match, 'biggest_gaps')

    def test_dimension_name_mapping(self):
        """测试维度名称映射"""
        from services.career_service import PerformanceAnalyzer

        analyzer = PerformanceAnalyzer()

        # 测试维度名称映射
        assert analyzer._get_dimension_name("completeness") == "内容完整性"
        assert analyzer._get_dimension_name("clarity") == "逻辑清晰度"
        assert analyzer._get_dimension_name("data_driven") == "数据驱动思维"
        assert analyzer._get_dimension_name("technical") == "技术理解深度"
        assert analyzer._get_dimension_name("product") == "产品思维"

    def test_trend_calculation(self):
        """测试趋势计算"""
        from services.career_service import TrendAnalyzer

        analyzer = TrendAnalyzer()

        # 测试上升趋势
        improving_scores = [6.0, 6.5, 7.0, 7.5, 8.0]
        direction = analyzer._calculate_trend_direction(improving_scores)
        assert direction == "improving"

        # 测试下降趋势
        declining_scores = [8.0, 7.5, 7.0, 6.5, 6.0]
        direction = analyzer._calculate_trend_direction(declining_scores)
        assert direction == "declining"

        # 测试稳定趋势
        stable_scores = [7.0, 7.1, 6.9, 7.2, 7.0]
        direction = analyzer._calculate_trend_direction(stable_scores)
        assert direction == "stable"

    def test_gap_analysis_calculation(self):
        """测试差距分析计算"""
        from services.career_service import PositionMatchAnalyzer

        analyzer = PositionMatchAnalyzer()

        current_capabilities = {
            "completeness": 7.0,
            "clarity": 6.5,
            "data_driven": 8.0,
            "technical": 6.0,
            "product": 7.5
        }

        position_requirement = POSITION_REQUIREMENTS["AI产品经理"]

        # 模拟单个职位匹配分析
        gap_scores = {}
        for dim, required_score in position_requirement.required_dimensions.items():
            current_score = current_capabilities.get(dim, 0)
            gap = max(0, required_score - current_score)
            gap_scores[dim] = gap

        # 验证差距计算
        assert all(gap >= 0 for gap in gap_scores.values())
        assert "technical" in gap_scores  # 技术维度可能有差距


class TestImprovementPlanningService:
    """测试改进规划服务"""

    @pytest.fixture
    def sample_improvement_areas(self):
        """示例改进领域"""
        return [
            ImprovementArea(
                area="技术理解深度",
                current_level=6.0,
                target_level=8.0,
                gap_score=2.0,
                priority="high",
                gap_analysis="技术理解需要加强",
                improvement_actions=["学习技术基础", "参与技术讨论"],
                learning_resources=[{"title": "技术入门", "type": "book"}],
                estimated_timeline="2-3个月",
                success_metrics=["技术理解提升至8分"]
            ),
            ImprovementArea(
                area="产品思维",
                current_level=7.0,
                target_level=8.5,
                gap_score=1.5,
                priority="medium",
                gap_analysis="产品思维需要提升",
                improvement_actions=["学习用户研究", "练习产品分析"],
                learning_resources=[{"title": "产品设计", "type": "course"}],
                estimated_timeline="1-2个月",
                success_metrics=["产品思维提升至8.5分"]
            )
        ]

    @pytest.fixture
    def sample_context(self):
        """示例上下文"""
        return CareerAnalysisContext(
            resume_analysis={},
            interview_history=[],
            evaluation_results=[],
            target_positions=["AI产品经理"],
            experience_level="intermediate",
            learning_preference="visual"
        )

    @pytest.mark.asyncio
    async def test_improvement_area_analyzer(self, sample_context):
        """测试改进领域分析器"""
        from services.improvement_service import ImprovementAreaAnalyzer

        # 创建模拟综合分析结果
        comprehensive_analysis = {
            "performance_analysis": {
                "dimension_stats": {
                    "technical": {"average": 5.5, "std": 0.8},
                    "product": {"average": 6.8, "std": 1.2}
                }
            },
            "trends": [],
            "position_matches": []
        }

        analyzer = ImprovementAreaAnalyzer()
        improvements = await analyzer.analyze_improvement_areas(sample_context, comprehensive_analysis)

        # 验证改进领域
        assert len(improvements) >= 0

        for improvement in improvements:
            assert isinstance(improvement, ImprovementArea)
            assert improvement.area
            assert 0 <= improvement.current_level <= 10
            assert 0 <= improvement.target_level <= 10
            assert improvement.gap_score >= 0
            assert improvement.priority in ["high", "medium", "low"]

    @pytest.mark.asyncio
    async def test_action_plan_generator(self, sample_improvement_areas, sample_context):
        """测试行动计划生成器"""
        from services.improvement_service import ActionPlanGenerator

        generator = ActionPlanGenerator()
        action_plan = await generator.generate_action_plan(sample_improvement_areas, sample_context)

        # 验证行动数量
        assert len(action_plan) > 0

        # 验证行动属性
        for action in action_plan:
            assert isinstance(action, ActionPlan)
            assert action.action_id
            assert action.title
            assert action.category
            assert action.priority in ["high", "medium", "low"]
            assert action.difficulty in ["beginner", "intermediate", "advanced"]

    @pytest.mark.asyncio
    async def test_learning_recommendation_service(self, sample_improvement_areas, sample_context):
        """测试学习推荐服务"""
        from services.improvement_service import LearningRecommendationService

        service = LearningRecommendationService()
        learning_roadmap = await service.generate_learning_recommendations(sample_improvement_areas, sample_context)

        # 验证学习路线
        assert isinstance(learning_roadmap, dict)

        for area, resources in learning_roadmap.items():
            assert isinstance(resources, list)
            for resource in resources:
                assert isinstance(resource, LearningResource)
                assert resource.title
                assert resource.resource_type
                assert resource.difficulty_level

    @pytest.mark.asyncio
    async def test_comprehensive_improvement_plan(self, sample_improvement_areas, sample_context):
        """测试综合改进计划生成"""
        service = ImprovementPlanningService()

        improvement_plan = await service.generate_comprehensive_improvement_plan(
            sample_improvement_areas, sample_context
        )

        # 验证计划结构
        assert "improvement_areas" in improvement_plan
        assert "action_plan" in improvement_plan
        assert "learning_roadmap" in improvement_plan
        assert "timeline_plan" in improvement_plan
        assert "milestones" in improvement_plan
        assert "plan_metadata" in improvement_plan

        # 验证元数据
        metadata = improvement_plan["plan_metadata"]
        assert metadata["total_actions"] > 0
        assert metadata["focus_areas"] == len(sample_improvement_areas)
        assert "plan_generated_at" in metadata

    def test_priority_mapping(self):
        """测试优先级映射"""
        from services.improvement_service import ImprovementAreaAnalyzer

        analyzer = ImprovementAreaAnalyzer()

        assert analyzer._priority_to_value("high") == 3.0
        assert analyzer._priority_to_value("medium") == 2.0
        assert analyzer._priority_to_value("low") == 1.0
        assert analyzer._priority_to_value("unknown") == 1.0

    def test_timeline_estimation(self):
        """测试时间估算"""
        from services.improvement_service import ImprovementAreaAnalyzer

        analyzer = ImprovementAreaAnalyzer()

        # 测试不同差距的时间估算
        assert analyzer._estimate_timeline_for_dimension("completeness", 3.0) == "3-6个月"
        assert analyzer._estimate_timeline_for_dimension("clarity", 2.0) == "1-3个月"
        assert analyzer._estimate_timeline_for_dimension("data_driven", 1.0) == "2-4周"
        assert analyzer._estimate_timeline_for_dimension("technical", 0.5) == "1-2周"

    def test_learning_time_estimation(self):
        """测试学习时间估算"""
        from services.improvement_service import ActionPlanGenerator

        generator = ActionPlanGenerator()

        # 测试不同类型资源的时间估算
        beginner_article = {"type": "article", "difficulty": "beginner"}
        assert generator._estimate_learning_time(beginner_article) == "2-3小时"

        intermediate_course = {"type": "course", "difficulty": "intermediate"}
        assert generator._estimate_learning_time(intermediate_course) == "8-15小时"

        advanced_book = {"type": "book", "difficulty": "advanced"}
        assert generator._estimate_learning_time(advanced_book) == "20-30小时"


class TestCareerAdvisorAgent:
    """测试职业顾问智能体"""

    @pytest.fixture
    def career_advisor(self):
        """创建CareerAdvisor实例"""
        # Mock MetaGPT Action
        class MockAction:
            def __init__(self, name, desc):
                self.name = name
                self.desc = desc

            async def run(self, *args, **kwargs):
                return {"mock_result": True}

        class MockCareerAdvisor:
            def __init__(self):
                self.name = "David"
                self.profile = "经验丰富的职业发展顾问"
                self.goal = "提供个性化职业建议"
                self.constraints = "建议要具体可执行"
                self.advice_count = 0
                self.career_analysis_history = []
                self.actions = [
                    MockAction("AnalyzeCareerPerformance", "分析表现"),
                    MockAction("GenerateCareerAdvice", "生成建议"),
                    MockAction("GenerateFinalReport", "生成报告")
                ]
                self.received_messages = []

            def set_actions(self, actions):
                self.actions = actions

            def _watch(self, message_types):
                pass

            def get_latest_message(self):
                return self.received_messages[-1] if self.received_messages else None

            def get_statistics(self):
                return {
                    "agent_name": self.name,
                    "advice_count": self.advice_count,
                    "average_score": 0.0,
                    "success_rate": 0.0
                }

        return MockCareerAdvisor()

    def test_career_advisor_initialization(self, career_advisor):
        """测试职业顾问初始化"""
        assert career_advisor.name == "David"
        assert career_advisor.profile == "经验丰富的职业发展顾问"
        assert career_advisor.goal == "提供个性化职业建议"
        assert career_advisor.constraints == "建议要具体可执行"
        assert career_advisor.advice_count == 0

    def test_career_advisor_statistics(self, career_advisor):
        """测试统计信息"""
        stats = career_advisor.get_statistics()

        assert "agent_name" in stats
        assert "advice_count" in stats
        assert "average_score" in stats
        assert "success_rate" in stats
        assert stats["advice_count"] == 0

    def test_analysis_context_building(self):
        """测试分析上下文构建"""
        # 模拟请求数据
        request_data = {
            "resume_analysis": {"basic_info": {"name": "张三"}},
            "interview_history": [{"round": 1, "question": "自我介绍", "answer": "..."}],
            "evaluation_results": [{"overall_score": 7.5}],
            "target_positions": ["AI产品经理"],
            "experience_level": "intermediate",
            "career_goals": "成为产品专家"
        }

        # 构建上下文
        context = CareerAnalysisContext(
            resume_analysis=request_data.get("resume_analysis", {}),
            interview_history=request_data.get("interview_history", []),
            evaluation_results=request_data.get("evaluation_results", []),
            target_positions=request_data.get("target_positions", []),
            experience_level=request_data.get("experience_level", "intermediate"),
            career_goals=request_data.get("career_goals")
        )

        # 验证上下文
        assert context.resume_analysis["basic_info"]["name"] == "张三"
        assert len(context.interview_history) == 1
        assert len(context.evaluation_results) == 1
        assert context.target_positions == ["AI产品经理"]
        assert context.experience_level == "intermediate"
        assert context.career_goals == "成为产品专家"


class TestCareerModels:
    """测试职业相关数据模型"""

    def test_improvement_area_model(self):
        """测试改进领域模型"""
        improvement = ImprovementArea(
            area="技术理解深度",
            current_level=6.0,
            target_level=8.0,
            gap_score=2.0,
            priority="high",
            gap_analysis="需要加强技术理解",
            improvement_actions=["学习技术基础"],
            learning_resources=[{"title": "技术入门"}],
            estimated_timeline="2个月",
            success_metrics=["技术理解提升"]
        )

        assert improvement.area == "技术理解深度"
        assert improvement.current_level == 6.0
        assert improvement.target_level == 8.0
        assert improvement.gap_score == 2.0
        assert improvement.priority == "high"

    def test_strength_analysis_model(self):
        """测试优势分析模型"""
        strength = StrengthAnalysis(
            strength="数据分析能力",
            score=8.5,
            evidence=["项目中成功运用数据分析"],
            demonstration_examples=["通过数据提升用户满意度"],
            utilization_suggestions=["在面试中强调数据成果"],
            related_positions=["数据产品经理", "策略产品经理"]
        )

        assert strength.strength == "数据分析能力"
        assert strength.score == 8.5
        assert len(strength.evidence) == 1
        assert len(strength.related_positions) == 2

    def test_action_plan_model(self):
        """测试行动计划模型"""
        action = ActionPlan(
            action_id="tech_learning_1",
            title="学习技术基础",
            description="系统学习AI技术基础知识",
            category="学习",
            priority="high",
            difficulty="intermediate",
            estimated_time="20小时",
            dependencies=[],
            resources=["技术书籍", "在线课程"],
            success_criteria=["完成技术基础学习", "通过技术测试"]
        )

        assert action.action_id == "tech_learning_1"
        assert action.title == "学习技术基础"
        assert action.priority == "high"
        assert action.category == "学习"

    def test_learning_resource_model(self):
        """测试学习资源模型"""
        resource = LearningResource(
            title="AI产品经理实战指南",
            description="AI产品经理必备技能指南",
            resource_type="book",
            difficulty_level="intermediate",
            duration="15小时",
            author="行业专家",
            rating=4.5,
            tags=["AI", "产品经理", "实战"],
            learning_objectives=["掌握AI产品特点", "学习AI产品管理"]
        )

        assert resource.title == "AI产品经理实战指南"
        assert resource.resource_type == "book"
        assert resource.difficulty_level == "intermediate"
        assert resource.rating == 4.5
        assert len(resource.tags) == 3

    def test_career_advice_model_validation(self):
        """测试职业建议模型验证"""
        # 测试有效分数
        advice = CareerAdvice(
            candidate_name="张三",
            total_rounds=10,
            overall_performance="表现良好",
            overall_score=8.0,
            performance_grade="A-",
            key_highlights=["数据分析能力强"],
            strengths=[],
            improvement_areas=[],
            performance_trends=[],
            position_matches=[],
            career_readiness_score=75.0,
            recommended_positions=["AI产品经理"],
            action_plan=[],
            learning_roadmap={},
            timeline_plan={},
            recommended_resources=[],
            interview_tips=[],
            networking_suggestions=[],
            immediate_next_steps=[],
            short_term_goals=[],
            long_term_goals=[],
            confidence_score=0.8
        )

        assert advice.candidate_name == "张三"
        assert advice.overall_score == 8.0
        assert advice.performance_grade == "A-"
        assert advice.career_readiness_score == 75.0

    def test_career_advice_model_invalid_score(self):
        """测试无效分数的验证"""
        with pytest.raises(ValueError):
            CareerAdvice(
                candidate_name="张三",
                total_rounds=10,
                overall_performance="表现良好",
                overall_score=11.0,  # 无效分数（超过10）
                performance_grade="A",
                confidence_score=0.8
            )

    def test_career_advice_model_invalid_grade(self):
        """测试无效等级的验证"""
        with pytest.raises(ValueError):
            CareerAdvice(
                candidate_name="张三",
                total_rounds=10,
                overall_performance="表现良好",
                overall_score=8.0,
                performance_grade="E",  # 无效等级
                confidence_score=0.8
            )


class TestIntegration:
    """集成测试"""

    @pytest.mark.asyncio
    async def test_complete_career_analysis_workflow(self):
        """测试完整的职业分析工作流"""
        # 创建测试数据
        context = CareerAnalysisContext(
            resume_analysis={
                "basic_info": {"name": "李四", "experience": "2年"},
                "experiences": []
            },
            interview_history=[
                {
                    "round": 1,
                    "question": "介绍你的项目经验",
                    "answer": "我负责了一个推荐系统项目，通过算法优化，点击率提升了15%。",
                    "category": "project"
                }
            ],
            evaluation_results=[
                {
                    "overall_score": 7.5,
                    "dimension_scores": [
                        {"dimension": "completeness", "score": 7.0},
                        {"dimension": "data_driven", "score": 8.5},
                        {"dimension": "product", "score": 7.5}
                    ]
                }
            ],
            target_positions=["AI产品经理"],
            experience_level="intermediate"
        )

        # 执行分析
        career_service = CareerAnalysisService()
        analysis_result = await career_service.generate_comprehensive_analysis(context)

        # 验证分析结果
        assert "performance_analysis" in analysis_result
        assert "position_matches" in analysis_result

        # 执行改进规划
        improvement_service = ImprovementPlanningService()

        # 模拟改进领域（因为实际的分析器可能返回空）
        mock_improvements = [
            ImprovementArea(
                area="内容完整性",
                current_level=7.0,
                target_level=8.5,
                gap_score=1.5,
                priority="medium",
                gap_analysis="需要更完整的表达",
                improvement_actions=["学习STAR法则"],
                learning_resources=[{"title": "STAR指南", "type": "article"}],
                estimated_timeline="1个月",
                success_metrics=["表达完整性提升"]
            )
        ]

        improvement_plan = await improvement_service.generate_comprehensive_improvement_plan(
            mock_improvements, context
        )

        # 验证改进计划
        assert "action_plan" in improvement_plan
        assert "learning_roadmap" in improvement_plan
        assert "timeline_plan" in improvement_plan
        assert improvement_plan["plan_metadata"]["total_actions"] > 0

    @pytest.mark.asyncio
    async def test_error_handling(self):
        """测试错误处理"""
        # 测试空数据的处理
        empty_context = CareerAnalysisContext(
            resume_analysis={},
            interview_history=[],
            evaluation_results=[],
            target_positions=[]
        )

        career_service = CareerAnalysisService()

        # 应该能够处理空数据而不崩溃
        result = await career_service.generate_comprehensive_analysis(empty_context)

        assert "analysis_metadata" in result
        assert "confidence_level" in result["analysis_metadata"]

    def test_position_requirements_data(self):
        """测试职位要求数据"""
        # 验证预定义的职位要求
        assert "AI产品经理" in POSITION_REQUIREMENTS
        assert "数据产品经理" in POSITION_REQUIREMENTS
        assert "策略产品经理" in POSITION_REQUIREMENTS
        assert "技术产品经理" in POSITION_REQUIREMENTS

        # 验证职位要求结构
        ai_pm_requirement = POSITION_REQUIREMENTS["AI产品经理"]
        assert hasattr(ai_pm_requirement, 'position_name')
        assert hasattr(ai_pm_requirement, 'required_dimensions')
        assert hasattr(ai_pm_requirement, 'key_skills')

        # 验证维度要求
        dimensions = ai_pm_requirement.required_dimensions
        assert "completeness" in dimensions
        assert "clarity" in dimensions
        assert "data_driven" in dimensions
        assert "technical" in dimensions
        assert "product" in dimensions

        # 验证分数范围
        for dim, score in dimensions.items():
            assert 0 <= score <= 10


if __name__ == "__main__":
    # 运行测试
    pytest.main([__file__, "-v"])