"""
Career Development Service
职业发展分析服务，提供全面的职业建议和发展规划
"""

import json
import asyncio
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime, timedelta
import statistics
import math

from ..models.career import (
    CareerAdvice, ImprovementArea, StrengthAnalysis, PerformanceTrend,
    PositionGapAnalysis, LearningResource, ActionPlan, CareerAnalysisContext,
    POSITION_REQUIREMENTS
)
from ..models.evaluation import EvaluationResult
from ..utils.logger import get_logger

logger = get_logger(__name__)


class PerformanceAnalyzer:
    """表现分析器"""

    def __init__(self):
        self.logger = get_logger(f"{__name__}.PerformanceAnalyzer")

    async def analyze_comprehensive_performance(self, context: CareerAnalysisContext) -> Dict[str, Any]:
        """综合性能分析"""
        try:
            evaluation_results = context.evaluation_results
            interview_history = context.interview_history

            # 计算整体统计
            overall_stats = self._calculate_overall_statistics(evaluation_results)

            # 维度分析
            dimension_analysis = self._analyze_dimensions(evaluation_results)

            # 问题类型分析
            question_analysis = self._analyze_question_performance(interview_history, evaluation_results)

            # 进步分析
            progress_analysis = self._analyze_progress(evaluation_results)

            return {
                "overall_stats": overall_stats,
                "dimension_analysis": dimension_analysis,
                "question_analysis": question_analysis,
                "progress_analysis": progress_analysis
            }

        except Exception as e:
            self.logger.error(f"Comprehensive performance analysis failed: {str(e)}")
            raise

    def _calculate_overall_statistics(self, evaluation_results: List[Dict]) -> Dict[str, Any]:
        """计算整体统计信息"""
        if not evaluation_results:
            return {"error": "No evaluation results available"}

        all_scores = []
        dimension_scores = {dim: [] for dim in ["completeness", "clarity", "data_driven", "technical", "product"]}

        for result in evaluation_results:
            if "dimension_scores" in result:
                overall_score = result.get("overall_score", 0)
                all_scores.append(overall_score)

                for dim_score in result["dimension_scores"]:
                    dim = dim_score.get("dimension", "")
                    score = dim_score.get("score", 0)
                    if dim in dimension_scores:
                        dimension_scores[dim].append(score)

        # 计算统计指标
        stats = {
            "total_rounds": len(evaluation_results),
            "overall_mean": statistics.mean(all_scores) if all_scores else 0,
            "overall_median": statistics.median(all_scores) if all_scores else 0,
            "overall_std": statistics.stdev(all_scores) if len(all_scores) > 1 else 0,
            "overall_min": min(all_scores) if all_scores else 0,
            "overall_max": max(all_scores) if all_scores else 0,
            "dimension_stats": {}
        }

        # 计算各维度统计
        for dim, scores in dimension_scores.items():
            if scores:
                stats["dimension_stats"][dim] = {
                    "mean": statistics.mean(scores),
                    "median": statistics.median(scores),
                    "std": statistics.stdev(scores) if len(scores) > 1 else 0,
                    "min": min(scores),
                    "max": max(scores)
                }

        return stats

    def _analyze_dimensions(self, evaluation_results: List[Dict]) -> Dict[str, Any]:
        """分析各维度表现"""
        dimension_data = {dim: [] for dim in ["completeness", "clarity", "data_driven", "technical", "product"]}

        for result in evaluation_results:
            if "dimension_scores" in result:
                for dim_score in result["dimension_scores"]:
                    dim = dim_score.get("dimension", "")
                    score = dim_score.get("score", 0)
                    if dim in dimension_data:
                        dimension_data[dim].append(score)

        # 分析各维度的稳定性和趋势
        analysis = {}
        for dim, scores in dimension_data.items():
            if scores:
                # 计算稳定性（标准差越小越稳定）
                stability = 1 - (statistics.stdev(scores) if len(scores) > 1 else 0) / 10
                stability = max(0, min(1, stability))

                # 计算趋势方向
                if len(scores) >= 3:
                    early_avg = statistics.mean(scores[:len(scores)//2])
                    late_avg = statistics.mean(scores[len(scores)//2:])
                    trend = "improving" if late_avg > early_avg else "declining" if late_avg < early_avg else "stable"
                else:
                    trend = "insufficient_data"

                analysis[dim] = {
                    "scores": scores,
                    "average": statistics.mean(scores),
                    "stability": stability,
                    "trend": trend,
                    "best_round": scores.index(max(scores)) if scores else -1,
                    "worst_round": scores.index(min(scores)) if scores else -1
                }

        return analysis

    def _analyze_question_performance(self, interview_history: List[Dict], evaluation_results: List[Dict]) -> Dict[str, Any]:
        """分析问题类型表现"""
        question_performance = {}

        for i, (interview, evaluation) in enumerate(zip(interview_history, evaluation_results)):
            if "question" in interview and "overall_score" in evaluation:
                question = interview["question"]
                category = interview.get("category", "unknown")
                score = evaluation["overall_score"]

                if category not in question_performance:
                    question_performance[category] = {"scores": [], "questions": []}

                question_performance[category]["scores"].append(score)
                question_performance[category]["questions"].append({
                    "round": i + 1,
                    "question": question[:100] + "..." if len(question) > 100 else question,
                    "score": score
                })

        # 计算各类型统计
        for category, data in question_performance.items():
            scores = data["scores"]
            if scores:
                data["average"] = statistics.mean(scores)
                data["count"] = len(scores)
                data["best_score"] = max(scores)
                data["worst_score"] = min(scores)

        return question_performance

    def _analyze_progress(self, evaluation_results: List[Dict]) -> Dict[str, Any]:
        """分析进步情况"""
        if len(evaluation_results) < 2:
            return {"insufficient_data": True}

        # 按时间顺序分析整体分数趋势
        overall_scores = [r.get("overall_score", 0) for r in evaluation_results]

        # 计算进步趋势
        progress_rate = self._calculate_progress_rate(overall_scores)

        # 分析学习曲线
        learning_curve = self._analyze_learning_curve(overall_scores)

        return {
            "progress_rate": progress_rate,
            "learning_curve": learning_curve,
            "overall_trend": self._determine_trend(overall_scores),
            "improvement_areas": self._identify_improvement_areas(evaluation_results)
        }

    def _calculate_progress_rate(self, scores: List[float]) -> float:
        """计算进步率"""
        if len(scores) < 2:
            return 0.0

        # 简单线性回归计算趋势
        n = len(scores)
        x = list(range(n))

        x_mean = statistics.mean(x)
        y_mean = statistics.mean(scores)

        numerator = sum((x[i] - x_mean) * (scores[i] - y_mean) for i in range(n))
        denominator = sum((x[i] - x_mean) ** 2 for i in range(n))

        if denominator == 0:
            return 0.0

        return numerator / denominator

    def _analyze_learning_curve(self, scores: List[float]) -> Dict[str, Any]:
        """分析学习曲线"""
        if len(scores) < 3:
            return {"insufficient_data": True}

        # 分段分析：前期、中期、后期
        n = len(scores)
        early_scores = scores[:n//3] if n >= 3 else scores[:1]
        middle_scores = scores[n//3:2*n//3] if n >= 6 else scores[1:-1] if n >= 3 else []
        late_scores = scores[2*n//3:] if n >= 6 else scores[-1:] if n >= 3 else scores

        curve_analysis = {
            "early_average": statistics.mean(early_scores) if early_scores else 0,
            "middle_average": statistics.mean(middle_scores) if middle_scores else 0,
            "late_average": statistics.mean(late_scores) if late_scores else 0,
            "steepest_improvement": 0,
            "plateau_periods": []
        }

        # 找出最大进步幅度
        max_improvement = 0
        for i in range(1, len(scores)):
            improvement = scores[i] - scores[i-1]
            if improvement > max_improvement:
                max_improvement = improvement

        curve_analysis["steepest_improvement"] = max_improvement

        return curve_analysis

    def _determine_trend(self, scores: List[float]) -> str:
        """确定整体趋势"""
        if len(scores) < 3:
            return "insufficient_data"

        # 比较前半段和后半段的平均分
        mid = len(scores) // 2
        early_avg = statistics.mean(scores[:mid])
        late_avg = statistics.mean(scores[mid:])

        diff = late_avg - early_avg
        threshold = 0.5  # 0.5分为显著差异阈值

        if diff > threshold:
            return "improving"
        elif diff < -threshold:
            return "declining"
        else:
            return "stable"

    def _identify_improvement_areas(self, evaluation_results: List[Dict]) -> List[str]:
        """识别需要改进的领域"""
        dimension_trends = {}

        for result in evaluation_results:
            if "dimension_scores" in result:
                for dim_score in result["dimension_scores"]:
                    dim = dim_score.get("dimension", "")
                    score = dim_score.get("score", 0)
                    if dim not in dimension_trends:
                        dimension_trends[dim] = []
                    dimension_trends[dim].append(score)

        improvement_areas = []
        for dim, scores in dimension_trends.items():
            if len(scores) >= 3:
                # 计算趋势
                early_avg = statistics.mean(scores[:len(scores)//2])
                late_avg = statistics.mean(scores[len(scores)//2:])
                if late_avg < early_avg - 0.3:  # 下降趋势
                    improvement_areas.append(dim)
                elif statistics.mean(scores) < 6.0:  # 平均分低
                    improvement_areas.append(dim)

        return improvement_areas


class TrendAnalyzer:
    """趋势分析器"""

    def __init__(self):
        self.logger = get_logger(f"{__name__}.TrendAnalyzer")

    async def analyze_performance_trends(self, context: CareerAnalysisContext) -> List[PerformanceTrend]:
        """分析表现趋势"""
        try:
            evaluation_results = context.evaluation_results
            trends = []

            # 分析各维度的趋势
            dimensions = ["completeness", "clarity", "data_driven", "technical", "product"]

            for dimension in dimensions:
                trend = await self._analyze_dimension_trend(dimension, evaluation_results)
                if trend:
                    trends.append(trend)

            return trends

        except Exception as e:
            self.logger.error(f"Trend analysis failed: {str(e)}")
            return []

    async def _analyze_dimension_trend(self, dimension: str, evaluation_results: List[Dict]) -> Optional[PerformanceTrend]:
        """分析特定维度的趋势"""
        scores = []

        for result in evaluation_results:
            if "dimension_scores" in result:
                for dim_score in result["dimension_scores"]:
                    if dim_score.get("dimension") == dimension:
                        scores.append(dim_score.get("score", 0))

        if len(scores) < 2:
            return None

        # 计算趋势
        trend_direction = self._calculate_trend_direction(scores)
        trend_strength = self._calculate_trend_strength(scores)
        change_analysis = self._generate_change_analysis(scores, trend_direction)
        influencing_factors = self._identify_influencing_factors(scores)

        return PerformanceTrend(
            dimension=dimension,
            scores=scores,
            trend_direction=trend_direction,
            trend_strength=trend_strength,
            change_analysis=change_analysis,
            influencing_factors=influencing_factors
        )

    def _calculate_trend_direction(self, scores: List[float]) -> str:
        """计算趋势方向"""
        if len(scores) < 2:
            return "insufficient_data"

        # 使用线性回归计算趋势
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

    def _calculate_trend_strength(self, scores: List[float]) -> float:
        """计算趋势强度"""
        if len(scores) < 3:
            return 0.0

        # 计算相关系数作为趋势强度
        n = len(scores)
        x = list(range(n))

        x_mean = sum(x) / n
        y_mean = sum(scores) / n

        numerator = sum((x[i] - x_mean) * (scores[i] - y_mean) for i in range(n))
        x_var = sum((x[i] - x_mean) ** 2 for i in range(n))
        y_var = sum((scores[i] - y_mean) ** 2 for i in range(n))

        if x_var == 0 or y_var == 0:
            return 0.0

        correlation = numerator / math.sqrt(x_var * y_var)
        return abs(correlation)

    def _generate_change_analysis(self, scores: List[float], trend_direction: str) -> str:
        """生成变化分析"""
        if not scores:
            return "数据不足"

        avg_score = sum(scores) / len(scores)
        max_score = max(scores)
        min_score = min(scores)
        volatility = statistics.stdev(scores) if len(scores) > 1 else 0

        analysis_parts = []

        # 整体水平分析
        if avg_score >= 8.0:
            analysis_parts.append("整体表现优秀")
        elif avg_score >= 6.0:
            analysis_parts.append("整体表现良好")
        else:
            analysis_parts.append("整体表现有待提升")

        # 稳定性分析
        if volatility < 0.5:
            analysis_parts.append("表现稳定")
        elif volatility < 1.0:
            analysis_parts.append("表现有一定波动")
        else:
            analysis_parts.append("表现波动较大")

        # 趋势分析
        if trend_direction == "improving":
            analysis_parts.append("呈现上升趋势")
        elif trend_direction == "declining":
            analysis_parts.append("呈现下降趋势")
        else:
            analysis_parts.append("保持稳定")

        # 波动范围分析
        if max_score - min_score > 2.0:
            analysis_parts.append("最佳表现与最差表现差距较大")

        return "，".join(analysis_parts) + "。"

    def _identify_influencing_factors(self, scores: List[float]) -> List[str]:
        """识别影响因素"""
        factors = []

        # 分析异常点
        if len(scores) >= 3:
            mean_score = sum(scores) / len(scores)
            std_score = statistics.stdev(scores) if len(scores) > 1 else 0

            for i, score in enumerate(scores):
                if abs(score - mean_score) > 1.5 * std_score:
                    if score > mean_score:
                        factors.append(f"第{i+1}轮表现异常优秀")
                    else:
                        factors.append(f"第{i+1}轮表现异常偏低")

        # 分析连续变化
        consecutive_changes = 0
        for i in range(1, len(scores)):
            if abs(scores[i] - scores[i-1]) > 0.5:
                consecutive_changes += 1

        if consecutive_changes > len(scores) * 0.5:
            factors.append("表现波动较为频繁")

        return factors


class StrengthAnalyzer:
    """优势分析器"""

    def __init__(self):
        self.logger = get_logger(f"{__name__}.StrengthAnalyzer")

    async def analyze_strengths(self, context: CareerAnalysisContext) -> List[StrengthAnalysis]:
        """分析候选人的优势"""
        try:
            evaluation_results = context.evaluation_results
            interview_history = context.interview_history

            # 维度优势分析
            dimension_strengths = await self._analyze_dimension_strengths(evaluation_results)

            # 问题类型优势分析
            question_strengths = await self._analyze_question_strengths(interview_history, evaluation_results)

            # 进步优势分析
            progress_strengths = await self._analyze_progress_strengths(evaluation_results)

            # 合并和排序优势
            all_strengths = dimension_strengths + question_strengths + progress_strengths
            sorted_strengths = sorted(all_strengths, key=lambda x: x.score, reverse=True)

            return sorted_strengths[:5]  # 返回前5个优势

        except Exception as e:
            self.logger.error(f"Strength analysis failed: {str(e)}")
            return []

    async def _analyze_dimension_strengths(self, evaluation_results: List[Dict]) -> List[StrengthAnalysis]:
        """分析维度优势"""
        dimension_scores = {dim: [] for dim in ["completeness", "clarity", "data_driven", "technical", "product"]}

        for result in evaluation_results:
            if "dimension_scores" in result:
                for dim_score in result["dimension_scores"]:
                    dim = dim_score.get("dimension", "")
                    score = dim_score.get("score", 0)
                    if dim in dimension_scores:
                        dimension_scores[dim].append(score)

        strengths = []
        for dim, scores in dimension_scores.items():
            if scores:
                avg_score = sum(scores) / len(scores)
                if avg_score >= 7.0:  # 7分以上认为是优势
                    evidence = []
                    for i, score in enumerate(scores):
                        if score >= 8.0:
                            evidence.append(f"第{i+1}轮得分{score:.1f}")

                    strength = StrengthAnalysis(
                        strength=self._get_dimension_name(dim),
                        score=avg_score,
                        evidence=evidence,
                        demonstration_examples=self._get_demonstration_examples(dim, interview_history=context.interview_history),
                        utilization_suggestions=self._get_utilization_suggestions(dim),
                        related_positions=self._get_related_positions(dim)
                    )
                    strengths.append(strength)

        return strengths

    async def _analyze_question_strengths(self, interview_history: List[Dict], evaluation_results: List[Dict]) -> List[StrengthAnalysis]:
        """分析问题类型优势"""
        question_performance = {}

        for i, (interview, evaluation) in enumerate(zip(interview_history, evaluation_results)):
            if "question" in interview and "overall_score" in evaluation:
                category = interview.get("category", "unknown")
                score = evaluation["overall_score"]

                if category not in question_performance:
                    question_performance[category] = []
                question_performance[category].append(score)

        strengths = []
        for category, scores in question_performance.items():
            if scores:
                avg_score = sum(scores) / len(scores)
                if avg_score >= 7.5:  # 问题类型优势阈值更高
                    evidence = [f"该类型问题平均得分{avg_score:.1f}"]

                    strength = StrengthAnalysis(
                        strength=f"{category}问题回答能力",
                        score=avg_score,
                        evidence=evidence,
                        demonstration_examples=[],
                        utilization_suggestions=[f"在面试中主动展示{category}相关经验"],
                        related_positions=self._get_positions_for_category(category)
                    )
                    strengths.append(strength)

        return strengths

    async def _analyze_progress_strengths(self, evaluation_results: List[Dict]) -> List[StrengthAnalysis]:
        """分析进步优势"""
        if len(evaluation_results) < 3:
            return []

        scores = [r.get("overall_score", 0) for r in evaluation_results]

        # 检查是否有显著的进步趋势
        early_avg = sum(scores[:len(scores)//2]) / (len(scores)//2 if len(scores)//2 > 0 else 1)
        late_avg = sum(scores[len(scores)//2:]) / (len(scores) - len(scores)//2 if len(scores) > 1 else 1)

        if late_avg - early_avg >= 1.0:  # 显著进步
            evidence = [f"前期平均分{early_avg:.1f}，后期平均分{late_avg:.1f}"]

            strength = StrengthAnalysis(
                strength="学习和进步能力",
                score=late_avg,
                evidence=evidence,
                demonstration_examples=["在面试过程中表现持续改进"],
                utilization_suggestions=["强调快速学习能力和适应性"],
                related_positions=["需要快速学习的各类产品岗位"]
            )
            return [strength]

        return []

    def _get_dimension_name(self, dimension: str) -> str:
        """获取维度中文名"""
        name_mapping = {
            "completeness": "内容完整性",
            "clarity": "逻辑清晰度",
            "data_driven": "数据驱动思维",
            "technical": "技术理解深度",
            "product": "产品思维"
        }
        return name_mapping.get(dimension, dimension)

    def _get_demonstration_examples(self, dimension: str, interview_history: List[Dict]) -> List[str]:
        """获取展示例子"""
        examples = []

        for i, interview in enumerate(interview_history):
            answer = interview.get("answer", "")
            if len(answer) > 50:  # 有实质内容的回答
                examples.append(f"第{i+1}轮的回答体现了{self._get_dimension_name(dimension)}")
                if len(examples) >= 2:
                    break

        return examples

    def _get_utilization_suggestions(self, dimension: str) -> List[str]:
        """获取利用建议"""
        suggestions_map = {
            "completeness": [
                "在面试中详细阐述项目背景和结果",
                "使用STAR结构展示完整的思考过程"
            ],
            "clarity": [
                "用结构化的方式回答问题",
                "适当使用图表或举例说明复杂概念"
            ],
            "data_driven": [
                "在回答中引用具体数据和指标",
                "展示基于数据的决策过程"
            ],
            "technical": [
                "深入讨论技术选型的考虑因素",
                "展示对技术原理的理解"
            ],
            "product": [
                "从用户角度思考产品设计",
                "平衡技术可行性和商业价值"
            ]
        }
        return suggestions_map.get(dimension, ["继续发扬这一优势"])

    def _get_related_positions(self, dimension: str) -> List[str]:
        """获取相关职位"""
        positions_map = {
            "completeness": ["产品经理", "项目经理", "咨询顾问"],
            "clarity": ["产品经理", "分析师", "技术顾问"],
            "data_driven": ["数据产品经理", "策略产品经理", "商业分析师"],
            "technical": ["技术产品经理", "产品架构师", "技术顾问"],
            "product": ["产品经理", "产品总监", "创业者"]
        }
        return positions_map.get(dimension, ["产品经理"])

    def _get_positions_for_category(self, category: str) -> List[str]:
        """根据问题类型获取相关职位"""
        category_positions = {
            "project": ["产品经理", "项目经理", "产品运营"],
            "technical": ["技术产品经理", "产品架构师"],
            "strategy": ["策略产品经理", "商业分析师"],
            "behavioral": ["产品经理", "团队领导"],
            "opening": ["各类产品岗位"]
        }
        return category_positions.get(category, ["产品经理"])


class PositionMatchAnalyzer:
    """职位匹配分析器"""

    def __init__(self):
        self.logger = get_logger(f"{__name__}.PositionMatchAnalyzer")

    async def analyze_position_matches(self, context: CareerAnalysisContext) -> List[PositionGapAnalysis]:
        """分析职位匹配度"""
        try:
            # 获取候选人的当前能力水平
            current_capabilities = self._extract_current_capabilities(context)

            # 分析与各个目标职位的匹配度
            matches = []
            target_positions = context.target_positions if context.target_positions else POSITION_REQUIREMENTS.keys()

            for position_name in target_positions:
                if position_name in POSITION_REQUIREMENTS:
                    match_analysis = await self._analyze_single_position_match(
                        position_name,
                        POSITION_REQUIREMENTS[position_name],
                        current_capabilities,
                        context
                    )
                    matches.append(match_analysis)

            # 按匹配度排序
            matches.sort(key=lambda x: x.overall_readiness, reverse=True)
            return matches

        except Exception as e:
            self.logger.error(f"Position match analysis failed: {str(e)}")
            return []

    def _extract_current_capabilities(self, context: CareerAnalysisContext) -> Dict[str, float]:
        """提取候选人当前能力水平"""
        evaluation_results = context.evaluation_results

        # 计算各维度平均分
        dimension_scores = {dim: [] for dim in ["completeness", "clarity", "data_driven", "technical", "product"]}

        for result in evaluation_results:
            if "dimension_scores" in result:
                for dim_score in result["dimension_scores"]:
                    dim = dim_score.get("dimension", "")
                    score = dim_score.get("score", 0)
                    if dim in dimension_scores:
                        dimension_scores[dim].append(score)

        current_capabilities = {}
        for dim, scores in dimension_scores.items():
            if scores:
                current_capabilities[dim] = sum(scores) / len(scores)
            else:
                current_capabilities[dim] = 0.0

        return current_capabilities

    async def _analyze_single_position_match(self, position_name: str,
                                          position_requirement,
                                          current_capabilities: Dict[str, float],
                                          context: CareerAnalysisContext) -> PositionGapAnalysis:
        """分析单个职位的匹配度"""

        # 计算各维度差距
        gap_scores = {}
        bridging_plan = {}

        for dim, required_score in position_requirement.required_dimensions.items():
            current_score = current_capabilities.get(dim, 0)
            gap = max(0, required_score - current_score)
            gap_scores[dim] = gap

            if gap > 0:
                bridging_plan[dim] = self._generate_bridging_suggestions(dim, gap, context)

        # 计算整体准备度
        total_required = sum(position_requirement.required_dimensions.values())
        total_current = sum(current_capabilities.get(dim, 0) for dim in position_requirement.required_dimensions.keys())
        overall_readiness = min(100, (total_current / total_required) * 100) if total_required > 0 else 0

        # 识别最大差距
        biggest_gaps = sorted(gap_scores.items(), key=lambda x: x[1], reverse=True)[:3]
        biggest_gaps = [dim for dim, gap in biggest_gaps if gap > 0.5]

        # 估算准备时间
        estimated_prep_time = self._estimate_preparation_time(gap_scores)

        return PositionGapAnalysis(
            position=position_requirement,
            current_scores=current_capabilities,
            gap_scores=gap_scores,
            overall_readiness=overall_readiness,
            biggest_gaps=biggest_gaps,
            bridging_plan=bridging_plan,
            estimated_prep_time=estimated_prep_time
        )

    def _generate_bridging_suggestions(self, dimension: str, gap: float, context: CareerAnalysisContext) -> List[str]:
        """生成弥补建议"""
        suggestions_map = {
            "completeness": [
                "练习使用STAR法则回答行为问题",
                "提前准备项目经历的完整描述",
                "学习结构化表达方法"
            ],
            "clarity": [
                "练习金字塔原理等结构化思维方法",
                "多做即兴演讲练习",
                "学习使用连接词增强逻辑性"
            ],
            "data_driven": [
                "学习数据分析基础课程",
                "练习使用数据支撑观点",
                "关注行业数据和趋势"
            ],
            "technical": [
                "深入学习相关技术原理",
                "关注技术发展趋势",
                "参与技术讨论和分享"
            ],
            "product": [
                "学习用户研究方法",
                "练习商业案例分析",
                "关注产品商业模式"
            ]
        }

        base_suggestions = suggestions_map.get(dimension, ["持续提升相关能力"])

        # 根据差距大小调整建议强度
        if gap > 2.0:
            return ["重点关注该领域"] + base_suggestions
        elif gap > 1.0:
            return base_suggestions
        else:
            return base_suggestions[:1]  # 只给最重要的建议

    def _estimate_preparation_time(self, gap_scores: Dict[str, float]) -> str:
        """估算准备时间"""
        total_gap = sum(gap_scores.values())
        max_gap = max(gap_scores.values()) if gap_scores else 0

        if total_gap <= 1.0:
            return "1-2周"
        elif total_gap <= 2.5:
            return "1个月"
        elif total_gap <= 4.0:
            return "2-3个月"
        elif max_gap > 2.0:
            return "3-6个月"
        else:
            return "6个月以上"


class CareerAnalysisService:
    """职业分析服务主类"""

    def __init__(self):
        self.performance_analyzer = PerformanceAnalyzer()
        self.trend_analyzer = TrendAnalyzer()
        self.strength_analyzer = StrengthAnalyzer()
        self.position_match_analyzer = PositionMatchAnalyzer()
        self.logger = get_logger(__name__)

    async def generate_comprehensive_analysis(self, context: CareerAnalysisContext) -> Dict[str, Any]:
        """生成综合分析"""
        try:
            self.logger.info("Starting comprehensive career analysis")

            # 并行执行各项分析
            performance_task = self.performance_analyzer.analyze_comprehensive_performance(context)
            trends_task = self.trend_analyzer.analyze_performance_trends(context)
            strengths_task = self.strength_analyzer.analyze_strengths(context)
            position_matches_task = self.position_match_analyzer.analyze_position_matches(context)

            performance_analysis, trends, strengths, position_matches = await asyncio.gather(
                performance_task, trends_task, strengths_task, position_matches_task,
                return_exceptions=True
            )

            # 处理异常结果
            if isinstance(performance_analysis, Exception):
                self.logger.error(f"Performance analysis failed: {performance_analysis}")
                performance_analysis = {"error": "Performance analysis failed"}

            if isinstance(trends, Exception):
                self.logger.error(f"Trend analysis failed: {trends}")
                trends = []

            if isinstance(strengths, Exception):
                self.logger.error(f"Strength analysis failed: {strengths}")
                strengths = []

            if isinstance(position_matches, Exception):
                self.logger.error(f"Position match analysis failed: {position_matches}")
                position_matches = []

            # 整合分析结果
            comprehensive_result = {
                "performance_analysis": performance_analysis,
                "trends": trends,
                "strengths": strengths,
                "position_matches": position_matches,
                "analysis_metadata": {
                    "analysis_time": datetime.now().isoformat(),
                    "data_completeness": self._assess_data_completeness(context),
                    "confidence_level": self._calculate_confidence_level(context)
                }
            }

            self.logger.info("Comprehensive career analysis completed successfully")
            return comprehensive_result

        except Exception as e:
            self.logger.error(f"Comprehensive analysis failed: {str(e)}")
            raise

    def _assess_data_completeness(self, context: CareerAnalysisContext) -> str:
        """评估数据完整性"""
        total_rounds = len(context.interview_history)
        evaluation_results = len(context.evaluation_results)

        if total_rounds >= 10 and evaluation_results >= 10:
            return "excellent"
        elif total_rounds >= 7 and evaluation_results >= 7:
            return "good"
        elif total_rounds >= 5 and evaluation_results >= 5:
            return "fair"
        else:
            return "limited"

    def _calculate_confidence_level(self, context: CareerAnalysisContext) -> float:
        """计算置信度水平"""
        confidence_factors = []

        # 数据量因素
        total_rounds = len(context.interview_history)
        if total_rounds >= 10:
            confidence_factors.append(0.9)
        elif total_rounds >= 7:
            confidence_factors.append(0.8)
        elif total_rounds >= 5:
            confidence_factors.append(0.6)
        else:
            confidence_factors.append(0.4)

        # 数据一致性因素
        if len(context.interview_history) == len(context.evaluation_results):
            confidence_factors.append(0.9)
        else:
            confidence_factors.append(0.7)

        # 简历信息完整性因素
        if context.resume_analysis:
            confidence_factors.append(0.8)
        else:
            confidence_factors.append(0.5)

        # 目标明确性因素
        if context.target_positions:
            confidence_factors.append(0.8)
        else:
            confidence_factors.append(0.6)

        return sum(confidence_factors) / len(confidence_factors)