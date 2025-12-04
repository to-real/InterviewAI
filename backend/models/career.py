"""
Career Advice Models
职业建议数据模型，定义所有与职业发展建议相关的数据结构
"""

from typing import Dict, List, Optional, Any
from pydantic import BaseModel, Field, validator
from enum import Enum
from datetime import datetime


class ImprovementArea(BaseModel):
    """改进领域模型"""
    area: str = Field(..., description="改进领域名称")
    current_level: float = Field(..., ge=0, le=10, description="当前水平")
    target_level: float = Field(..., ge=0, le=10, description="目标水平")
    gap_score: float = Field(..., description="差距分数")
    priority: str = Field(..., description="优先级：high/medium/low")
    gap_analysis: str = Field(..., description="差距分析")
    improvement_actions: List[str] = Field(default_factory=list, description="改进行动列表")
    learning_resources: List[Dict[str, str]] = Field(default_factory=list, description="学习资源")
    estimated_timeline: str = Field(..., description="预估时间")
    success_metrics: List[str] = Field(default_factory=list, description="成功指标")


class StrengthAnalysis(BaseModel):
    """优势分析模型"""
    strength: str = Field(..., description="优势名称")
    score: float = Field(..., ge=0, le=10, description="优势分数")
    evidence: List[str] = Field(default_factory=list, description="证据来源")
    demonstration_examples: List[str] = Field(default_factory=list, description="展示例子")
    utilization_suggestions: List[str] = Field(default_factory=list, description="利用建议")
    related_positions: List[str] = Field(default_factory=list, description="相关职位")


class PerformanceTrend(BaseModel):
    """表现趋势模型"""
    dimension: str = Field(..., description="评估维度")
    scores: List[float] = Field(..., description="各轮分数")
    trend_direction: str = Field(..., description="趋势方向：improving/stable/declining")
    trend_strength: float = Field(..., ge=0, le=1, description="趋势强度")
    change_analysis: str = Field(..., description="变化分析")
    influencing_factors: List[str] = Field(default_factory=list, description="影响因素")


class PositionRequirement(BaseModel):
    """职位要求模型"""
    position_name: str = Field(..., description="职位名称")
    required_dimensions: Dict[str, float] = Field(..., description="各维度要求分数")
    key_skills: List[str] = Field(default_factory=list, description="关键技能")
    experience_requirements: str = Field(..., description="经验要求")
    typical_companies: List[str] = Field(default_factory=list, description="典型公司")
    salary_range: Optional[str] = Field(None, description="薪资范围")
    career_progression: List[str] = Field(default_factory=list, description="职业发展路径")


class PositionGapAnalysis(BaseModel):
    """职位差距分析模型"""
    position: PositionRequirement = Field(..., description="目标职位")
    current_scores: Dict[str, float] = Field(..., description="当前分数")
    gap_scores: Dict[str, float] = Field(..., description="差距分数")
    overall_readiness: float = Field(..., ge=0, le=100, description="整体准备度")
    biggest_gaps: List[str] = Field(default_factory=list, description="最大差距领域")
    bridging_plan: Dict[str, List[str]] = Field(default_factory=dict, description="弥补计划")
    estimated_prep_time: str = Field(..., description="预估准备时间")


class LearningResource(BaseModel):
    """学习资源模型"""
    title: str = Field(..., description="资源标题")
    description: str = Field(..., description="资源描述")
    resource_type: str = Field(..., description="资源类型：article/video/course/book/podcast")
    difficulty_level: str = Field(..., description="难度级别：beginner/intermediate/advanced")
    duration: Optional[str] = Field(None, description="学习时长")
    url: Optional[str] = Field(None, description="资源链接")
    author: Optional[str] = Field(None, description="作者/机构")
    rating: Optional[float] = Field(None, ge=0, le=5, description="评分")
    tags: List[str] = Field(default_factory=list, description="标签")
    prerequisites: List[str] = Field(default_factory=list, description="前置要求")
    learning_objectives: List[str] = Field(default_factory=list, description="学习目标")


class ActionPlan(BaseModel):
    """行动计划模型"""
    action_id: str = Field(..., description="行动ID")
    title: str = Field(..., description="行动标题")
    description: str = Field(..., description="行动描述")
    category: str = Field(..., description="行动类别")
    priority: str = Field(..., description="优先级")
    difficulty: str = Field(..., description="难度级别")
    estimated_time: str = Field(..., description="预估时间")
    dependencies: List[str] = Field(default_factory=list, description="依赖项")
    resources: List[str] = Field(default_factory=list, description="所需资源")
    success_criteria: List[str] = Field(default_factory=list, description="成功标准")
    milestones: List[Dict[str, Any]] = Field(default_factory=list, description="里程碑")
    status: str = Field(default="pending", description="状态")


class CareerAdvice(BaseModel):
    """职业建议主模型"""
    # 基础信息
    candidate_name: str = Field(..., description="候选人姓名")
    analysis_date: datetime = Field(default_factory=datetime.now, description="分析日期")
    total_rounds: int = Field(..., description="面试总轮数")

    # 整体表现
    overall_performance: str = Field(..., description="整体表现总结")
    overall_score: float = Field(..., ge=0, le=10, description="总体分数")
    performance_grade: str = Field(..., description="表现等级")
    key_highlights: List[str] = Field(default_factory=list, description="关键亮点")

    # 详细分析
    strengths: List[StrengthAnalysis] = Field(default_factory=list, description="优势分析")
    improvement_areas: List[ImprovementArea] = Field(default_factory=list, description="改进领域")
    performance_trends: List[PerformanceTrend] = Field(default_factory=list, description="表现趋势")

    # 职业匹配分析
    position_matches: List[PositionGapAnalysis] = Field(default_factory=list, description="职位匹配分析")
    career_readiness_score: float = Field(..., ge=0, le=100, description="职业准备度分数")
    recommended_positions: List[str] = Field(default_factory=list, description="推荐职位")

    # 改进计划
    action_plan: List[ActionPlan] = Field(default_factory=list, description="行动计划")
    learning_roadmap: Dict[str, List[LearningResource]] = Field(default_factory=dict, description="学习路线图")
    timeline_plan: Dict[str, List[str]] = Field(default_factory=dict, description="时间规划")

    # 资源和建议
    recommended_resources: List[LearningResource] = Field(default_factory=list, description="推荐资源")
    interview_tips: List[str] = Field(default_factory=list, description="面试技巧")
    networking_suggestions: List[str] = Field(default_factory=list, description="人脉建议")

    # 后续步骤
    immediate_next_steps: List[str] = Field(default_factory=list, description="立即行动步骤")
    short_term_goals: List[str] = Field(default_factory=list, description="短期目标（1-3个月）")
    long_term_goals: List[str] = Field(default_factory=list, description="长期目标（3-12个月）")

    # 元数据
    analysis_metadata: Dict[str, Any] = Field(default_factory=dict, description="分析元数据")
    confidence_score: float = Field(..., ge=0, le=1, description="置信度分数")
    disclaimer: str = Field(default="本建议基于AI分析，仅供参考", description="免责声明")

    @validator('overall_score')
    def validate_overall_score(cls, v):
        if not 0 <= v <= 10:
            raise ValueError('Overall score must be between 0 and 10')
        return v

    @validator('performance_grade')
    def validate_performance_grade(cls, v):
        valid_grades = ['A+', 'A', 'A-', 'B+', 'B', 'B-', 'C+', 'C', 'C-', 'D']
        if v not in valid_grades:
            raise ValueError(f'Performance grade must be one of {valid_grades}')
        return v


class AdviceTemplate(BaseModel):
    """建议模板模型"""
    template_id: str = Field(..., description="模板ID")
    template_name: str = Field(..., description="模板名称")
    template_category: str = Field(..., description="模板类别")
    score_range: tuple = Field(..., description="适用分数范围")
    template_content: str = Field(..., description="模板内容")
    variables: List[str] = Field(default_factory=list, description="变量列表")
    usage_count: int = Field(default=0, description="使用次数")
    effectiveness_score: Optional[float] = Field(None, description="有效性评分")


class CareerAnalysisContext(BaseModel):
    """职业分析上下文"""
    resume_analysis: Dict[str, Any] = Field(..., description="简历分析结果")
    interview_history: List[Dict[str, Any]] = Field(..., description="面试历史记录")
    evaluation_results: List[Dict[str, Any]] = Field(..., description="评估结果")
    target_positions: List[str] = Field(default_factory=list, description="目标职位")
    experience_level: str = Field(..., description="经验水平")
    industry_focus: Optional[str] = Field(None, description="行业关注")
    career_goals: Optional[str] = Field(None, description="职业目标")
    time_constraint: Optional[str] = Field(None, description="时间限制")
    learning_preference: Optional[str] = Field(None, description="学习偏好")


# 预定义的职位要求数据
POSITION_REQUIREMENTS = {
    "AI产品经理": PositionRequirement(
        position_name="AI产品经理",
        required_dimensions={
            "completeness": 7.5,
            "clarity": 8.0,
            "data_driven": 8.5,
            "technical": 7.0,
            "product": 8.5
        },
        key_skills=["AI技术理解", "产品设计", "数据分析", "项目管理", "用户研究"],
        experience_requirements="2-5年产品经验，1-3年AI相关经验",
        typical_companies=["百度", "阿里", "腾讯", "字节跳动", "商汤", "旷视"],
        salary_range="25-50K/月",
        career_progression=["产品经理", "高级产品经理", "产品总监", "VP of Product"]
    ),
    "数据产品经理": PositionRequirement(
        position_name="数据产品经理",
        required_dimensions={
            "completeness": 7.0,
            "clarity": 7.5,
            "data_driven": 9.0,
            "technical": 7.5,
            "product": 8.0
        },
        key_skills=["数据分析", "数据挖掘", "BI工具", "SQL", "AB测试"],
        experience_requirements="2-4年数据分析或产品经验",
        typical_companies=["阿里", "美团", "滴滴", "京东", "字节跳动"],
        salary_range="20-45K/月",
        career_progression=["数据分析师", "数据产品经理", "高级数据产品经理", "数据产品总监"]
    ),
    "策略产品经理": PositionRequirement(
        position_name="策略产品经理",
        required_dimensions={
            "completeness": 8.0,
            "clarity": 8.5,
            "data_driven": 8.0,
            "technical": 6.5,
            "product": 9.0
        },
        key_skills=["战略分析", "市场研究", "商业模式", "竞争分析", "商业敏感度"],
        experience_requirements="3-6年产品经验，有策略制定经验",
        typical_companies=["腾讯", "阿里", "美团", "滴滴", "小红书"],
        salary_range="30-60K/月",
        career_progression=["产品经理", "策略产品经理", "高级策略PM", "战略总监"]
    ),
    "技术产品经理": PositionRequirement(
        position_name="技术产品经理",
        required_dimensions={
            "completeness": 7.0,
            "clarity": 7.5,
            "data_driven": 7.5,
            "technical": 8.5,
            "product": 7.5
        },
        key_skills=["技术背景", "系统设计", "API设计", "架构理解", "技术沟通"],
        experience_requirements="3-5年技术或产品经验，技术背景优先",
        typical_companies=["阿里云", "腾讯云", "华为云", "字节跳动", "百度"],
        salary_range="25-50K/月",
        career_progression=["技术产品经理", "高级技术PM", "产品技术总监", "CTO助理"]
    )
}