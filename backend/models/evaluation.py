"""
InterviewAI Evaluation Data Models
Pydantic models for scoring, evaluation, and feedback.
"""

from pydantic import BaseModel, Field
from typing import List, Dict, Optional, Any
from datetime import datetime
from enum import Enum

from .interview import InterviewQuestion, InterviewState


class EvaluationDimension(str, Enum):
    """Evaluation dimensions for scoring."""
    COMPLETENESS = "completeness"           # Content completeness
    CLARITY = "clarity"                     # Logical clarity
    DATA_DRIVEN = "data_driven"            # Data-driven approach
    TECHNICAL_DEPTH = "technical_depth"     # Technical understanding
    PRODUCT_THINKING = "product_thinking"   # Product thinking


class FeedbackType(str, Enum):
    """Types of feedback provided."""
    STRENGTH = "strength"                   # Positive feedback
    IMPROVEMENT = "improvement"             # Areas for improvement
    SUGGESTION = "suggestion"               # Specific suggestions
    EXAMPLE = "example"                     # Good examples


class DimensionScore(BaseModel):
    """Score for a single evaluation dimension."""
    dimension: EvaluationDimension = Field(..., description="Evaluation dimension")
    score: float = Field(..., ge=0, le=10, description="Score for this dimension (0-10)")
    reasoning: str = Field(..., description="Reasoning for this score")
    evidence: List[str] = Field(default_factory=list, description="Supporting evidence from answer")
    weight: float = Field(1.0, description="Weight of this dimension in overall score")

    # Historical context
    previous_score: Optional[float] = Field(None, description="Previous score for comparison")
    improvement_trend: str = Field("stable", description="Trend: improving, declining, stable")

    # Specific indicators
    strength_indicators: List[str] = Field(default_factory=list, description="Positive indicators found")
    weakness_indicators: List[str] = Field(default_factory=list, description="Negative indicators found")


class EvaluationResult(BaseModel):
    """Complete evaluation result for a single answer."""
    # Identification
    session_id: str = Field(..., description="Interview session ID")
    round_number: int = Field(..., description="Interview round number")
    question_id: str = Field(..., description="ID of the question being evaluated")
    evaluation_timestamp: datetime = Field(default_factory=datetime.now)

    # Question context
    question_summary: str = Field(..., description="Brief summary of the question")
    question_type: str = Field(..., description="Type of question")
    expected_points: List[str] = Field(default_factory=list, description="Expected key points")

    # Answer context
    answer_summary: str = Field(..., description="Brief summary of user's answer")
    answer_length: int = Field(..., description="Length of answer in words")
    response_time_seconds: int = Field(..., description="Time taken to respond")

    # Dimension scores
    dimension_scores: Dict[EvaluationDimension, DimensionScore] = Field(..., description="Scores by dimension")

    # Overall evaluation
    overall_score: float = Field(..., ge=0, le=10, description="Overall score (0-10)")
    performance_level: str = Field(..., description="Performance level (excellent/good/average/poor)")
    grade: str = Field(..., description="Letter grade (A/B/C/D/F)")

    # Detailed feedback
    strengths: List[str] = Field(default_factory=list, description="Key strengths demonstrated")
    weaknesses: List[str] = Field(default_factory=list, description="Key areas for improvement")
    detailed_feedback: str = Field(..., description="Comprehensive feedback text")

    # Actionable recommendations
    improvement_suggestions: List[str] = Field(default_factory=list, description="Specific improvement suggestions")
    next_steps: List[str] = Field(default_factory=list, description="Recommended next steps")

    # Evaluation metadata
    evaluation_model: str = Field(..., description="Model used for evaluation")
    confidence_score: float = Field(..., ge=0, le=1, description="Confidence in evaluation")
    processing_time_seconds: float = Field(..., description="Time taken for evaluation")

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class PerformanceTrend(BaseModel):
    """Performance trend over multiple rounds."""
    dimension: EvaluationDimension = Field(..., description="Evaluation dimension")
    scores: List[float] = Field(..., description="Scores over time")
    round_numbers: List[int] = Field(..., description="Round numbers for scores")

    # Trend analysis
    trend_direction: str = Field(..., description="Trend: improving/stable/declining")
    trend_strength: float = Field(..., ge=0, le=1, description="Strength of trend")
    average_score: float = Field(..., description="Average score")
    score_variance: float = Field(..., description="Variance in scores")

    # Performance consistency
    consistency_score: float = Field(..., ge=0, le=10, description="Consistency of performance")
    best_round: int = Field(..., description="Best performing round")
    worst_round: int = Field(..., description="Worst performing round")


class OverallPerformance(BaseModel):
    """Overall performance analysis across entire interview."""
    # Session identification
    session_id: str = Field(..., description="Interview session ID")
    analysis_timestamp: datetime = Field(default_factory=datetime.now)
    total_rounds: int = Field(..., description="Total rounds completed")

    # Overall scoring
    overall_average_score: float = Field(..., ge=0, le=10, description="Overall average score")
    dimension_averages: Dict[EvaluationDimension, float] = Field(..., description="Average score by dimension")

    # Performance distribution
    score_distribution: Dict[str, int] = Field(default_factory=dict, description="Distribution of scores")
    performance_grades: Dict[str, int] = Field(default_factory=dict, description="Distribution of grades")

    # Performance trends
    performance_trends: List[PerformanceTrend] = Field(default_factory=list, description="Trends by dimension")
    overall_trend: str = Field(..., description="Overall performance trend")

    # Strengths and weaknesses analysis
    top_strengths: List[str] = Field(default_factory=list, description="Top 3 strengths")
    top_weaknesses: List[str] = Field(default_factory=list, description="Top 3 weaknesses")
    consistency_score: float = Field(..., ge=0, le=10, description="Overall consistency")

    # Question type performance
    performance_by_question_type: Dict[str, float] = Field(default_factory=dict, description="Performance by question type")

    # Engagement and communication
    average_response_time: float = Field(..., description="Average response time")
    communication_effectiveness: float = Field(..., ge=0, le=10, description="Communication effectiveness")
    engagement_level: str = Field(..., description="Engagement level")

    # Comparative analysis
    percentile_rank: Optional[float] = Field(None, description="Percentile rank compared to similar candidates")
    skill_level_assessment: str = Field(..., description="Overall skill level assessment")


class ImprovementArea(BaseModel):
    """Specific area for improvement."""
    area_name: str = Field(..., description="Name of improvement area")
    current_level: float = Field(..., ge=0, le=10, description="Current performance level")
    target_level: float = Field(..., ge=0, le=10, description="Target performance level")
    priority: str = Field(..., description="Priority level: high/medium/low")

    # Gap analysis
    gap_analysis: str = Field(..., description="Analysis of current vs target gap")
    root_causes: List[str] = Field(default_factory=list, description="Root causes of performance gap")

    # Improvement planning
    estimated_timeline: str = Field(..., description="Estimated time to improve")
    required_effort: str = Field(..., description="Level of effort required")
    success_metrics: List[str] = Field(default_factory=list, description="Metrics to measure improvement")


class LearningResource(BaseModel):
    """Learning resource for improvement."""
    resource_type: str = Field(..., description="Type: book/course/article/video/project")
    title: str = Field(..., description="Resource title")
    description: str = Field(..., description="Brief description")
    url: Optional[str] = Field(None, description="URL if online resource")
    difficulty_level: str = Field(..., description="Difficulty: beginner/intermediate/advanced")
    time_commitment: str = Field(..., description="Estimated time to complete")
    relevance_score: float = Field(..., ge=0, le=1, description="Relevance to improvement area")


class ActionItem(BaseModel):
    """Specific action item for improvement."""
    action: str = Field(..., description="Specific action to take")
    description: str = Field(..., description="Detailed description of action")
    difficulty: str = Field(..., description="Difficulty: easy/medium/hard")
    estimated_time: str = Field(..., description="Estimated time to complete")
    dependencies: List[str] = Field(default_factory=list, description="Prerequisites or dependencies")

    # Success criteria
    success_criteria: str = Field(..., description="How to measure success")
    measurable_outcomes: List[str] = Field(default_factory=list, description="Measurable outcomes")

    # Resources and support
    recommended_resources: List[LearningResource] = Field(default_factory=list, description="Learning resources")
    support_needed: List[str] = Field(default_factory=list, description="Support or help needed")


class LearningPlan(BaseModel):
    """Structured learning plan for improvement."""
    # Plan identification
    plan_name: str = Field(..., description="Name of learning plan")
    target_role: str = Field(..., description="Target role or level")
    creation_date: datetime = Field(default_factory=datetime.now)
    target_completion_date: Optional[datetime] = Field(None, description="Target completion date")

    # Focus areas
    improvement_areas: List[ImprovementArea] = Field(..., description="Areas to improve")
    primary_focus: str = Field(..., description="Primary focus area")

    # Learning structure
    milestones: List[str] = Field(default_factory=list, description="Learning milestones")
    action_items: List[ActionItem] = Field(..., description="Specific action items")
    weekly_goals: List[str] = Field(default_factory=list, description="Weekly learning goals")

    # Resource allocation
    weekly_commitment_hours: int = Field(..., description="Weekly time commitment in hours")
    total_estimated_hours: int = Field(..., description="Total estimated hours")
    budget_considerations: Optional[str] = Field(None, description="Budget for courses/resources")

    # Progress tracking
    progress_percentage: float = Field(0, ge=0, le=100, description="Overall progress percentage")
    completed_milestones: List[str] = Field(default_factory=list, description="Completed milestones")
    completed_action_items: List[str] = Field(default_factory=list, description="Completed actions")

    # Success metrics
    success_metrics: List[str] = Field(..., description="How to measure plan success")
    expected_outcomes: List[str] = Field(default_factory=list, description="Expected outcomes")


class CareerAdvice(BaseModel):
    """Comprehensive career advice and recommendations."""
    # Session context
    session_id: str = Field(..., description="Interview session ID")
    generation_timestamp: datetime = Field(default_factory=datetime.now)
    target_role: str = Field(..., description="Target role for advice")

    # Overall assessment
    overall_performance_summary: str = Field(..., description="Summary of overall performance")
    current_skill_level: str = Field(..., description="Assessment of current skill level")
    market_readiness: str = Field(..., description="Readiness for target role market")

    # Strengths and advantages
    key_strengths: List[str] = Field(..., description="Top strengths identified")
    competitive_advantages: List[str] = Field(default_factory=list, description="Competitive advantages")
    unique_value_proposition: str = Field(..., description="Unique value proposition")

    # Improvement areas and plans
    critical_improvement_areas: List[ImprovementArea] = Field(..., description="Most critical areas to improve")
    learning_plan: Optional[LearningPlan] = Field(None, description="Structured learning plan")

    # Short-term recommendations (next 1-3 months)
    immediate_actions: List[str] = Field(..., description="Immediate actions to take")
    quick_wins: List[str] = Field(default_factory=list, description="Quick improvement opportunities")
    interview_preparation_tips: List[str] = Field(default_factory=list, description="Specific interview prep tips")

    # Long-term recommendations (3-12 months)
    career_trajectory: str = Field(..., description="Recommended career trajectory")
    skill_development_roadmap: List[str] = Field(default_factory=list, description="Long-term skill development")
    networking_strategies: List[str] = Field(default_factory=list, description="Networking and personal branding")

    # Market positioning
    salary_expectations: Optional[str] = Field(None, description="Salary expectations guidance")
    industry_trends: List[str] = Field(default_factory=list, description="Relevant industry trends")
    next_role_preparation: List[str] = Field(default_factory=list, description="Preparation for next role")

    # Motivation and encouragement
    motivational_summary: str = Field(..., description="Motivational summary and encouragement")
    success_probability: str = Field(..., description="Assessed probability of success")


# Utility functions for evaluation models
class EvaluationModelUtils:
    """Utility functions for evaluation models."""

    @staticmethod
    def calculate_overall_score(dimension_scores: Dict[EvaluationDimension, float]) -> float:
        """Calculate overall score from dimension scores."""
        weights = {
            EvaluationDimension.COMPLETENESS: 0.25,
            EvaluationDimension.CLARITY: 0.25,
            EvaluationDimension.DATA_DRIVEN: 0.20,
            EvaluationDimension.TECHNICAL_DEPTH: 0.15,
            EvaluationDimension.PRODUCT_THINKING: 0.15
        }

        weighted_sum = sum(score * weights[dim] for dim, score in dimension_scores.items())
        return round(weighted_sum, 1)

    @staticmethod
    def determine_performance_level(score: float) -> str:
        """Determine performance level from score."""
        if score >= 8.5:
            return "excellent"
        elif score >= 7.0:
            return "good"
        elif score >= 5.5:
            return "average"
        else:
            return "poor"

    @staticmethod
    def determine_grade(score: float) -> str:
        """Determine letter grade from score."""
        if score >= 9.0:
            return "A"
        elif score >= 8.0:
            return "B+"
        elif score >= 7.0:
            return "B"
        elif score >= 6.0:
            return "C+"
        elif score >= 5.0:
            return "C"
        else:
            return "F"

    @staticmethod
    def analyze_trend(scores: List[float]) -> tuple:
        """Analyze trend in scores."""
        if len(scores) < 2:
            return "stable", 0.0

        # Simple linear regression for trend
        x = list(range(len(scores)))
        n = len(scores)
        sum_x = sum(x)
        sum_y = sum(scores)
        sum_xy = sum(x[i] * scores[i] for i in range(n))
        sum_x2 = sum(x[i] ** 2 for i in range(n))

        slope = (n * sum_xy - sum_x * sum_y) / (n * sum_x2 - sum_x ** 2)

        if slope > 0.1:
            trend = "improving"
        elif slope < -0.1:
            trend = "declining"
        else:
            trend = "stable"

        return trend, abs(slope)