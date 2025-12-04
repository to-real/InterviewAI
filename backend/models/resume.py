"""
InterviewAI Resume Data Models
Pydantic models for resume parsing and analysis.
"""

from pydantic import BaseModel, Field
from typing import List, Dict, Optional
from datetime import datetime
from enum import Enum


class SkillLevel(str, Enum):
    """Skill proficiency levels."""
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"
    EXPERT = "expert"


class ProjectComplexity(str, Enum):
    """Project complexity levels."""
    SIMPLE = "simple"
    MODERATE = "moderate"
    COMPLEX = "complex"
    HIGHLY_COMPLEX = "highly_complex"


class BasicInfo(BaseModel):
    """Basic information extracted from resume."""
    name: Optional[str] = Field(None, description="Candidate full name")
    email: Optional[str] = Field(None, description="Email address")
    phone: Optional[str] = Field(None, description="Phone number")
    location: Optional[str] = Field(None, description="Location/City")
    linkedin: Optional[str] = Field(None, description="LinkedIn profile URL")
    github: Optional[str] = Field(None, description="GitHub profile URL")

    # Education
    education: List[Dict[str, str]] = Field(default_factory=list, description="Education background")

    # Skills
    technical_skills: List[str] = Field(default_factory=list, description="Technical skills")
    soft_skills: List[str] = Field(default_factory=list, description="Soft skills")

    # Experience
    total_years_experience: Optional[float] = Field(None, description="Total years of experience")
    current_role: Optional[str] = Field(None, description="Current job title")
    target_roles: List[str] = Field(default_factory=list, description="Target job titles")


class ProjectExperience(BaseModel):
    """Individual project or work experience."""
    project_name: str = Field(..., description="Project or company name")
    role: str = Field(..., description="Role in the project")
    duration: str = Field(..., description="Duration (e.g., 'Jan 2023 - Mar 2023')")

    # Description and responsibilities
    description: str = Field(..., description="Project description")
    responsibilities: List[str] = Field(default_factory=list, description="Key responsibilities")

    # Technologies and tools
    technologies: List[str] = Field(default_factory=list, description="Technologies used")
    tools: List[str] = Field(default_factory=list, description="Tools used")

    # Achievements and impact
    achievements: List[str] = Field(default_factory=list, description="Key achievements")
    quantifiable_metrics: List[str] = Field(default_factory=list, description="Quantifiable results")

    # Project characteristics
    complexity: ProjectComplexity = Field(ProjectComplexity.MODERATE, description="Project complexity")
    team_size: Optional[int] = Field(None, description="Team size")

    # Analysis fields
    technical_depth_score: float = Field(0.0, ge=0, le=10, description="Technical depth score")
    innovation_level: float = Field(0.0, ge=0, le=10, description="Innovation level score")
    leadership_demonstrated: bool = Field(False, description="Whether leadership was demonstrated")


class ResumeAnalysis(BaseModel):
    """Complete resume analysis result."""
    # Metadata
    analysis_timestamp: datetime = Field(default_factory=datetime.now)
    resume_text_length: int = Field(..., description="Length of original resume text")

    # Extracted information
    basic_info: BasicInfo = Field(..., description="Basic candidate information")
    experiences: List[ProjectExperience] = Field(..., description="Work/project experiences")

    # Analysis results
    strengths: List[str] = Field(default_factory=list, description="Identified strengths")
    weak_points: List[str] = Field(default_factory=list, description="Areas for improvement")
    missing_information: List[str] = Field(default_factory=list, description="Missing key information")

    # Competitive assessment
    overall_assessment: str = Field(..., description="Overall assessment of candidate")
    competitive_level: str = Field(..., description="Competitive level (e.g., 'Strong Candidate')")

    # Interview preparation guidance
    suggested_focus_areas: List[str] = Field(default_factory=list, description="Areas to focus on during interview")
    potential_questions: List[str] = Field(default_factory=list, description="Likely interview questions")

    # Scoring (0-10 scale)
    technical_proficiency: float = Field(0.0, ge=0, le=10, description="Technical proficiency score")
    communication_skills: float = Field(0.0, ge=0, le=10, description="Communication skills score")
    leadership_potential: float = Field(0.0, ge=0, le=10, description="Leadership potential score")
    innovation_aptitude: float = Field(0.0, ge=0, le=10, description="Innovation aptitude score")

    # Overall scoring
    overall_score: float = Field(0.0, ge=0, le=10, description="Overall candidate score")

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class ResumeAnalysisRequest(BaseModel):
    """Request model for resume analysis."""
    resume_text: str = Field(..., min_length=100, description="Resume text content")
    target_role: Optional[str] = Field(None, description="Target role for interview preparation")
    analysis_depth: str = Field("standard", description="Analysis depth: 'quick', 'standard', or 'detailed'")


class ResumeAnalysisResponse(BaseModel):
    """Response model for resume analysis."""
    success: bool = Field(..., description="Whether analysis was successful")
    analysis: Optional[ResumeAnalysis] = Field(None, description="Analysis results")
    processing_time: float = Field(..., description="Processing time in seconds")
    cost_used: float = Field(..., description="API cost used for analysis")
    message: str = Field(..., description="Status message")


# Model validation methods
class ResumeValidationMixin:
    """Mixin for resume model validation methods."""

    @staticmethod
    def validate_email(email: str) -> bool:
        """Validate email format."""
        import re
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return bool(re.match(pattern, email))

    @staticmethod
    def validate_phone(phone: str) -> bool:
        """Validate phone number format."""
        import re
        pattern = r'^[\d\s\-\+\(\)]{10,}$'
        return bool(re.match(pattern, phone))

    @staticmethod
    def assess_project_complexity(description: str, technologies: List[str]) -> ProjectComplexity:
        """Assess project complexity based on description and technologies."""
        complexity_indicators = {
            "simple": ["basic", "simple", "static", "minor"],
            "moderate": ["developed", "implemented", "designed"],
            "complex": ["architected", "scaled", "optimized", "integrated"],
            "highly_complex": ["led", "pioneered", "enterprise", "distributed"]
        }

        description_lower = description.lower()
        tech_complexity = len([t for t in technologies if any(keyword in t.lower()
                              for keyword in ["microservice", "kubernetes", "ml", "ai", "cloud"])])

        for complexity, keywords in complexity_indicators.items():
            if any(keyword in description_lower for keyword in keywords):
                if tech_complexity >= 2:
                    return ProjectComplexity.HIGHLY_COMPLEX
                elif complexity == "complex":
                    return ProjectComplexity.COMPLEX
                elif complexity == "moderate":
                    return ProjectComplexity.MODERATE
                else:
                    return ProjectComplexity.SIMPLE

        return ProjectComplexity.MODERATE


# Factory methods for creating models
class ResumeModelFactory:
    """Factory for creating resume models with validation."""

    @staticmethod
    def create_basic_info_from_dict(data: Dict) -> BasicInfo:
        """Create BasicInfo from dictionary with validation."""
        # Validate email if provided
        if data.get("email") and not ResumeValidationMixin.validate_email(data["email"]):
            data["email"] = None

        # Validate phone if provided
        if data.get("phone") and not ResumeValidationMixin.validate_phone(data["phone"]):
            data["phone"] = None

        return BasicInfo(**data)

    @staticmethod
    def create_project_experience_from_dict(data: Dict) -> ProjectExperience:
        """Create ProjectExperience from dictionary with complexity assessment."""
        # Auto-assess complexity if not provided
        if "complexity" not in data:
            data["complexity"] = ResumeValidationMixin.assess_project_complexity(
                data.get("description", ""),
                data.get("technologies", [])
            )

        return ProjectExperience(**data)