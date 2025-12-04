"""
Test InterviewAI Data Models
Tests that all models can be imported, instantiated, and validated correctly.
"""

import pytest
from datetime import datetime, timedelta
from typing import List

def test_resume_models():
    """Test resume-related models."""
    print("Testing resume models...")

    from models.resume import BasicInfo, ProjectExperience, ResumeAnalysis, ResumeAnalysisRequest

    # Test BasicInfo
    basic_info = BasicInfo(
        name="John Doe",
        email="john@example.com",
        phone="+1-555-1234",
        technical_skills=["Python", "React", "Machine Learning"],
        soft_skills=["Communication", "Leadership"],
        total_years_experience=5.0,
        current_role="Software Engineer"
    )
    assert basic_info.name == "John Doe"
    assert len(basic_info.technical_skills) == 3

    # Test ProjectExperience
    project = ProjectExperience(
        project_name="AI Chatbot",
        role="Lead Developer",
        duration="Jan 2023 - Jun 2023",
        description="Developed an AI-powered customer service chatbot",
        responsibilities=["Led development team", "Designed architecture"],
        technologies=["Python", "TensorFlow", "FastAPI"],
        achievements=["Improved customer satisfaction by 30%"],
        quantifiable_metrics=["30% improvement", "50% reduction in response time"],
        complexity="complex"
    )
    assert project.project_name == "AI Chatbot"
    assert len(project.technologies) == 3

    # Test ResumeAnalysis
    analysis = ResumeAnalysis(
        resume_text_length=2000,
        basic_info=basic_info,
        experiences=[project],
        strengths=["Strong technical background", "Leadership experience"],
        weak_points=["Limited experience with cloud deployment"],
        overall_assessment="Strong candidate with solid technical foundation",
        competitive_level="Strong Candidate",
        overall_score=8.2
    )
    assert analysis.resume_text_length == 2000
    assert len(analysis.experiences) == 1
    assert analysis.overall_score == 8.2

    # Test ResumeAnalysisRequest
    request = ResumeAnalysisRequest(
        resume_text="Sample resume text...",
        target_role="AI Product Manager",
        analysis_depth="standard"
    )
    assert request.target_role == "AI Product Manager"
    assert request.analysis_depth == "standard"

    print("✓ Resume models working correctly")


def test_interview_models():
    """Test interview-related models."""
    print("Testing interview models...")

    from models.interview import (
        InterviewQuestion, QuestionType, UserAnswer, ConversationRound,
        InterviewState, InterviewPhase, InterviewRequest
    )

    # Test InterviewQuestion
    question = InterviewQuestion(
        question_id="q_001",
        question="Tell me about a challenging project you worked on.",
        question_type=QuestionType.PROJECT_DEEP_DIVE,
        category="Project Experience",
        why_ask="Assess problem-solving and technical depth",
        expected_points=["Technical challenges", "Solution approach", "Results"],
        difficulty_level="medium"
    )
    assert question.question_type == QuestionType.PROJECT_DEEP_DIVE
    assert len(question.expected_points) == 3

    # Test UserAnswer
    answer = UserAnswer(
        answer_text="I worked on a complex AI system that processed millions of records daily...",
        time_spent_seconds=45,
        word_count=52,
        structured_response=True,
        contains_data=True,
        contains_technical_details=True,
        confidence_level=8
    )
    assert answer.word_count == 52
    assert answer.structured_response is True

    # Test ConversationRound
    round_data = ConversationRound(
        round_number=1,
        session_id="session_123",
        phase=InterviewPhase.WELCOME,
        question=question,
        user_answer=answer
    )
    assert round_data.round_number == 1
    assert round_data.phase == InterviewPhase.WELCOME

    print("✓ Interview models working correctly")


def test_evaluation_models():
    """Test evaluation-related models."""
    print("Testing evaluation models...")

    from models.evaluation import (
        DimensionScore, EvaluationDimension, EvaluationResult,
        OverallPerformance, PerformanceTrend
    )

    # Test DimensionScore
    dimension_score = DimensionScore(
        dimension=EvaluationDimension.TECHNICAL_DEPTH,
        score=8.5,
        reasoning="Shows good understanding of technical concepts",
        evidence=["Mentioned specific algorithms", "Explained architecture decisions"],
        weight=0.15,
        strength_indicators=["Technical accuracy", "Depth of knowledge"],
        weakness_indicators=[]
    )
    assert dimension_score.dimension == EvaluationDimension.TECHNICAL_DEPTH
    assert dimension_score.score == 8.5

    # Test PerformanceTrend
    trend = PerformanceTrend(
        dimension=EvaluationDimension.PRODUCT_THINKING,
        scores=[6.5, 7.2, 7.8, 8.1],
        round_numbers=[1, 2, 3, 4],
        trend_direction="improving",
        trend_strength=0.8,
        average_score=7.4,
        score_variance=0.3,
        consistency_score=7.5,
        best_round=4,
        worst_round=1
    )
    assert trend.trend_direction == "improving"
    assert len(trend.scores) == 4

    print("✓ Evaluation models working correctly")


def test_model_validation():
    """Test model validation and error handling."""
    print("Testing model validation...")

    from models.resume import BasicInfo
    from pydantic import ValidationError

    # Test valid model creation
    valid_info = BasicInfo(name="John Doe", email="john@example.com")
    assert valid_info.name == "John Doe"

    # Test invalid email (should be set to None by validation)
    invalid_info = BasicInfo(name="Jane Doe", email="invalid-email")
    assert invalid_info.email is None  # Should be None due to validation

    print("✓ Model validation working correctly")


def test_model_serialization():
    """Test model serialization to/from JSON."""
    print("Testing model serialization...")

    from models.resume import BasicInfo, ProjectExperience
    import json

    # Create a model instance
    basic_info = BasicInfo(
        name="Alice Smith",
        email="alice@example.com",
        technical_skills=["Python", "React", "ML"]
    )

    # Serialize to JSON
    json_data = basic_info.json()
    assert isinstance(json_data, str)
    assert "Alice Smith" in json_data

    # Deserialize from JSON
    parsed_info = BasicInfo.parse_raw(json_data)
    assert parsed_info.name == "Alice Smith"
    assert parsed_info.email == "alice@example.com"

    print("✓ Model serialization working correctly")


def test_cross_model_relationships():
    """Test relationships between different model types."""
    print("Testing cross-model relationships...")

    from models.resume import BasicInfo, ResumeAnalysis
    from models.interview import InterviewState, InterviewPhase
    from models.evaluation import EvaluationResult, DimensionScore, EvaluationDimension

    # Create related models
    basic_info = BasicInfo(name="Bob Johnson", email="bob@example.com")
    resume_analysis = ResumeAnalysis(
        resume_text_length=1500,
        basic_info=basic_info,
        experiences=[],
        strengths=["Strong communication"],
        weak_points=[],
        overall_assessment="Good candidate",
        competitive_level="Good Candidate",
        overall_score=7.5
    )

    # Create interview state with resume analysis
    interview_state = InterviewState(
        session_id="session_456",
        target_role="Product Manager",
        resume_analysis=resume_analysis,
        current_phase=InterviewPhase.RESUME_REVIEW
    )

    # Create evaluation result
    dimension_scores = {
        EvaluationDimension.COMPLETENESS: DimensionScore(
            dimension=EvaluationDimension.COMPLETENESS,
            score=8.0,
            reasoning="Answered all parts of the question"
        )
    }

    evaluation = EvaluationResult(
        session_id=interview_state.session_id,
        round_number=1,
        question_id="q_001",
        question_summary="Asked about project experience",
        answer_summary="Described AI project",
        answer_length=100,
        response_time_seconds=60,
        dimension_scores=dimension_scores,
        overall_score=8.0,
        performance_level="good",
        grade="B",
        strengths=["Complete answer", "Good examples"],
        detailed_feedback="Strong response with good examples",
        improvement_suggestions=["Add more metrics"],
        evaluation_model="claude-sonnet-4",
        confidence_score=0.9,
        processing_time_seconds=2.5
    )

    # Verify relationships
    assert interview_state.resume_analysis.basic_info.name == "Bob Johnson"
    assert evaluation.session_id == interview_state.session_id
    assert EvaluationDimension.COMPLETENESS in evaluation.dimension_scores

    print("✓ Cross-model relationships working correctly")


def main():
    """Run all model tests."""
    print("InterviewAI Data Models Test")
    print("=" * 40)

    tests = [
        ("Resume Models", test_resume_models),
        ("Interview Models", test_interview_models),
        ("Evaluation Models", test_evaluation_models),
        ("Model Validation", test_model_validation),
        ("Model Serialization", test_model_serialization),
        ("Cross-Model Relationships", test_cross_model_relationships)
    ]

    passed = 0
    total = len(tests)

    for test_name, test_func in tests:
        try:
            test_func()
            passed += 1
            print(f"[OK] {test_name} test passed")
        except Exception as e:
            print(f"[ERROR] {test_name} test failed: {e}")
            import traceback
            traceback.print_exc()

    print("\n" + "=" * 40)
    print(f"Test Results: {passed}/{total} tests passed")

    if passed == total:
        print("SUCCESS: All data model tests passed!")
        print("InterviewAI data models are ready for development!")
        return True
    else:
        print("ERROR: Some model tests failed.")
        return False


if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)