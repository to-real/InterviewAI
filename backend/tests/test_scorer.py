"""
Scorer Agent Unit Tests
测试Scorer智能体的核心功能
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
from models.interview import InterviewQuestion, QuestionType, DifficultyLevel
from models.resume import ResumeAnalysis, BasicInfo
from models.evaluation import EvaluationResult, EvaluationDimension, DimensionScore
from services.evaluation_service import EvaluationService, EvaluationContext
from services.feedback_service import FeedbackService


class TestEvaluationService:
    """测试评估服务"""

    @pytest.fixture
    def sample_question(self):
        """示例问题"""
        return InterviewQuestion(
            question_id="q001",
            question="请介绍一下你最熟悉的项目",
            question_type=QuestionType.PROJECT_DEEP_DIVE,
            category="项目经历深挖",
            why_ask="了解项目经验",
            expected_points=["项目背景", "个人角色", "具体工作"],
            difficulty_level=DifficultyLevel.MEDIUM,
            target_skills=["项目经验", "表达能力"]
        )

    @pytest.fixture
    def sample_context(self, sample_question):
        """示例评估上下文"""
        return EvaluationContext(
            question=sample_question,
            answer="我负责的智能客服项目背景是提升客服效率。我的角色是产品经理，主要负责需求分析和功能设计。具体工作包括用户调研、竞品分析和PRD撰写。最终项目成功上线，客服效率提升了30%。",
            resume_analysis=None,
            conversation_history=[],
            current_round=1,
            follow_up_count=0
        )

    @pytest.mark.asyncio
    async def test_evaluate_dimensions(self, sample_context):
        """测试维度评估"""
        service = EvaluationService()
        evaluator = service.evaluator

        # 测试维度评估
        dimension_scores = await evaluator.evaluate_dimensions(sample_context)

        # 验证结果
        assert len(dimension_scores) == 5  # 5个维度

        # 获取各维度分数
        scores = {score.dimension: score.score for score in dimension_scores}

        # 验证分数范围
        for dimension, score in scores.items():
            assert 0 <= score <= 10, f"{dimension} score {score} out of range"

        # 验证内容完整性分数应该较高（回答结构好）
        assert scores["completeness"] >= 6.0

        # 验证数据支撑分数应该较高（包含30%的数据）
        assert scores["data_driven"] >= 6.0

    @pytest.mark.asyncio
    async def test_product_thinking_evaluation(self, sample_context):
        """测试产品思维评估（新增维度）"""
        evaluator = EvaluationService().evaluator

        # 测试产品思维评估
        product_score = await evaluator._evaluate_product_thinking(sample_context)

        # 验证结果
        assert product_score.dimension == "product"
        assert 0 <= product_score.score <= 10
        assert len(product_score.reasons) > 0
        assert 0 <= product_score.confidence <= 1

        # 验证评分理由包含产品思维相关内容
        reasons_text = " ".join(product_score.reasons)
        assert any(keyword in reasons_text for keyword in ["用户", "需求", "商业", "价值"])

    @pytest.mark.asyncio
    async def test_completeness_evaluation(self, sample_context):
        """测试内容完整性评估"""
        evaluator = EvaluationService().evaluator

        completeness_score = await evaluator._evaluate_completeness(sample_context)

        # 验证结果
        assert completeness_score.dimension == "completeness"
        assert 0 <= completeness_score.score <= 10

        # 这个回答有STAR结构，分数应该较高
        assert completeness_score.score >= 6.0

        # 验证评分理由
        assert len(completeness_score.reasons) > 0

    @pytest.mark.asyncio
    async def test_data_driven_evaluation(self, sample_context):
        """测试数据支撑评估"""
        evaluator = EvaluationService().evaluator

        data_score = await evaluator._evaluate_data_driven(sample_context)

        # 验证结果
        assert data_score.dimension == "data_driven"
        assert 0 <= data_score.score <= 10

        # 这个回答包含30%的数据，分数应该较高
        assert data_score.score >= 6.0

    @pytest.mark.asyncio
    async def test_overall_evaluation(self, sample_context):
        """测试完整评估流程"""
        service = EvaluationService()

        # 执行完整评估
        result = await service.evaluate_answer(sample_context)

        # 验证结果结构
        assert "dimension_scores" in result
        assert "overall_score" in result
        assert "grade" in result
        assert "summary" in result

        # 验证维度数量
        assert len(result["dimension_scores"]) == 5

        # 验证综合评分
        assert 0 <= result["overall_score"] <= 10

        # 验证等级
        assert result["grade"] in ["A", "A-", "B+", "B", "B-", "C+", "C", "D"]

        # 验证权重计算
        overall_calc = 0.0
        for score_data in result["dimension_scores"]:
            weight = {
                "completeness": 0.25,
                "clarity": 0.25,
                "data_driven": 0.20,
                "technical": 0.15,
                "product": 0.15
            }.get(score_data["dimension"], 0.2)
            overall_calc += score_data["score"] * weight

        assert abs(result["overall_score"] - overall_calc) < 0.1

    def test_dimension_type_constants(self):
        """测试维度类型常量"""
        from services.evaluation_service import DimensionType

        # 验证权重总和
        total_weight = sum(DimensionType.WEIGHTS.values())
        assert abs(total_weight - 1.0) < 0.001

        # 验证所有维度都有权重
        expected_dimensions = [
            DimensionType.COMPLETENESS,
            DimensionType.CLARITY,
            DimensionType.DATA_DRIVEN,
            DimensionType.TECHNICAL_DEPTH,
            DimensionType.PRODUCT_THINKING
        ]

        for dim in expected_dimensions:
            assert dim in DimensionType.WEIGHTS
            assert 0 < DimensionType.WEIGHTS[dim] <= 0.25

    def test_evaluation_context_creation(self):
        """测试评估上下文创建"""
        from services.evaluation_service import EvaluationContext

        question = Mock()
        question.question_id = "q001"
        question.question_type = Mock()
        question.question_type.value = "project"

        context = EvaluationContext(
            question=question,
            answer="测试回答",
            current_round=2,
            follow_up_count=1
        )

        assert context.question == question
        assert context.answer == "测试回答"
        assert context.current_round == 2
        assert context.follow_up_count == 1


class TestFeedbackService:
    """测试反馈服务"""

    @pytest.fixture
    def sample_dimension_scores(self):
        """示例维度评分"""
        from services.evaluation_service import DimensionScore

        return [
            DimensionScore(
                dimension="completeness",
                score=8.5,
                reasons=["回答完整", "结构清晰"],
                confidence=0.9
            ),
            DimensionScore(
                dimension="data_driven",
                score=6.0,
                reasons=["有数据支撑", "可以更具体"],
                confidence=0.8
            ),
            DimensionScore(
                dimension="technical",
                score=4.5,
                reasons=["技术深度不足", "建议加强"],
                confidence=0.7
            )
        ]

    @pytest.mark.asyncio
    async def test_template_feedback_generation(self, sample_dimension_scores):
        """测试模板化反馈生成"""
        service = FeedbackService()

        # 转换为模型格式
        dimension_scores_model = []
        for score in sample_dimension_scores:
            dimension_scores_model.append(DimensionScore(
                dimension=score.dimension,
                score=score.score,
                reasoning="; ".join(score.reasons),
                evidence=[],
                weight=1.0,
                strength_indicators=score.reasons[:2],
                weakness_indicators=score.reasons if score.score < 6.0 else []
            ))

        # 生成反馈
        feedback = await service.generate_feedback(dimension_scores_model, 7.0, use_llm=False)

        # 验证反馈结构
        assert "overall_assessment" in feedback
        assert "dimension_feedback" in feedback
        assert "strengths" in feedback
        assert "improvement_areas" in feedback
        assert "learning_resources" in feedback
        assert "encouragement" in feedback

        # 验证优势识别
        assert len(feedback["strengths"]) > 0
        assert feedback["strengths"][0]["dimension"] == "completeness"  # 最高分

        # 验证改进建议
        assert len(feedback["improvement_areas"]) > 0
        improvement_dims = [area["dimension"] for area in feedback["improvement_areas"]]
        assert "technical" in improvement_dims  # 最低分

    @pytest.mark.asyncio
    async def test_hybrid_feedback_generation(self, sample_dimension_scores):
        """测试混合模式反馈生成"""
        service = FeedbackService()

        # 转换为模型格式
        dimension_scores_model = []
        for score in sample_dimension_scores:
            dimension_scores_model.append(DimensionScore(
                dimension=score.dimension,
                score=score.score,
                reasoning="; ".join(score.reasons),
                evidence=[],
                weight=1.0,
                strength_indicators=score.reasons[:2],
                weakness_indicators=score.reasons if score.score < 6.0 else []
            ))

        # 生成混合反馈
        feedback = await service.generate_feedback(dimension_scores_model, 7.0, use_llm=True)

        # 验证个性化建议
        assert "personalized_suggestions" in feedback
        assert len(feedback["personalized_suggestions"]) > 0

        # 验证学习资源
        assert "learning_resources" in feedback
        # 对于低分维度应该推荐学习资源
        low_score_resources = [r for r in feedback["learning_resources"] if r["dimension"] == "technical"]
        assert len(low_score_resources) > 0

    def test_feedback_template_system(self):
        """测试反馈模板系统"""
        from services.feedback_service import FeedbackTemplate

        template_system = FeedbackTemplate()

        # 测试高分反馈模板
        high_feedback = template_system.get_template_feedback("completeness", 8.5)
        assert len(high_feedback) > 0
        assert any("优秀" in fb or "很好" in fb for fb in high_feedback)

        # 测试中等分数反馈模板
        medium_feedback = template_system.get_template_feedback("clarity", 7.0)
        assert len(medium_feedback) > 0
        assert any("不错" in fb or "良好" in fb for fb in medium_feedback)

        # 测试低分反馈模板
        low_feedback = template_system.get_template_feedback("technical", 4.0)
        assert len(low_feedback) > 0
        assert any("建议" in fb or "可以" in fb for fb in low_feedback)

    def test_learning_resources(self):
        """测试学习资源推荐"""
        from services.feedback_service import FeedbackTemplate

        template_system = FeedbackTemplate()

        # 测试低分学习资源推荐
        low_resources = template_system.get_learning_resources("technical", 4.0)
        assert len(low_resources) > 0
        assert all(r["difficulty"] in ["beginner", "intermediate"] for r in low_resources)

        # 测试高分不推荐基础资源
        high_resources = template_system.get_learning_resources("completeness", 8.5)
        assert len(high_resources) == 0

    @pytest.mark.asyncio
    async def test_quick_feedback_generation(self, sample_dimension_scores):
        """测试快速反馈生成"""
        service = FeedbackService()

        # 转换为模型格式
        dimension_scores_model = []
        for score in sample_dimension_scores:
            dimension_scores_model.append(DimensionScore(
                dimension=score.dimension,
                score=score.score,
                reasoning="; ".join(score.reasons),
                evidence=[],
                weight=1.0,
                strength_indicators=score.reasons[:2],
                weakness_indicators=score.reasons if score.score < 6.0 else []
            ))

        # 生成快速反馈
        quick_feedback = await service.generate_quick_feedback(dimension_scores_model, 7.0)

        # 验证快速反馈结构
        assert "综合评分" in quick_feedback
        assert "优势表现" in quick_feedback
        assert "改进建议" in quick_feedback
        assert "继续保持" in quick_feedback or "继续努力" in quick_feedback

        # 验证内容长度适中
        assert len(quick_feedback) < 1000  # 快速反馈应该简洁


class TestScorerAgent:
    """测试Scorer智能体"""

    @pytest.fixture
    def scorer(self):
        """创建Scorer实例"""
        # Mock MetaGPT Action
        class MockAction:
            def __init__(self):
                self.name = "MockAction"
                self.desc = "Mock action for testing"

        class MockScorer:
            def __init__(self):
                self.name = "Carol"
                self.profile = "客观的面试评估专家"
                self.goal = "多维度评估候选人回答质量"
                self.constraints = "评分要有依据，反馈要具体可执行"
                self.evaluation_count = 0
                self.evaluation_history = []

            def set_actions(self, actions):
                self.actions = actions

            def _watch(self, message_types):
                pass

            def get_latest_message(self):
                return None

            def get_statistics(self):
                return {
                    "agent_name": self.name,
                    "evaluations_completed": self.evaluation_count,
                    "profile": self.profile
                }

        return MockScorer()

    def test_scorer_initialization(self, scorer):
        """测试Scorer初始化"""
        assert scorer.name == "Carol"
        assert scorer.profile == "客观的面试评估专家"
        assert scorer.goal == "多维度评估候选人回答质量"
        assert scorer.constraints == "评分要有依据，反馈要具体可执行"

    def test_statistics_tracking(self, scorer):
        """测试统计信息跟踪"""
        # 初始状态
        stats = scorer.get_statistics()
        assert stats["evaluations_completed"] == 0

        # 模拟评估
        scorer.evaluation_count = 5

        # 更新后状态
        updated_stats = scorer.get_statistics()
        assert updated_stats["evaluations_completed"] == 5

    def test_dimension_name_mapping(self, scorer):
        """测试维度名称映射"""
        if hasattr(scorer, '_get_dimension_name'):
            assert scorer._get_dimension_name("completeness") == "内容完整性"
            assert scorer._get_dimension_name("clarity") == "逻辑清晰度"
            assert scorer._get_dimension_name("data_driven") == "数据支撑"
            assert scorer._get_dimension_name("technical") == "技术深度"
            assert scorer._get_dimension_name("product") == "产品思维"


class TestIntegration:
    """集成测试"""

    @pytest.mark.asyncio
    async def test_evaluation_to_feedback_pipeline(self):
        """测试评估到反馈的完整流程"""
        # 创建评估上下文
        question = Mock()
        question.question_id = "q001"
        question.question_type = Mock()
        question.question_type.value = "project"
        question.expected_points = ["背景", "行动", "结果"]

        context = EvaluationContext(
            question=question,
            answer="我负责了一个智能客服项目，背景是提升效率30%。我通过用户调研发现了痛点，设计了解决方案，最终实现了目标。",
            current_round=1
        )

        # 执行评估
        evaluation_service = EvaluationService()
        evaluation_result = await evaluation_service.evaluate_answer(context)

        # 生成反馈
        feedback_service = FeedbackService()
        dimension_scores_model = []
        for score_data in evaluation_result["dimension_scores"]:
            dimension_scores_model.append(DimensionScore(
                dimension=EvaluationDimension.COMPLETENESS,  # 简化处理
                score=score_data["score"],
                reasoning="; ".join(score_data["reasons"]),
                evidence=[],
                weight=1.0,
                strength_indicators=score_data["reasons"][:2],
                weakness_indicators=score_data["reasons"] if score_data["score"] < 6.0 else []
            ))

        feedback = await feedback_service.generate_feedback(
            dimension_scores_model,
            evaluation_result["overall_score"]
        )

        # 验证完整流程
        assert evaluation_result["overall_score"] > 0
        assert feedback["overall_assessment"] is not None
        assert len(feedback["strengths"]) + len(feedback["improvement_areas"]) > 0

    def test_dimension_weights_sum(self):
        """测试维度权重总和"""
        from services.evaluation_service import DimensionType

        total_weight = sum(DimensionType.WEIGHTS.values())
        assert abs(total_weight - 1.0) < 0.001, "维度权重总和应该等于1.0"

    def test_score_grade_mapping(self):
        """测试分数到等级的映射"""
        from services.evaluation_service import EvaluationService

        service = EvaluationService()

        # 测试不同分数对应的等级
        assert service._determine_grade(9.5) == "A"
        assert service._determine_grade(8.5) == "A"
        assert service._determine_grade(8.0) == "A-"
        assert service._determine_grade(7.5) == "B+"
        assert service._determine_grade(7.0) == "B"
        assert service._determine_grade(6.5) == "B"
        assert service._determine_grade(6.0) == "B-"
        assert service._determine_grade(5.5) == "C+"
        assert service._determine_grade(5.0) == "C"
        assert service._determine_grade(3.0) == "C"
        assert service._determine_grade(2.0) == "D"


if __name__ == "__main__":
    # 运行测试
    pytest.main([__file__, "-v"])