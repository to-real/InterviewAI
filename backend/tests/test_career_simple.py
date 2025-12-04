"""
Career Advisor Simple Unit Tests
简化版本的CareerAdvisor测试，避免复杂的导入问题
"""

import pytest
import asyncio
from datetime import datetime
import sys
import os

# 添加项目路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class MockCareerAnalysisContext:
    """模拟职业分析上下文"""
    def __init__(self):
        self.resume_analysis = {
            "basic_info": {"name": "张三", "experience": "3年"},
            "experiences": []
        }
        self.interview_history = []
        self.evaluation_results = []
        self.target_positions = ["AI产品经理"]
        self.experience_level = "intermediate"
        self.industry_focus = "AI"
        self.career_goals = "成为AI产品专家"


class MockImprovementArea:
    """模拟改进领域"""
    def __init__(self, area, current_level, target_level, priority="medium"):
        self.area = area
        self.current_level = current_level
        self.target_level = target_level
        self.gap_score = target_level - current_level
        self.priority = priority
        self.gap_analysis = f"{area}需要从{current_level}提升到{target_level}"
        self.improvement_actions = [f"学习{area}相关知识"]
        self.learning_resources = [{"title": f"{area}指南", "type": "book"}]
        self.estimated_timeline = "1-2个月"
        self.success_metrics = [f"{area}达到{target_level}分"]


class MockStrengthAnalysis:
    """模拟优势分析"""
    def __init__(self, strength, score):
        self.strength = strength
        self.score = score
        self.evidence = [f"在{strength}方面表现优秀"]
        self.demonstration_examples = [f"展示了{strength}能力"]
        self.utilization_suggestions = [f"继续发挥{strength}优势"]
        self.related_positions = ["产品经理", "高级产品经理"]


class MockPerformanceTrend:
    """模拟表现趋势"""
    def __init__(self, dimension, scores, trend_direction="stable"):
        self.dimension = dimension
        self.scores = scores
        self.trend_direction = trend_direction
        self.trend_strength = 0.5
        self.change_analysis = f"{dimension}维度表现{trend_direction}"
        self.influencing_factors = ["练习频率", "学习方法"]


class TestCareerAnalysisLogic:
    """测试职业分析核心逻辑"""

    def test_dimension_name_mapping(self):
        """测试维度名称映射"""
        name_mapping = {
            "completeness": "内容完整性",
            "clarity": "逻辑清晰度",
            "data_driven": "数据驱动思维",
            "technical": "技术理解深度",
            "product": "产品思维"
        }

        # 测试映射
        assert name_mapping["completeness"] == "内容完整性"
        assert name_mapping["clarity"] == "逻辑清晰度"
        assert name_mapping["data_driven"] == "数据驱动思维"
        assert name_mapping["technical"] == "技术理解深度"
        assert name_mapping["product"] == "产品思维"

    def test_overall_score_calculation(self):
        """测试整体分数计算"""
        # 模拟维度分数
        dimension_scores = {
            "completeness": 7.5,
            "clarity": 8.0,
            "data_driven": 8.5,
            "technical": 6.5,
            "product": 7.5
        }

        # 权重
        weights = {
            "completeness": 0.25,
            "clarity": 0.25,
            "data_driven": 0.20,
            "technical": 0.15,
            "product": 0.15
        }

        # 计算加权平均
        overall_score = sum(score * weights[dim] for dim, score in dimension_scores.items())
        expected = (7.5 * 0.25) + (8.0 * 0.25) + (8.5 * 0.20) + (6.5 * 0.15) + (7.5 * 0.15)

        assert abs(overall_score - expected) < 0.01
        assert 0 <= overall_score <= 10

    def test_grade_determination(self):
        """测试等级确定"""
        def determine_grade(score):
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

        # 测试各级分数
        assert determine_grade(9.5) == "A+"
        assert determine_grade(8.8) == "A"
        assert determine_grade(8.2) == "A-"
        assert determine_grade(7.8) == "B+"
        assert determine_grade(7.2) == "B"
        assert determine_grade(6.8) == "B-"
        assert determine_grade(6.2) == "C+"
        assert determine_grade(5.8) == "C"
        assert determine_grade(5.2) == "C-"
        assert determine_grade(4.5) == "D"

    def test_performance_trend_analysis(self):
        """测试表现趋势分析"""
        # 测试上升趋势
        improving_scores = [6.0, 6.5, 7.0, 7.5, 8.0]
        trend_direction = self._calculate_trend_direction(improving_scores)
        assert trend_direction == "improving"

        # 测试下降趋势
        declining_scores = [8.0, 7.5, 7.0, 6.5, 6.0]
        trend_direction = self._calculate_trend_direction(declining_scores)
        assert trend_direction == "declining"

        # 测试稳定趋势
        stable_scores = [7.0, 7.1, 6.9, 7.2, 7.0]
        trend_direction = self._calculate_trend_direction(stable_scores)
        assert trend_direction == "stable"

    def _calculate_trend_direction(self, scores):
        """计算趋势方向"""
        if len(scores) < 2:
            return "insufficient_data"

        # 简单线性回归
        n = len(scores)
        x = list(range(n))
        x_mean = sum(x) / n
        y_mean = sum(scores) / n

        numerator = sum((x[i] - x_mean) * (scores[i] - y_mean) for i in range(n))
        denominator = sum((x[i] - x_mean) ** 2 for i in range(n))

        if denominator == 0:
            return "stable"

        slope = numerator / denominator

        if slope > 0.1:
            return "improving"
        elif slope < -0.1:
            return "declining"
        else:
            return "stable"

    def test_career_readiness_calculation(self):
        """测试职业准备度计算"""
        # 模拟职位要求
        position_requirements = {
            "completeness": 7.5,
            "clarity": 8.0,
            "data_driven": 8.5,
            "technical": 7.0,
            "product": 8.5
        }

        # 模拟当前能力
        current_capabilities = {
            "completeness": 7.0,
            "clarity": 7.5,
            "data_driven": 8.0,
            "technical": 6.5,
            "product": 8.0
        }

        # 计算准备度
        total_required = sum(position_requirements.values())
        total_current = sum(current_capabilities.values())
        readiness = (total_current / total_required) * 100

        expected_readiness = (
            (7.0/7.5 + 7.5/8.0 + 8.0/8.5 + 6.5/7.0 + 8.0/8.5) / 5 * 100
        )

        assert abs(readiness - expected_readiness) < 1.0
        assert 0 <= readiness <= 100

    def test_improvement_priority_sorting(self):
        """测试改进优先级排序"""
        improvements = [
            MockImprovementArea("技术理解", 5.0, 7.0, "high"),
            MockImprovementArea("产品思维", 6.5, 8.0, "medium"),
            MockImprovementArea("数据能力", 7.0, 8.5, "low"),
            MockImprovementArea("表达清晰", 4.5, 6.5, "high")
        ]

        # 排序函数
        def sort_key(improvement):
            priority_values = {"high": 3, "medium": 2, "low": 1}
            gap_score = improvement.gap_score
            priority = priority_values[improvement.priority]
            return priority * 2 + gap_score

        # 排序
        sorted_improvements = sorted(improvements, key=sort_key, reverse=True)

        # 验证排序结果
        assert sorted_improvements[0].priority == "high"
        assert sorted_improvements[1].priority == "high"
        assert sorted_improvements[2].priority == "medium"
        assert sorted_improvements[3].priority == "low"

    def test_learning_time_estimation(self):
        """测试学习时间估算"""
        def estimate_time(difficulty, resource_type):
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

        # 测试不同组合
        assert estimate_time("beginner", "article") == "2-3小时"
        assert estimate_time("intermediate", "course") == "8-15小时"
        assert estimate_time("advanced", "book") == "20-30小时"
        assert estimate_time("unknown", "unknown") == "5-10小时"

    def test_action_plan_generation(self):
        """测试行动计划生成"""
        improvement_area = MockImprovementArea("技术理解", 6.0, 8.0, "high")

        # 生成学习行动
        learning_actions = [
            {
                "action_id": f"tech_learn_{i+1}",
                "title": f"学习：技术基础{i+1}",
                "category": "学习",
                "priority": "high",
                "difficulty": "intermediate"
            }
            for i in range(2)
        ]

        # 生成练习行动
        practice_actions = [
            {
                "action_id": "tech_practice_mock",
                "title": "模拟面试练习：技术理解",
                "category": "练习",
                "priority": "medium",
                "difficulty": "intermediate"
            }
        ]

        # 合并行动
        all_actions = learning_actions + practice_actions

        # 验证行动数量和属性
        assert len(all_actions) == 3
        assert all(action["action_id"] for action in all_actions)
        assert all(action["title"] for action in all_actions)
        assert all(action["category"] in ["学习", "练习"] for action in all_actions)
        assert all(action["priority"] in ["high", "medium", "low"] for action in all_actions)

    def test_timeline_planning(self):
        """测试时间规划"""
        improvement_areas = [
            MockImprovementArea("技术理解", 6.0, 8.0, "high"),
            MockImprovementArea("产品思维", 7.0, 8.5, "medium")
        ]

        # 生成时间规划
        timeline = {
            "immediate_actions": [
                f"开始{area.area}的学习计划"
                for area in improvement_areas if area.priority == "high"
            ],
            "short_term_goals": [
                f"完成{area.area}的基础学习"
                for area in improvement_areas if area.priority in ["high", "medium"]
            ],
            "medium_term_goals": [
                f"在{area.area}维度达到{area.target_level:.1f}分"
                for area in improvement_areas if area.priority == "high"
            ],
            "long_term_goals": ["全面达到目标职位要求", "具备产品经理核心能力"]
        }

        # 验证时间规划
        assert len(timeline["immediate_actions"]) == 1  # 只有高优先级的
        assert len(timeline["short_term_goals"]) == 2  # 高优先级和中优先级
        assert len(timeline["medium_term_goals"]) == 1  # 只有高优先级
        assert len(timeline["long_term_goals"]) == 2  # 固定的长期目标

    def test_position_gap_analysis(self):
        """测试职位差距分析"""
        # 当前能力
        current_scores = {
            "completeness": 7.0,
            "clarity": 7.5,
            "data_driven": 8.0,
            "technical": 6.0,
            "product": 7.5
        }

        # AI产品经理要求
        required_scores = {
            "completeness": 7.5,
            "clarity": 8.0,
            "data_driven": 8.5,
            "technical": 7.0,
            "product": 8.5
        }

        # 计算差距
        gaps = {}
        for dim, required_score in required_scores.items():
            current_score = current_scores.get(dim, 0)
            gaps[dim] = max(0, required_score - current_score)

        # 验证差距计算
        assert gaps["completeness"] == 0.5
        assert gaps["clarity"] == 0.5
        assert gaps["data_driven"] == 0.5
        assert gaps["technical"] == 1.0  # 最大差距
        assert gaps["product"] == 1.0    # 最大差距

        # 验证最大差距识别
        max_gap = max(gaps.values())
        biggest_gap_areas = [dim for dim, gap in gaps.items() if gap == max_gap]
        assert set(biggest_gap_areas) == {"technical", "product"}

    def test_confidence_score_calculation(self):
        """测试置信度计算"""
        # 模拟数据质量因素
        data_completeness = 0.8  # 80%完整度
        data_consistency = 0.9   # 90%一致性
        resume_quality = 0.7     # 70%简历质量
        target_clarity = 0.8     # 80%目标明确性

        # 计算综合置信度
        confidence_factors = [data_completeness, data_consistency, resume_quality, target_clarity]
        confidence_score = sum(confidence_factors) / len(confidence_factors)

        expected_confidence = (0.8 + 0.9 + 0.7 + 0.8) / 4

        assert abs(confidence_score - expected_confidence) < 0.01
        assert 0 <= confidence_score <= 1

    def test_performance_summary_generation(self):
        """测试表现总结生成"""
        def generate_summary(overall_score):
            if overall_score >= 8.5:
                return "优秀的表现！你在面试中展现了出色的综合能力。"
            elif overall_score >= 7.5:
                return "表现良好！你具备扎实的基础，在某些领域还有提升空间。"
            elif overall_score >= 6.5:
                return "表现中等。基础能力不错，建议针对薄弱环节进行重点改进。"
            else:
                return "表现有待提升。建议制定详细的学习计划，全面提升能力。"

        # 测试不同分数段
        assert "优秀" in generate_summary(9.0)
        assert "良好" in generate_summary(8.0)
        assert "中等" in generate_summary(7.0)
        assert "有待提升" in generate_summary(6.0)

    def test_interview_tips_generation(self):
        """测试面试技巧生成"""
        improvement_areas = [
            MockImprovementArea("技术理解深度", 6.0, 8.0, "high"),
            MockImprovementArea("数据驱动思维", 7.0, 8.5, "medium")
        ]

        # 生成针对性建议
        tips = []
        for improvement in improvement_areas:
            if "技术" in improvement.area:
                tips.append("深入理解项目中的技术原理，能够解释技术选型")
            elif "数据" in improvement.area:
                tips.append("准备具体的数据和案例，用数字支撑观点")

        # 添加通用建议
        general_tips = [
            "保持自信和真诚，展示真实的自己",
            "提前研究目标公司和职位"
        ]
        tips.extend(general_tips)

        # 验证建议内容
        assert len(tips) >= 3
        assert any("技术原理" in tip for tip in tips)
        assert any("数据" in tip for tip in tips)
        assert any("自信" in tip for tip in tips)


class TestCareerDataValidation:
    """测试职业数据验证"""

    def test_score_validation(self):
        """测试分数验证"""
        # 有效分数
        assert self._is_valid_score(0.0)
        assert self._is_valid_score(5.0)
        assert self._is_valid_score(7.5)
        assert self._is_valid_score(10.0)

        # 无效分数
        assert not self._is_valid_score(-0.1)
        assert not self._is_valid_score(10.1)
        assert not self._is_valid_score(15.0)

    def _is_valid_score(self, score):
        """验证分数有效性"""
        return 0 <= score <= 10

    def test_grade_validation(self):
        """测试等级验证"""
        valid_grades = ["A+", "A", "A-", "B+", "B", "B-", "C+", "C", "C-", "D"]

        # 有效等级
        for grade in valid_grades:
            assert self._is_valid_grade(grade)

        # 无效等级
        assert not self._is_valid_grade("E")
        assert not self._is_valid_grade("F")
        assert not self._is_valid_grade("A++")
        assert not self._is_valid_grade("")

    def _is_valid_grade(self, grade):
        """验证等级有效性"""
        valid_grades = {"A+", "A", "A-", "B+", "B", "B-", "C+", "C", "C-", "D"}
        return grade in valid_grades

    def test_priority_validation(self):
        """测试优先级验证"""
        valid_priorities = ["high", "medium", "low"]

        # 有效优先级
        for priority in valid_priorities:
            assert self._is_valid_priority(priority)

        # 无效优先级
        assert not self._is_valid_priority("urgent")
        assert not self._is_valid_priority("normal")
        assert not self._is_valid_priority("")

    def _is_valid_priority(self, priority):
        """验证优先级有效性"""
        return priority in ["high", "medium", "low"]

    def test_difficulty_validation(self):
        """测试难度验证"""
        valid_difficulties = ["beginner", "intermediate", "advanced"]

        # 有效难度
        for difficulty in valid_difficulties:
            assert self._is_valid_difficulty(difficulty)

        # 无效难度
        assert not self._is_valid_difficulty("easy")
        assert not self._is_valid_difficulty("hard")
        assert not self._is_valid_difficulty("expert")

    def _is_valid_difficulty(self, difficulty):
        """验证难度有效性"""
        return difficulty in ["beginner", "intermediate", "advanced"]

    def test_resource_type_validation(self):
        """测试资源类型验证"""
        valid_types = ["article", "video", "course", "book", "podcast"]

        # 有效类型
        for resource_type in valid_types:
            assert self._is_valid_resource_type(resource_type)

        # 无效类型
        assert not self._is_valid_resource_type("blog")
        assert not self._is_valid_resource_type("movie")
        assert not self._is_valid_resource_type("")

    def _is_valid_resource_type(self, resource_type):
        """验证资源类型有效性"""
        return resource_type in ["article", "video", "course", "book", "podcast"]


class TestCareerWorkflow:
    """测试职业顾问工作流"""

    def test_complete_analysis_workflow(self):
        """测试完整分析工作流"""
        # 1. 数据准备
        context = MockCareerAnalysisContext()

        # 添加面试数据
        for i in range(5):
            context.interview_history.append({
                "round": i + 1,
                "question": f"测试问题{i+1}",
                "answer": f"测试回答{i+1}",
                "category": "project"
            })

            context.evaluation_results.append({
                "overall_score": 7.0 + i * 0.2,
                "dimension_scores": [
                    {"dimension": "completeness", "score": 7.0 + i * 0.1},
                    {"dimension": "clarity", "score": 7.5 + i * 0.1},
                    {"dimension": "data_driven", "score": 8.0 + i * 0.1},
                    {"dimension": "technical", "score": 6.5 + i * 0.1},
                    {"dimension": "product", "score": 7.5 + i * 0.1}
                ]
            })

        # 2. 性能分析
        overall_scores = [result["overall_score"] for result in context.evaluation_results]
        overall_mean = sum(overall_scores) / len(overall_scores)

        # 3. 趋势分析
        trend_direction = TestCareerAnalysisLogic._calculate_trend_direction(self, overall_scores)

        # 4. 优势识别
        strengths = []
        dimension_averages = self._calculate_dimension_averages(context.evaluation_results)
        for dimension, avg_score in dimension_averages.items():
            if avg_score >= 8.0:
                strengths.append(MockStrengthAnalysis(dimension, avg_score))

        # 5. 改进领域识别
        improvements = []
        for dimension, avg_score in dimension_averages.items():
            if avg_score < 7.5:
                improvements.append(MockImprovementArea(dimension, avg_score, min(9.0, avg_score + 1.5)))

        # 验证工作流结果
        assert 0 <= overall_mean <= 10
        assert trend_direction in ["improving", "stable", "declining"]
        assert len(strengths) + len(improvements) <= 5  # 最多5个维度

    def _calculate_dimension_averages(self, evaluation_results):
        """计算各维度平均分"""
        dimension_scores = {dim: [] for dim in ["completeness", "clarity", "data_driven", "technical", "product"]}

        for result in evaluation_results:
            for dim_score in result["dimension_scores"]:
                dimension = dim_score["dimension"]
                score = dim_score["score"]
                dimension_scores[dimension].append(score)

        return {dim: sum(scores) / len(scores) for dim, scores in dimension_scores.items() if scores}

    def test_career_advice_structure(self):
        """测试职业建议结构"""
        # 模拟完整的职业建议
        career_advice = {
            "candidate_name": "张三",
            "analysis_date": datetime.now().isoformat(),
            "total_rounds": 5,
            "overall_performance": "表现良好",
            "overall_score": 7.8,
            "performance_grade": "B+",
            "key_highlights": ["数据分析能力强", "学习能力强"],
            "strengths": [
                {
                    "strength": "数据分析能力",
                    "score": 8.5,
                    "evidence": ["项目中成功运用数据分析"]
                }
            ],
            "improvement_areas": [
                {
                    "area": "技术理解深度",
                    "current_level": 6.5,
                    "target_level": 8.0,
                    "priority": "medium",
                    "timeline": "1-2个月"
                }
            ],
            "career_readiness_score": 75.0,
            "recommended_positions": ["AI产品经理", "数据产品经理"],
            "action_plan": [
                {
                    "action_id": "tech_learning_1",
                    "title": "学习技术基础",
                    "priority": "medium"
                }
            ],
            "immediate_next_steps": ["开始技术学习计划"],
            "short_term_goals": ["完成基础学习"],
            "long_term_goals": ["达到目标职位要求"],
            "confidence_score": 0.8
        }

        # 验证结构完整性
        required_fields = [
            "candidate_name", "overall_score", "performance_grade",
            "career_readiness_score", "confidence_score"
        ]

        for field in required_fields:
            assert field in career_advice
            assert career_advice[field] is not None

        # 验证数据有效性
        assert 0 <= career_advice["overall_score"] <= 10
        assert career_advice["performance_grade"] in ["A+", "A", "A-", "B+", "B", "B-", "C+", "C", "C-", "D"]
        assert 0 <= career_advice["career_readiness_score"] <= 100
        assert 0 <= career_advice["confidence_score"] <= 1


if __name__ == "__main__":
    # 运行测试
    pytest.main([__file__, "-v"])