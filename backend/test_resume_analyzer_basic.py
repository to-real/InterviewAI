"""
Basic test for ResumeAnalyzer Agent structure
Tests the basic framework without MetaGPT dependencies
"""

import sys
import asyncio
from pathlib import Path

# Add backend to Python path
backend_dir = Path(__file__).parent
sys.path.insert(0, str(backend_dir))

def test_basic_imports():
    """Test basic imports and structure"""
    print("Testing basic agent structure...")

    # Test that we can import the basic components
    try:
        from models.resume import BasicInfo, ProjectExperience, ResumeAnalysis
        print("[OK] Resume models imported successfully")

        # Test model creation
        basic_info = BasicInfo(
            name="张三",
            email="zhangsan@example.com",
            technical_skills=["Python", "React"],
            total_years_experience=3.0
        )
        print(f"[OK] BasicInfo created: {basic_info.name}")

        project = ProjectExperience(
            project_name="测试项目",
            role="开发工程师",
            duration="2023-2024",
            description="项目描述",
            technologies=["Python", "FastAPI"]
        )
        print(f"[OK] ProjectExperience created: {project.project_name}")

        analysis = ResumeAnalysis(
            resume_text_length=1000,
            basic_info=basic_info,
            experiences=[project],
            strengths=["技术背景扎实"],
            weak_points=["缺乏管理经验"],
            overall_assessment="良好候选人",
            competitive_level="良好候选人",
            overall_score=7.5
        )
        print(f"[OK] ResumeAnalysis created with score: {analysis.overall_score}")

        return True

    except Exception as e:
        print(f"[ERROR] Import/creation failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_agent_basic_functions():
    """Test agent basic functions without MetaGPT"""
    print("\nTesting agent basic functions...")

    try:
        # Test the utility functions that don't require MetaGPT
        from models.resume import BasicInfo

        # Create test data
        basic_info = BasicInfo(
            name="李四",
            email="lisi@example.com",
            technical_skills=["Java", "Spring"],
            total_years_experience=5.0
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
        print(f"[ERROR] Agent function test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_prompt_structure():
    """Test the prompt design structure"""
    print("\nTesting prompt structure...")

    try:
        # Test that we can load the prompt design document
        prompt_file = Path("../docs/design/prompts/ResumeAnalyzer.md")
        if prompt_file.exists():
            content = prompt_file.read_text(encoding='utf-8')
            print(f"[OK] Prompt document loaded (length: {len(content)})")

            # Check for key sections
            if "PRP五层上下文" in content:
                print("[OK] PRP methodology found in prompt")
            if "第1层：系统层" in content:
                print("[OK] System layer found in prompt")
            if "第2层：业务层" in content:
                print("[OK] Business layer found in prompt")
            if "第3层：技术层" in content:
                print("[OK] Technical layer found in prompt")

            return True
        else:
            print("[WARNING] Prompt document not found")
            return False

    except Exception as e:
        print(f"[ERROR] Prompt structure test failed: {e}")
        return False

def main():
    """Run all basic tests"""
    print("ResumeAnalyzer Basic Structure Test")
    print("=" * 50)

    tests = [
        ("Basic Imports", test_basic_imports),
        ("Agent Functions", test_agent_basic_functions),
        ("Prompt Structure", test_prompt_structure)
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
        print("SUCCESS: ResumeAnalyzer basic structure is ready!")
        print("MetaGPT integration can be completed once dependencies are installed.")
        return True
    else:
        print("ERROR: Some basic structure tests failed.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)