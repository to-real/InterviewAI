"""
Simple test for InterviewAI Data Models
Tests that all models can be imported and instantiated correctly.
"""

import sys
from pathlib import Path

# Add backend to Python path
backend_dir = Path(__file__).parent
sys.path.insert(0, str(backend_dir))

def test_all_imports():
    """Test that all model modules can be imported."""
    print("Testing model imports...")

    try:
        # Test individual model imports
        from models.resume import BasicInfo, ProjectExperience, ResumeAnalysis
        print("[OK] Resume models imported")

        from models.interview import InterviewQuestion, InterviewState, ConversationRound
        print("[OK] Interview models imported")

        from models.evaluation import EvaluationResult, DimensionScore, OverallPerformance
        print("[OK] Evaluation models imported")

        # Test main models import
        from models import BasicInfo, InterviewQuestion, EvaluationResult
        print("[OK] Main models imported successfully")

        return True

    except ImportError as e:
        print(f"[ERROR] Import failed: {e}")
        return False

def test_model_creation():
    """Test basic model creation."""
    print("\nTesting model creation...")

    try:
        from models.resume import BasicInfo, ProjectExperience, ResumeAnalysis
        from models.interview import InterviewQuestion, QuestionType
        from models.evaluation import DimensionScore, EvaluationDimension

        # Create BasicInfo
        basic_info = BasicInfo(
            name="Test User",
            email="test@example.com",
            technical_skills=["Python", "React"],
            total_years_experience=3.0
        )
        print(f"[OK] BasicInfo created: {basic_info.name}")

        # Create ProjectExperience
        project = ProjectExperience(
            project_name="Test Project",
            role="Developer",
            duration="2023-2024",
            description="A test project",
            technologies=["Python", "FastAPI"]
        )
        print(f"[OK] ProjectExperience created: {project.project_name}")

        # Create ResumeAnalysis
        analysis = ResumeAnalysis(
            resume_text_length=1000,
            basic_info=basic_info,
            experiences=[project],
            strengths=["Test strength"],
            weak_points=["Test weakness"],
            overall_assessment="Good candidate",
            competitive_level="Good Candidate",
            overall_score=7.5
        )
        print(f"[OK] ResumeAnalysis created with score: {analysis.overall_score}")

        # Create InterviewQuestion
        question = InterviewQuestion(
            question_id="test_q1",
            question="Test question?",
            question_type=QuestionType.PROJECT_DEEP_DIVE,
            category="Test",
            why_ask="Test reasoning",
            expected_points=["Point 1", "Point 2"]
        )
        print(f"[OK] InterviewQuestion created: {question.question}")

        # Create DimensionScore
        dim_score = DimensionScore(
            dimension=EvaluationDimension.TECHNICAL_DEPTH,
            score=8.0,
            reasoning="Good technical understanding"
        )
        print(f"[OK] DimensionScore created: {dim_score.score}")

        return True

    except Exception as e:
        print(f"[ERROR] Model creation failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_model_validation():
    """Test model validation."""
    print("\nTesting model validation...")

    try:
        from models.resume import BasicInfo
        from models.interview import InterviewQuestion, QuestionType
        from models.evaluation import DimensionScore, EvaluationDimension

        # Test valid models
        basic_info = BasicInfo(name="Valid User", email="valid@example.com")
        question = InterviewQuestion(
            question_id="valid_q",
            question="Valid question?",
            question_type=QuestionType.OPENING,
            category="Valid",
            why_ask="Valid reasoning"
        )
        dim_score = DimensionScore(
            dimension=EvaluationDimension.COMPLETENESS,
            score=7.5,
            reasoning="Valid reasoning"
        )

        print("[OK] All valid models created successfully")

        # Test invalid score (should be validated)
        try:
            invalid_score = DimensionScore(
                dimension=EvaluationDimension.COMPLETENESS,
                score=15.0,  # Invalid: > 10
                reasoning="Invalid"
            )
            print("[ERROR] Should have failed validation")
            return False
        except Exception:
            print("[OK] Score validation working correctly")

        return True

    except Exception as e:
        print(f"[ERROR] Validation test failed: {e}")
        return False

def test_model_serialization():
    """Test model serialization."""
    print("\nTesting model serialization...")

    try:
        from models.resume import BasicInfo

        # Create model
        basic_info = BasicInfo(
            name="Serialization Test",
            email="serialize@example.com",
            technical_skills=["Python", "ML"]
        )

        # Test JSON serialization
        json_str = basic_info.json()
        print(f"[OK] JSON serialization successful (length: {len(json_str)})")

        # Test JSON deserialization
        parsed_info = BasicInfo.parse_raw(json_str)
        assert parsed_info.name == basic_info.name
        assert parsed_info.email == basic_info.email
        print("[OK] JSON deserialization successful")

        # Test dict conversion
        model_dict = basic_info.dict()
        print(f"[OK] Dict conversion successful (keys: {list(model_dict.keys())})")

        return True

    except Exception as e:
        print(f"[ERROR] Serialization test failed: {e}")
        return False

def main():
    """Run all tests."""
    print("InterviewAI Data Models - Simple Test")
    print("=" * 50)

    tests = [
        ("Model Imports", test_all_imports),
        ("Model Creation", test_model_creation),
        ("Model Validation", test_model_validation),
        ("Model Serialization", test_model_serialization)
    ]

    passed = 0
    total = len(tests)

    for test_name, test_func in tests:
        print(f"\nRunning {test_name} test...")
        if test_func():
            passed += 1
            print(f"[SUCCESS] {test_name} test passed")
        else:
            print(f"[FAILED] {test_name} test failed")

    print("\n" + "=" * 50)
    print(f"Test Results: {passed}/{total} tests passed")

    if passed == total:
        print("SUCCESS: All data model tests passed!")
        print("InterviewAI data models are ready for Agent development!")
        return True
    else:
        print("ERROR: Some model tests failed.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)