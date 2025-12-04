"""
Test information extraction functionality
测试简历信息提取功能的准确性
"""

import sys
import asyncio
from pathlib import Path

# Add backend to Python path
backend_dir = Path(__file__).parent
sys.path.insert(0, str(backend_dir))

# Create a sample resume text for testing
SAMPLE_RESUME = """
张三
邮箱: zhangsan@example.com
电话: 138-1234-5678
工作经验: 5年

当前职位: 高级软件工程师

教育背景:
- 2018-2022: 北京大学 计算机科学与技术 本科

技能:
- 编程语言: Python, JavaScript, Java, Go
- Web技术: React, Vue, Node.js, FastAPI, Django
- 数据库: MySQL, PostgreSQL, Redis, MongoDB
- 云平台: AWS, Docker, Kubernetes
- AI工具: TensorFlow, PyTorch, Pandas

工作经历:

2020-2023: ABC科技公司 软件工程师
- 负责后端API开发和系统架构设计
- 使用FastAPI和Python构建高性能微服务
- 优化数据库查询，性能提升50%
- 处理日均10万次请求

项目一：电商平台开发 (2022-2023)
项目描述：
使用React和FastAPI开发电商平台，实现用户管理、商品展示、订单处理等功能。
- 担任主要开发工程师
- 技术栈: React, FastAPI, MySQL, Redis
- 完成用户模块和支付系统开发
- 系统上线后，用户转化率提升30%
- 处理日均5万次访问请求

项目二：数据分析系统 (2023-2024)
项目描述：
开发企业数据分析系统，实现数据可视化、报表生成等功能。
- 担任项目负责人
- 技术栈: Python, Pandas, TensorFlow, Docker
- 构建了完整的数据处理管道
- 数据处理效率提升200%
- 支持100+并发用户

2023-至今: XYZ公司 高级软件工程师
- 负责系统架构优化和团队技术指导
- 领导5人开发团队
- 实施DevOps流程，部署效率提升80%

个人优势:
- 具备良好的团队合作精神和沟通能力
- 技术学习能力强，能快速掌握新技术
- 有项目管理经验，善于协调资源
"""

def test_basic_info_extraction():
    """测试基本信息提取"""
    print("Testing basic info extraction...")

    try:
        from agents.resume_analyzer import AnalyzeResume
        action = AnalyzeResume()

        # 测试姓名提取
        name = action._extract_name(SAMPLE_RESUME)
        print(f"[OK] Name extracted: {name}")
        assert name == "张三"

        # 测试邮箱提取
        email = action._extract_email(SAMPLE_RESUME)
        print(f"[OK] Email extracted: {email}")
        assert email == "zhangsan@example.com"

        # 测试电话提取
        phone = action._extract_phone(SAMPLE_RESUME)
        print(f"[OK] Phone extracted: {phone}")
        assert phone == "138-1234-5678"

        # 测试技术技能提取
        tech_skills = action._extract_technical_skills(SAMPLE_RESUME)
        print(f"[OK] Technical skills extracted: {len(tech_skills)} skills")
        assert "Python" in tech_skills
        assert "React" in tech_skills
        assert "FastAPI" in tech_skills
        assert "MySQL" in tech_skills

        # 测试软技能提取
        soft_skills = action._extract_soft_skills(SAMPLE_RESUME)
        print(f"[OK] Soft skills extracted: {soft_skills}")
        assert "团队合作" in soft_skills
        assert "沟通能力" in soft_skills

        # 测试工作经验计算
        experience = action._calculate_experience(SAMPLE_RESUME)
        print(f"[OK] Experience calculated: {experience} years")
        assert experience >= 4.0  # 应该接近5年

        # 测试当前职位提取
        current_role = action._extract_current_role(SAMPLE_RESUME)
        print(f"[OK] Current role extracted: {current_role}")
        assert "高级软件工程师" in current_role

        # 测试教育背景提取
        education = action._extract_education(SAMPLE_RESUME)
        print(f"[OK] Education extracted: {len(education)} entries")
        assert len(education) > 0

        return True

    except Exception as e:
        print(f"[ERROR] Basic info extraction test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_project_extraction():
    """测试项目经历提取"""
    print("\nTesting project extraction...")

    try:
        from agents.resume_analyzer import AnalyzeResume
        action = AnalyzeResume()

        projects = action._extract_project_experiences(SAMPLE_RESUME)
        print(f"[OK] Projects extracted: {len(projects)} projects")

        # 验证项目基本信息
        assert len(projects) >= 2

        # 验证第一个项目
        project1 = projects[0]
        print(f"[OK] First project: {project1.project_name}")
        assert "电商平台" in project1.project_name
        assert "开发工程师" in project1.role
        assert "React" in project1.technologies
        assert len(project1.responsibilities) > 0
        assert len(project1.quantifiable_metrics) > 0
        assert project1.complexity in ["simple", "medium", "complex", "highly_complex"]

        # 验证量化指标提取
        metrics = project1.quantifiable_metrics
        print(f"[OK] Quantifiable metrics: {metrics}")
        assert any("30%" in metric for metric in metrics)  # 转化率提升

        return True

    except Exception as e:
        print(f"[ERROR] Project extraction test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_full_analysis():
    """测试完整的简历分析"""
    print("\nTesting full resume analysis...")

    try:
        from agents.resume_analyzer import AnalyzeResume
        action = AnalyzeResume()

        # 执行完整分析
        result = asyncio.run(action.run(SAMPLE_RESUME))

        print(f"[OK] Full analysis completed")
        print(f"[OK] Resume text length: {result.resume_text_length}")
        print(f"[OK] Basic info name: {result.basic_info.name}")
        print(f"[OK] Projects count: {len(result.experiences)}")
        print(f"[OK] Strengths: {result.strengths}")
        print(f"[OK] Weak points: {result.weak_points}")
        print(f"[OK] Overall score: {result.overall_score}")
        print(f"[OK] Competitive level: {result.competitive_level}")

        # 验证基本结构
        assert result.basic_info.name == "张三"
        assert result.basic_info.email == "zhangsan@example.com"
        assert len(result.experiences) >= 2
        assert len(result.strengths) > 0
        assert len(result.weak_points) > 0
        assert 0 <= result.overall_score <= 10
        assert result.competitive_level in ["优秀候选人", "良好候选人", "一般候选人", "需提升候选人"]

        return True

    except Exception as e:
        print(f"[ERROR] Full analysis test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_edge_cases():
    """测试边界情况"""
    print("\nTesting edge cases...")

    try:
        from agents.resume_analyzer import AnalyzeResume
        action = AnalyzeResume()

        # 测试空简历
        try:
            asyncio.run(action.run(""))
            assert False, "Should have raised an error for empty resume"
        except Exception:
            print("[OK] Empty resume correctly rejected")

        # 测试过短简历
        try:
            asyncio.run(action.run("太短"))
            assert False, "Should have raised an error for short resume"
        except Exception:
            print("[OK] Short resume correctly rejected")

        # 测试缺少信息的简历
        minimal_resume = "李四\n简单的简历内容"
        result = asyncio.run(action.run(minimal_resume))
        print(f"[OK] Minimal resume processed: {result.basic_info.name}")
        assert result.basic_info.name == "李四"

        return True

    except Exception as e:
        print(f"[ERROR] Edge cases test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """运行所有信息提取测试"""
    print("Resume Information Extraction Test")
    print("=" * 50)

    tests = [
        ("Basic Info Extraction", test_basic_info_extraction),
        ("Project Extraction", test_project_extraction),
        ("Full Analysis", test_full_analysis),
        ("Edge Cases", test_edge_cases)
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
        print("SUCCESS: All information extraction tests passed!")
        print("ResumeAnalyzer information extraction is working correctly.")
        return True
    else:
        print("ERROR: Some information extraction tests failed.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)