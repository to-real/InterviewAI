"""
Feedback Service
反馈生成服务，提供模板化基础反馈和LLM个性化建议
"""

import json
import asyncio
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from enum import Enum

from ..evaluation_service import DimensionScore, DimensionType
from ..utils.logger import get_logger
from ..config.settings import settings

logger = get_logger(__name__)


class FeedbackType:
    """反馈类型"""
    POSITIVE = "positive"        # 正面反馈
    CONSTRUCTIVE = "constructive"  # 建设性反馈
    ENCOURAGING = "encouraging"   # 鼓励性反馈
    SUGGESTION = "suggestion"     # 改进建议


@dataclass
class FeedbackContent:
    """反馈内容"""
    type: str
    content: str
    priority: int  # 优先级 1-5


class FeedbackTemplate:
    """反馈模板系统"""

    def __init__(self):
        self.templates = self._load_templates()
        self.learning_resources = self._load_learning_resources()

    def _load_templates(self) -> Dict[str, Dict]:
        """加载反馈模板"""
        return {
            DimensionType.COMPLETENESS: {
                "excellent": [
                    "你的回答非常完整，内容丰富，信息全面！",
                    "回答的完整性很好，涵盖了问题的各个方面。",
                    "内容充实，逻辑清晰，展现了良好的表达能力。"
                ],
                "good": [
                    "回答较为完整，可以考虑补充更多细节。",
                    "内容基本完整，建议在XX方面进一步展开。",
                    "整体不错，可以适当增加一些具体例子。"
                ],
                "needs_improvement": [
                    "回答偏短，建议使用STAR结构来组织内容。",
                    "可以补充更多细节来增强回答的完整性。",
                    "建议从背景、任务、行动、结果四个方面来组织回答。"
                ]
            },
            DimensionType.CLARITY: {
                "excellent": [
                    "表达非常清晰，逻辑性强，容易理解！",
                    "逻辑清晰，结构化程度高，表达效果很好。",
                    "思路清晰，表达有条理，展现了良好的逻辑思维能力。"
                ],
                "good": [
                    "表达基本清晰，可以进一步优化结构。",
                    "逻辑基本清晰，建议使用更多连接词增强连贯性。",
                    "表达不错，可以进一步提升结构的层次感。"
                ],
                "needs_improvement": [
                    "建议增强表达的结构化程度，可以使用'首先、其次、最后'等连接词。",
                    "可以提升逻辑的连贯性，让表达更加流畅。",
                    "建议先梳理思路，再进行表达，会让内容更清晰。"
                ]
            },
            DimensionType.DATA_DRIVEN: {
                "excellent": [
                    "数据支撑非常充分，量化表达很有说服力！",
                    "很好地运用了数据来支撑观点，体现了数据驱动思维。",
                    "量化数据使用得当，增强了回答的可信度。"
                ],
                "good": [
                    "提供了一些数据支撑，可以考虑增加更多量化指标。",
                    "有数据意识，建议补充更多具体的数据。",
                    "可以尝试用更多数字来量化你的成果和影响。"
                ],
                "needs_improvement": [
                    "建议补充更多量化数据来支撑你的观点。",
                    "可以考虑加入具体的数字、百分比等量化指标。",
                    "试着思考：如何用数据来证明你说的话？"
                ]
            },
            DimensionType.TECHNICAL_DEPTH: {
                "excellent": [
                    "技术理解很深入，展现了扎实的专业基础！",
                    "技术细节把握准确，体现了良好的技术素养。",
                    "对技术原理的理解到位，专业性强。"
                ],
                "good": [
                    "技术理解基本到位，可以进一步深化技术细节。",
                    "具备一定的技术基础，建议加强对技术原理的理解。",
                    "技术表达不错，可以增加更多技术实现的思考。"
                ],
                "needs_improvement": [
                    "建议加强对技术细节的理解和表达。",
                    "可以深入学习相关技术原理，提升技术深度。",
                    "建议多关注技术选型背后的原理和权衡。"
                ]
            },
            DimensionType.PRODUCT_THINKING: {
                "excellent": [
                    "产品思维很全面，能够平衡用户需求、技术和商业价值！",
                    "展现了优秀的综合产品思维，考虑问题很全面。",
                    "产品意识很强，能够从多个角度思考问题。"
                ],
                "good": [
                    "有一定的产品思维，建议加强对用户需求的分析。",
                    "产品思考基本到位，可以考虑更多商业价值角度。",
                    "可以进一步平衡用户、技术和商业的关系。"
                ],
                "needs_improvement": [
                    "建议加强用户需求洞察，多从用户角度思考问题。",
                    "可以增加对技术可行性和商业价值的思考。",
                    "建议培养综合的产品思维，考虑更全面的因素。"
                ]
            }
        }

    def _load_learning_resources(self) -> Dict[str, List[Dict]]:
        """加载学习资源"""
        return {
            DimensionType.COMPLETENESS: [
                {
                    "title": "STAR面试法则详解",
                    "description": "学习如何用STAR结构化方法回答面试问题",
                    "type": "article",
                    "difficulty": "beginner"
                },
                {
                    "title": "如何完整回答行为面试问题",
                    "description": "提升回答完整性的实用技巧",
                    "type": "video",
                    "difficulty": "intermediate"
                }
            ],
            DimensionType.CLARITY: [
                {
                    "title": "结构化表达训练",
                    "description": "提升逻辑表达能力的方法和技巧",
                    "type": "course",
                    "difficulty": "intermediate"
                },
                {
                    "title": "金字塔原理",
                    "description": "经典的结构化思考与表达方法",
                    "type": "book",
                    "difficulty": "advanced"
                }
            ],
            DimensionType.DATA_DRIVEN: [
                {
                    "title": "数据驱动的产品思维",
                    "description": "如何用数据指导产品决策",
                    "type": "article",
                    "difficulty": "intermediate"
                },
                {
                    "title": "如何量化产品成果",
                    "description": "产品经理必备的数据技能",
                    "type": "video",
                    "difficulty": "beginner"
                }
            ],
            DimensionType.TECHNICAL_DEPTH: [
                {
                    "title": "AI产品经理技术基础",
                    "description": "AI产品经理需要了解的技术知识",
                    "type": "course",
                    "difficulty": "intermediate"
                },
                {
                    "title": "RAG技术原理与应用",
                    "description": "深入理解RAG技术及其在产品中的应用",
                    "type": "article",
                    "difficulty": "advanced"
                }
            ],
            DimensionType.PRODUCT_THINKING: [
                {
                    "title": "产品思维方法论",
                    "description": "培养系统性产品思维的方法",
                    "type": "book",
                    "difficulty": "intermediate"
                },
                {
                    "title": "用户体验设计指南",
                    "description": "从用户角度思考产品设计",
                    "type": "course",
                    "difficulty": "beginner"
                }
            ]
        }

    def get_template_feedback(self, dimension: str, score: float) -> List[str]:
        """获取模板化反馈"""
        templates = self.templates.get(dimension, {})

        if score >= 8.0:
            return templates.get("excellent", ["表现优秀！"])
        elif score >= 6.0:
            return templates.get("good", ["表现良好"])
        else:
            return templates.get("needs_improvement", ["还有提升空间"])

    def get_learning_resources(self, dimension: str, score: float) -> List[Dict]:
        """获取学习资源推荐"""
        if score >= 7.0:
            return []  # 分数较高时不推荐基础资源

        resources = self.learning_resources.get(dimension, [])
        # 根据分数调整难度
        if score < 4.0:
            return [r for r in resources if r["difficulty"] == "beginner"]
        else:
            return [r for r in resources if r["difficulty"] in ["beginner", "intermediate"]]


class FeedbackService:
    """反馈服务主类"""

    def __init__(self):
        self.template_system = FeedbackTemplate()

    async def generate_feedback(self, dimension_scores: List[DimensionScore],
                              overall_score: float,
                              use_llm: bool = True) -> Dict[str, Any]:
        """生成综合反馈（混合模式）"""
        try:
            # 1. 生成模板化基础反馈
            template_feedback = self._generate_template_feedback(dimension_scores, overall_score)

            # 2. 生成个性化建议（如果启用LLM）
            personalized_suggestions = []
            learning_resources = []

            if use_llm:
                try:
                    # 这里可以集成LLM生成个性化建议
                    # 由于成本考虑，目前先用规则生成
                    personalized_suggestions = await self._generate_personalized_suggestions(dimension_scores)
                    learning_resources = self._generate_learning_resources(dimension_scores)
                except Exception as e:
                    logger.warning(f"LLM feedback generation failed: {str(e)}, using template only")
            else:
                # 仅使用模板
                learning_resources = self._generate_learning_resources(dimension_scores)

            # 3. 组合反馈
            feedback = {
                "overall_assessment": template_feedback["overall"],
                "dimension_feedback": template_feedback["dimensions"],
                "strengths": template_feedback["strengths"],
                "improvement_areas": template_feedback["improvements"],
                "personalized_suggestions": personalized_suggestions,
                "learning_resources": learning_resources,
                "encouragement": self._generate_encouragement(overall_score),
                "feedback_metadata": {
                    "overall_score": overall_score,
                    "feedback_type": "hybrid" if use_llm else "template",
                    "generation_timestamp": self._get_timestamp()
                }
            }

            return feedback

        except Exception as e:
            logger.error(f"Feedback generation failed: {str(e)}")
            raise

    def _generate_template_feedback(self, dimension_scores: List[DimensionScore],
                                  overall_score: float) -> Dict[str, Any]:
        """生成模板化反馈"""
        dimension_feedback = {}
        strengths = []
        improvements = []

        for score in dimension_scores:
            templates = self.template_system.get_template_feedback(score.dimension, score.score)
            dimension_feedback[score.dimension] = templates[0]  # 取第一个模板

            if score.score >= 8.0:
                strengths.append({
                    "dimension": score.dimension,
                    "description": templates[0]
                })
            elif score.score < 6.0:
                improvements.append({
                    "dimension": score.dimension,
                    "description": templates[0],
                    "suggestions": templates[1:] if len(templates) > 1 else []
                })

        # 生成总体评价
        if overall_score >= 8.5:
            overall = "优秀的表现！你的回答质量很高，展现了良好的综合能力。"
        elif overall_score >= 7.0:
            overall = "表现良好！继续保持，在某些方面还有提升空间。"
        elif overall_score >= 5.5:
            overall = "表现中等，基础不错，建议在薄弱环节多加练习。"
        else:
            overall = "还有较大提升空间，建议针对薄弱环节进行重点改进。"

        return {
            "overall": overall,
            "dimensions": dimension_feedback,
            "strengths": strengths,
            "improvements": improvements
        }

    async def _generate_personalized_suggestions(self, dimension_scores: List[DimensionScore]) -> List[str]:
        """生成个性化建议（混合模式：规则+预留LLM接口）"""
        suggestions = []

        # 基于规则的个性化建议
        for score in dimension_scores:
            if score.score < 6.0:
                if score.dimension == DimensionType.COMPLETENESS:
                    suggestions.append(
                        "建议在下次回答时，先花30秒梳理思路，确保涵盖问题的核心要点。"
                    )
                elif score.dimension == DimensionType.DATA_DRIVEN:
                    suggestions.append(
                        "在准备回答时，主动思考：'我可以用什么数据来支撑这个观点？'"
                    )
                elif score.dimension == DimensionType.PRODUCT_THINKING:
                    suggestions.append(
                        "尝试建立用户画像，思考'如果是我的目标用户，他们会关心什么？'"
                    )

        # TODO: 这里可以集成LLM生成更个性化的建议
        # async with anthropic.AsyncClient() as client:
        #     response = await client.messages.create(...)
        #     suggestions.extend(llm_suggestions)

        return suggestions

    def _generate_learning_resources(self, dimension_scores: List[DimensionScore]) -> List[Dict]:
        """生成学习资源推荐"""
        resources = []

        for score in dimension_scores:
            if score.score < 7.0:
                dimension_resources = self.template_system.get_learning_resources(
                    score.dimension, score.score
                )
                for resource in dimension_resources:
                    resources.append({
                        "dimension": score.dimension,
                        "title": resource["title"],
                        "description": resource["description"],
                        "type": resource["type"],
                        "difficulty": resource["difficulty"]
                    })

        # 去重（避免重复推荐相同资源）
        seen_titles = set()
        unique_resources = []
        for resource in resources:
            if resource["title"] not in seen_titles:
                unique_resources.append(resource)
                seen_titles.add(resource["title"])

        return unique_resources[:5]  # 最多推荐5个资源

    def _generate_encouragement(self, overall_score: float) -> str:
        """生成鼓励性反馈"""
        if overall_score >= 8.0:
            return "继续保持这种优秀的表现！你的专业能力给人留下深刻印象。"
        elif overall_score >= 6.0:
            return "你的表现很不错，继续努力，相信会越来越出色！"
        elif overall_score >= 4.0:
            return "每次练习都是进步的机会，坚持下去就会有收获！"
        else:
            return "不要灰心，每个优秀的产品经理都经历过这个阶段。"

    def _get_timestamp(self) -> str:
        """获取时间戳"""
        from datetime import datetime
        return datetime.now().isoformat()

    async def generate_quick_feedback(self, dimension_scores: List[DimensionScore],
                                     overall_score: float) -> str:
        """生成快速反馈（简化版本，用于实时场景）"""
        template_feedback = self._generate_template_feedback(dimension_scores, overall_score)

        quick_feedback = f"{template_feedback['overall']}\n\n"

        if template_feedback["strengths"]:
            quick_feedback += "💪 优势表现：\n"
            for strength in template_feedback["strengths"][:2]:  # 最多显示2个优势
                quick_feedback += f"• {strength['description']}\n"

        if template_feedback["improvements"]:
            quick_feedback += "\n🎯 改进建议：\n"
            for improvement in template_feedback["improvements"][:2]:  # 最多显示2个建议
                quick_feedback += f"• {improvement['description']}\n"

        quick_feedback += f"\n{self._generate_encouragement(overall_score)}"

        return quick_feedback