"""
Evaluation Service
独立的评估服务模块，提供回答质量评估和维度评分功能
从Interviewer中提取，供Interviewer和Scorer共同使用
"""

import re
import json
from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass
from enum import Enum

from ..models.interview import InterviewQuestion, QuestionType
from ..models.resume import ResumeAnalysis
from ..utils.logger import get_logger

logger = get_logger(__name__)


@dataclass
class EvaluationContext:
    """评估上下文"""
    question: InterviewQuestion
    answer: str
    resume_analysis: Optional[ResumeAnalysis] = None
    conversation_history: Optional[List[Dict]] = None
    current_round: int = 1
    follow_up_count: int = 0


@dataclass
class DimensionScore:
    """单维度评分"""
    dimension: str
    score: float  # 0-10分
    reasons: List[str]  # 评分理由
    confidence: float  # 置信度 0-1

    def to_dict(self) -> Dict[str, Any]:
        return {
            "dimension": self.dimension,
            "score": self.score,
            "reasons": self.reasons,
            "confidence": self.confidence
        }


class DimensionType:
    """评估维度类型"""
    COMPLETENESS = "completeness"      # 内容完整性 (25%)
    CLARITY = "clarity"               # 逻辑清晰度 (25%)
    DATA_DRIVEN = "data_driven"       # 数据支撑 (20%)
    TECHNICAL_DEPTH = "technical"     # 技术深度 (15%)
    PRODUCT_THINKING = "product"      # 产品思维 (15%)

    WEIGHTS = {
        COMPLETENESS: 0.25,
        CLARITY: 0.25,
        DATA_DRIVEN: 0.20,
        TECHNICAL_DEPTH: 0.15,
        PRODUCT_THINKING: 0.15
    }


class AnswerEvaluator:
    """回答评估器"""

    def __init__(self):
        self.patterns = self._load_evaluation_patterns()

    def _load_evaluation_patterns(self) -> Dict[str, Dict]:
        """加载评估模式"""
        return {
            "star_structure": {
                "indicators": [
                    "背景", "情况", "任务", "目标", "行动", "措施",
                    "结果", "成果", "background", "situation",
                    "task", "action", "result"
                ],
                "weight": 0.3
            },
            "quantitative_data": {
                "patterns": [
                    r'\d+%', r'\d+倍', r'\d+个', r'\d+次', r'\d+万', r'\d+千',
                    r'从\d+到\d+', r'提升\d+%?', r'降低\d+%?'
                ],
                "weight": 0.4
            },
            "technical_terms": {
                "keywords": [
                    "算法", "模型", "架构", "API", "数据库", "前端", "后端",
                    "AI", "机器学习", "深度学习", "数据分析", "用户体验",
                    "技术选型", "技术架构", "系统设计", "性能优化"
                ],
                "weight": 0.3
            }
        }

    async def evaluate_dimensions(self, context: EvaluationContext) -> List[DimensionScore]:
        """评估所有维度"""
        scores = []

        # 1. 内容完整性评估
        completeness_score = await self._evaluate_completeness(context)
        scores.append(completeness_score)

        # 2. 逻辑清晰度评估
        clarity_score = await self._evaluate_clarity(context)
        scores.append(clarity_score)

        # 3. 数据支撑评估
        data_score = await self._evaluate_data_driven(context)
        scores.append(data_score)

        # 4. 技术深度评估
        tech_score = await self._evaluate_technical_depth(context)
        scores.append(tech_score)

        # 5. 产品思维评估（新增）
        product_score = await self._evaluate_product_thinking(context)
        scores.append(product_score)

        return scores

    async def _evaluate_completeness(self, context: EvaluationContext) -> DimensionScore:
        """评估内容完整性"""
        answer = context.answer
        question = context.question

        # 基础指标
        word_count = len([word for word in answer.replace('，', ' ').replace('。', ' ').split() if word.strip()])
        sentence_count = answer.count('。') + answer.count('!') + answer.count('?') + 1

        # 完整性评分逻辑
        score = 0.0
        reasons = []

        # 长度评分 (40%)
        if 50 <= word_count <= 200:
            score += 4.0
            reasons.append("回答长度适中，内容较为完整")
        elif 20 <= word_count < 50:
            score += 2.5
            reasons.append("回答偏短，可以补充更多细节")
        elif word_count < 20:
            score += 1.0
            reasons.append("回答过短，内容不够完整")
        else:
            score += 3.0
            reasons.append("回答较长，信息丰富")

        # 结构评分 (30%)
        has_star_structure = self._check_star_structure(answer)
        if has_star_structure:
            score += 3.0
            reasons.append("使用了STAR结构，逻辑清晰")
        else:
            score += 1.5
            reasons.append("建议使用STAR结构增强逻辑性")

        # 针对性评分 (30%)
        relevance = self._assess_relevance(question, answer)
        if relevance >= 0.8:
            score += 3.0
            reasons.append("回答针对性强，直接回应问题")
        elif relevance >= 0.5:
            score += 2.0
            reasons.append("回答基本针对问题，但可以更聚焦")
        else:
            score += 1.0
            reasons.append("回答针对性有待提升")

        confidence = 0.85 if has_star_structure else 0.75

        return DimensionScore(
            dimension=DimensionType.COMPLETENESS,
            score=min(score, 10.0),
            reasons=reasons,
            confidence=confidence
        )

    async def _evaluate_clarity(self, context: EvaluationContext) -> DimensionScore:
        """评估逻辑清晰度"""
        answer = context.answer

        score = 0.0
        reasons = []

        # 结构化程度 (40%)
        structure_score = self._evaluate_structure(answer)
        score += structure_score * 4.0

        if structure_score >= 0.8:
            reasons.append("表达结构化程度高，逻辑清晰")
        elif structure_score >= 0.5:
            reasons.append("有一定结构，可以进一步优化")
        else:
            reasons.append("建议提升表达的结构化程度")

        # 连贯性 (30%)
        coherence_score = self._evaluate_coherence(answer)
        score += coherence_score * 3.0

        if coherence_score >= 0.8:
            reasons.append("逻辑连贯，表达流畅")
        else:
            reasons.append("可以增强逻辑的连贯性")

        # 简洁性 (30%)
        conciseness_score = self._evaluate_conciseness(answer)
        score += conciseness_score * 3.0

        if conciseness_score >= 0.8:
            reasons.append("表达简洁明了")
        else:
            reasons.append("可以进一步精炼表达")

        confidence = 0.8

        return DimensionScore(
            dimension=DimensionType.CLARITY,
            score=min(score, 10.0),
            reasons=reasons,
            confidence=confidence
        )

    async def _evaluate_data_driven(self, context: EvaluationContext) -> DimensionScore:
        """评估数据支撑"""
        answer = context.answer
        question = context.question

        score = 0.0
        reasons = []

        # 量化数据检测 (50%)
        data_points = self._extract_data_points(answer)
        if len(data_points) >= 3:
            score += 5.0
            reasons.append(f"提供了丰富的量化数据({len(data_points)}个)")
        elif len(data_points) >= 1:
            score += 3.0
            reasons.append(f"提供了部分量化数据({len(data_points)}个)")
        else:
            score += 1.0
            reasons.append("建议补充更多量化数据支撑观点")

        # 数据质量评估 (30%)
        data_quality = self._evaluate_data_quality(data_points)
        score += data_quality * 3.0

        if data_quality >= 0.8:
            reasons.append("数据质量高，具有说服力")
        elif data_quality >= 0.5:
            reasons.append("数据有一定参考价值")
        else:
            reasons.append("建议提供更具体的数据")

        # 数据相关性 (20%)
        data_relevance = self._evaluate_data_relevance(question, data_points)
        score += data_relevance * 2.0

        if data_relevance >= 0.8:
            reasons.append("数据与问题高度相关")
        else:
            reasons.append("可以提供更相关的数据支撑")

        confidence = 0.85 if len(data_points) > 0 else 0.6

        return DimensionScore(
            dimension=DimensionType.DATA_DRIVEN,
            score=min(score, 10.0),
            reasons=reasons,
            confidence=confidence
        )

    async def _evaluate_technical_depth(self, context: EvaluationContext) -> DimensionScore:
        """评估技术深度"""
        answer = context.answer
        question = context.question

        score = 0.0
        reasons = []

        # 技术术语使用 (40%)
        tech_terms = self._extract_technical_terms(answer)
        if len(tech_terms) >= 3:
            score += 4.0
            reasons.append("技术术语使用丰富，体现专业背景")
        elif len(tech_terms) >= 1:
            score += 2.5
            reasons.append("有一定技术术语使用")
        else:
            score += 1.0
            reasons.append("可以适当增加技术细节表达")

        # 技术理解深度 (30%)
        tech_depth = self._evaluate_technical_understanding(answer, tech_terms)
        score += tech_depth * 3.0

        if tech_depth >= 0.8:
            reasons.append("展现出良好的技术理解深度")
        elif tech_depth >= 0.5:
            reasons.append("技术理解基本到位")
        else:
            reasons.append("可以进一步深化技术理解")

        # 技术应用场景 (30%)
        application_score = self._evaluate_technical_application(answer, question)
        score += application_score * 3.0

        if application_score >= 0.8:
            reasons.append("能够结合实际应用场景谈技术")
        else:
            reasons.append("可以增加技术应用场景的描述")

        confidence = 0.8 if len(tech_terms) > 0 else 0.5

        return DimensionScore(
            dimension=DimensionType.TECHNICAL_DEPTH,
            score=min(score, 10.0),
            reasons=reasons,
            confidence=confidence
        )

    async def _evaluate_product_thinking(self, context: EvaluationContext) -> DimensionScore:
        """评估产品思维（新增维度）"""
        answer = context.answer
        question = context.question

        score = 0.0
        reasons = []

        # 用户需求洞察 (35%)
        user_insight = self._evaluate_user_insight(answer)
        score += user_insight * 3.5

        if user_insight >= 0.8:
            reasons.append("能够从用户角度思考问题，体现用户需求洞察")
        elif user_insight >= 0.5:
            reasons.append("有一定的用户意识，可以进一步加强")
        else:
            reasons.append("建议增加用户视角和需求分析")

        # 技术可行性分析 (30%)
        feasibility_analysis = self._evaluate_feasibility_analysis(answer)
        score += feasibility_analysis * 3.0

        if feasibility_analysis >= 0.8:
            reasons.append("具备良好的技术可行性分析能力")
        elif feasibility_analysis >= 0.5:
            reasons.append("能够考虑技术实现的基本可行性")
        else:
            reasons.append("可以加强技术可行性的思考")

        # 商业价值思考 (35%)
        business_value = self._evaluate_business_value(answer)
        score += business_value * 3.5

        if business_value >= 0.8:
            reasons.append("能够考虑商业价值和市场影响")
        elif business_value >= 0.5:
            reasons.append("有一定的商业意识")
        else:
            reasons.append("可以增加商业价值的思考")

        confidence = 0.75

        return DimensionScore(
            dimension=DimensionType.PRODUCT_THINKING,
            score=min(score, 10.0),
            reasons=reasons,
            confidence=confidence
        )

    # 辅助方法
    def _check_star_structure(self, answer: str) -> bool:
        """检查是否使用STAR结构"""
        patterns = self.patterns["star_structure"]["indicators"]
        return any(indicator in answer for indicator in patterns)

    def _assess_relevance(self, question: InterviewQuestion, answer: str) -> float:
        """评估回答相关性"""
        question_words = set(question.question.split())
        answer_words = set(answer.split())

        if not question_words:
            return 0.5

        overlap = len(question_words & answer_words)
        relevance = overlap / len(question_words)
        return min(relevance * 2, 1.0)

    def _evaluate_structure(self, answer: str) -> float:
        """评估表达结构化程度"""
        # 检查是否有明确的逻辑连接词
        connectors = ["首先", "其次", "然后", "最后", "总之", "因此", "所以", "但是"]
        connector_count = sum(1 for conn in connectors if conn in answer)

        # 检查是否有编号或分点
        has_numbering = bool(re.search(r'[一二三四五六七八九十1-9][、\.：]', answer))

        # 计算结构化分数
        structure_score = 0.0
        structure_score += min(connector_count * 0.2, 0.5)
        if has_numbering:
            structure_score += 0.3
        if self._check_star_structure(answer):
            structure_score += 0.2

        return min(structure_score, 1.0)

    def _evaluate_coherence(self, answer: str) -> float:
        """评估逻辑连贯性"""
        # 简化的连贯性评估
        sentences = [s.strip() for s in answer.split('。') if s.strip()]
        if len(sentences) <= 1:
            return 0.5

        # 检查逻辑连接词
        logical_connectors = ["因此", "所以", "但是", "然而", "另外", "此外", "同时"]
        connector_count = sum(1 for conn in logical_connectors if conn in answer)

        coherence_score = min(connector_count / len(sentences), 1.0)
        return max(coherence_score, 0.3)  # 最低0.3分

    def _evaluate_conciseness(self, answer: str) -> float:
        """评估表达简洁性"""
        words = answer.split()
        word_count = len(words)

        # 理想长度是50-150字
        if 50 <= word_count <= 150:
            return 1.0
        elif word_count < 50:
            return 0.7  # 太短可能信息不足
        elif word_count <= 200:
            return 0.8
        else:
            return 0.6  # 太长可能不够简洁

    def _extract_data_points(self, answer: str) -> List[str]:
        """提取量化数据点"""
        data_points = []
        patterns = self.patterns["quantitative_data"]["patterns"]

        for pattern in patterns:
            matches = re.findall(pattern, answer)
            data_points.extend(matches)

        return list(set(data_points))  # 去重

    def _evaluate_data_quality(self, data_points: List[str]) -> float:
        """评估数据质量"""
        if not data_points:
            return 0.0

        # 检查数据的具体性和可信度
        quality_score = 0.0
        for point in data_points:
            if '%' in point and any(char.isdigit() for char in point):
                quality_score += 0.3  # 百分比数据
            elif '万' in point or '千' in point:
                quality_score += 0.4  # 规模数据
            elif re.search(r'\d+-\d+', point):
                quality_score += 0.3  # 范围数据

        return min(quality_score / len(data_points), 1.0)

    def _evaluate_data_relevance(self, question: InterviewQuestion, data_points: List[str]) -> float:
        """评估数据相关性"""
        if not data_points:
            return 0.0

        # 简化的相关性评估
        question_keywords = set(question.question.split())
        relevant_count = 0

        for point in data_points:
            # 如果数据点包含问题中的关键词，认为相关
            if any(keyword in point for keyword in question_keywords):
                relevant_count += 1

        return relevant_count / len(data_points) if data_points else 0.0

    def _extract_technical_terms(self, answer: str) -> List[str]:
        """提取技术术语"""
        tech_keywords = self.patterns["technical_terms"]["keywords"]
        found_terms = []

        for term in tech_keywords:
            if term in answer:
                found_terms.append(term)

        return found_terms

    def _evaluate_technical_understanding(self, answer: str, tech_terms: List[str]) -> float:
        """评估技术理解深度"""
        if not tech_terms:
            return 0.3

        # 检查是否有解释性内容
        explanation_indicators = ["原理", "机制", "原因", "方法", "实现", "方案"]
        has_explanation = any(indicator in answer for indicator in explanation_indicators)

        # 检查是否有对比或选择
        comparison_indicators = ["对比", "比较", "选择", "优势", "劣势"]
        has_comparison = any(indicator in answer for indicator in comparison_indicators)

        understanding_score = 0.5  # 基础分
        if has_explanation:
            understanding_score += 0.3
        if has_comparison:
            understanding_score += 0.2

        return min(understanding_score, 1.0)

    def _evaluate_technical_application(self, answer: str, question: InterviewQuestion) -> float:
        """评估技术应用场景"""
        application_indicators = ["应用", "场景", "实践", "项目", "落地", "实现"]
        application_count = sum(1 for indicator in application_indicators if indicator in answer)

        return min(application_count * 0.3, 1.0)

    def _evaluate_user_insight(self, answer: str) -> float:
        """评估用户需求洞察"""
        user_indicators = ["用户", "客户", "需求", "痛点", "体验", "场景", "用户画像"]
        insight_count = sum(1 for indicator in user_indicators if indicator in answer)

        # 检查是否有深度的用户分析
        deep_indicators = ["调研", "反馈", "数据", "分析", "洞察"]
        has_deep_analysis = any(indicator in answer for indicator in deep_indicators)

        insight_score = min(insight_count * 0.2, 0.6)
        if has_deep_analysis:
            insight_score += 0.4

        return min(insight_score, 1.0)

    def _evaluate_feasibility_analysis(self, answer: str) -> float:
        """评估技术可行性分析"""
        feasibility_indicators = ["可行", "实现", "难度", "挑战", "风险", "资源"]
        feasibility_count = sum(1 for indicator in feasibility_indicators if indicator in answer)

        # 检查是否有具体的可行性分析
        specific_indicators = ["技术栈", "架构", "方案", "时间", "成本"]
        has_specific = any(indicator in answer for indicator in specific_indicators)

        feasibility_score = min(feasibility_count * 0.2, 0.6)
        if has_specific:
            feasibility_score += 0.4

        return min(feasibility_score, 1.0)

    def _evaluate_business_value(self, answer: str) -> float:
        """评估商业价值思考"""
        business_indicators = ["商业", "市场", "价值", "收益", "成本", "ROI", "KPI"]
        business_count = sum(1 for indicator in business_indicators if indicator in answer)

        # 检查是否有具体的商业分析
        specific_indicators = ["竞争", "差异化", "模式", "变现", "增长"]
        has_specific = any(indicator in answer for indicator in specific_indicators)

        business_score = min(business_count * 0.2, 0.6)
        if has_specific:
            business_score += 0.4

        return min(business_score, 1.0)


class EvaluationService:
    """评估服务主类"""

    def __init__(self):
        self.evaluator = AnswerEvaluator()

    async def evaluate_answer(self, context: EvaluationContext) -> Dict[str, Any]:
        """评估回答（完整流程）"""
        try:
            # 评估各维度
            dimension_scores = await self.evaluator.evaluate_dimensions(context)

            # 计算综合评分
            overall_score = self._calculate_overall_score(dimension_scores)

            # 确定等级
            grade = self._determine_grade(overall_score)

            # 生成评估摘要
            summary = self._generate_summary(dimension_scores, overall_score)

            return {
                "dimension_scores": [score.to_dict() for score in dimension_scores],
                "overall_score": overall_score,
                "grade": grade,
                "summary": summary,
                "evaluation_metadata": {
                    "question_type": context.question.question_type.value,
                    "answer_length": len(context.answer),
                    "evaluation_timestamp": self._get_timestamp()
                }
            }

        except Exception as e:
            logger.error(f"Evaluation failed: {str(e)}")
            raise

    async def evaluate_dimensions_only(self, context: EvaluationContext) -> List[DimensionScore]:
        """仅评估维度（用于Interviewer的追问决策）"""
        return await self.evaluator.evaluate_dimensions(context)

    def _calculate_overall_score(self, dimension_scores: List[DimensionScore]) -> float:
        """计算综合评分"""
        total_score = 0.0
        total_weight = 0.0

        for score in dimension_scores:
            weight = DimensionType.WEIGHTS.get(score.dimension, 0.2)
            total_score += score.score * weight
            total_weight += weight

        return round(total_score / total_weight, 2) if total_weight > 0 else 0.0

    def _determine_grade(self, score: float) -> str:
        """确定等级"""
        if score >= 9.0:
            return "A"
        elif score >= 8.0:
            return "A-"
        elif score >= 7.0:
            return "B+"
        elif score >= 6.0:
            return "B"
        elif score >= 5.0:
            return "B-"
        elif score >= 4.0:
            return "C+"
        elif score >= 3.0:
            return "C"
        else:
            return "D"

    def _generate_summary(self, dimension_scores: List[DimensionScore], overall_score: float) -> str:
        """生成评估摘要"""
        # 找出最好和最差的维度
        scores_by_dimension = {score.dimension: score.score for score in dimension_scores}
        best_dimension = max(scores_by_dimension.items(), key=lambda x: x[1])
        worst_dimension = min(scores_by_dimension.items(), key=lambda x: x[1])

        dimension_names = {
            DimensionType.COMPLETENESS: "内容完整性",
            DimensionType.CLARITY: "逻辑清晰度",
            DimensionType.DATA_DRIVEN: "数据支撑",
            DimensionType.TECHNICAL_DEPTH: "技术深度",
            DimensionType.PRODUCT_THINKING: "产品思维"
        }

        summary = f"综合评分: {overall_score}/10 ({self._determine_grade(overall_score)}级)\n"
        summary += f"表现最好: {dimension_names.get(best_dimension[0], best_dimension[0])} ({best_dimension[1]}/10)\n"

        if worst_dimension[1] < 6.0:
            summary += f"需要提升: {dimension_names.get(worst_dimension[0], worst_dimension[0])} ({worst_dimension[1]}/10)"

        return summary

    def _get_timestamp(self) -> str:
        """获取时间戳"""
        from datetime import datetime
        return datetime.now().isoformat()