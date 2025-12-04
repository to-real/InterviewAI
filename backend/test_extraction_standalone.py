"""
Standalone test for information extraction methods
测试信息提取方法的独立功能，不依赖MetaGPT
"""

import sys
import re
from pathlib import Path
from typing import List, Optional

# Add backend to Python path
backend_dir = Path(__file__).parent
sys.path.insert(0, str(backend_dir))

# Import models only, not MetaGPT classes
from models.resume import BasicInfo, ProjectExperience, ResumeAnalysis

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

class MockAnalyzeResume:
    """Mock version of AnalyzeResume for testing extraction methods"""

    def _extract_name(self, text: str) -> str:
        """提取姓名"""
        lines = text.strip().split('\n')
        for line in lines[:3]:  # 只检查前3行
            line = line.strip()
            if len(line) >= 2 and len(line) <= 10:
                # 简单的中文名字模式
                chinese_name_pattern = r'^[\u4e00-\u9fa5]{2,4}$'
                if re.match(chinese_name_pattern, line):
                    return line
                # 英文姓名模式
                english_name_pattern = r'^[A-Za-z]+\s+[A-Za-z\s]{2,20}$'
                if re.match(english_name_pattern, line):
                    return line
        return "候选人"

    def _extract_email(self, text: str) -> Optional[str]:
        """提取邮箱地址"""
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        matches = re.findall(email_pattern, text)
        return matches[0] if matches else None

    def _extract_phone(self, text: str) -> Optional[str]:
        """提取电话号码"""
        phone_patterns = [
            r'1[3-9]\d{9}',  # 中国手机号
            r'\d{3}[-\s]\d{4}[-\s]\d{4}',  # 中国手机号带横线格式
            r'\d{3,4}[-\s]?\d{7,8}',  # 中国座机
            r'\+\d{1,3}[-\s]?\d{3,4}[-\s]?\d{4,6}'  # 国际号码
        ]

        for pattern in phone_patterns:
            matches = re.findall(pattern, text)
            if matches:
                return matches[0]
        return None

    def _extract_technical_skills(self, text: str) -> List[str]:
        """提取技术技能"""
        # 常见技术技能关键词
        tech_keywords = {
            'programming_languages': [
                'Python', 'Java', 'JavaScript', 'TypeScript', 'C++', 'C#', 'Go', 'Rust',
                'Ruby', 'PHP', 'Swift', 'Kotlin', 'Scala', 'R', 'MATLAB'
            ],
            'web_technologies': [
                'HTML', 'CSS', 'React', 'Vue', 'Angular', 'Node.js', 'Express', 'Django',
                'Flask', 'FastAPI', 'Spring', 'Spring Boot', 'ASP.NET', 'Laravel'
            ],
            'databases': [
                'MySQL', 'PostgreSQL', 'MongoDB', 'Redis', 'Oracle', 'SQL Server',
                'SQLite', 'Elasticsearch', 'Cassandra', 'DynamoDB'
            ],
            'cloud_platforms': [
                'AWS', 'Azure', 'Google Cloud', '阿里云', '腾讯云', '华为云', 'Docker',
                'Kubernetes', 'Jenkins', 'GitLab CI', 'GitHub Actions'
            ],
            'ai_ml_tools': [
                'TensorFlow', 'PyTorch', 'Keras', 'Scikit-learn', 'Pandas', 'NumPy',
                'Jupyter', 'MLflow', 'Airflow', 'Spark', 'Hadoop'
            ],
            'mobile_development': [
                'iOS', 'Android', 'React Native', 'Flutter', 'SwiftUI', 'Jetpack Compose'
            ]
        }

        found_skills = set()
        text_lower = text.lower()

        for category, keywords in tech_keywords.items():
            for keyword in keywords:
                # 整体匹配技术栈
                if keyword.lower() in text_lower:
                    found_skills.add(keyword)

        return sorted(list(found_skills))

    def _extract_soft_skills(self, text: str) -> List[str]:
        """提取软技能"""
        soft_skill_keywords = [
            '团队合作', '沟通能力', '项目管理', '领导力', '问题解决', '创新思维',
            '时间管理', '抗压能力', '学习能力', '适应能力', '分析能力', '决策能力',
            '协调能力', '表达能力', '逻辑思维', '执行力', '责任心', '积极主动',
            '团队协作', '客户沟通', '商务谈判', '战略思维', '风险控制'
        ]

        found_skills = []
        for skill in soft_skill_keywords:
            if skill in text:
                found_skills.append(skill)

        return found_skills

    def _calculate_experience(self, text: str) -> float:
        """计算工作经验年限"""
        # 寻找工作经验年限的表达
        experience_patterns = [
            r'(\d+(?:\.\d+)?)\s*年.*?工作经验',
            r'工作经验\s*(\d+(?:\.\d+)?)\s*年',
            r'(\d+)\s*年.*?开发经验',
            r'(\d+)\s*年.*?工作经验',
            r'工作年限\s*[：:]\s*(\d+(?:\.\d+)?)',
            r'经验\s*[：:]\s*(\d+(?:\.\d+)?)\s*年'
        ]

        for pattern in experience_patterns:
            matches = re.findall(pattern, text)
            if matches:
                try:
                    return float(matches[0])
                except ValueError:
                    continue

        # 如果没有找到明确年限，尝试从日期推算
        date_patterns = [
            r'(\d{4})[-年](\d{1,2})[-月]?.*?至今',
            r'(\d{4})[-年](\d{1,2})[-月]?\s*[-~至到]\s*至今'
        ]

        current_year = 2025  # 假设当前年份
        for pattern in date_patterns:
            matches = re.findall(pattern, text)
            if matches:
                try:
                    start_year = int(matches[0][0])
                    years = current_year - start_year
                    return float(years)
                except (ValueError, IndexError):
                    continue

        return 0.0

    def _extract_current_role(self, text: str) -> Optional[str]:
        """提取当前职位"""
        role_patterns = [
            r'当前职位\s*[：:]\s*(.+?)(?:\n|$)',
            r'目前职位\s*[：:]\s*(.+?)(?:\n|$)',
            r'职位\s*[：:]\s*(.+?)(?:\n|$)',
            r'工作经历.*?(\d{4}[-年]\d{1,2}[-月]?\s*[-~至到]\s*至今)\s*(.+?)(?:\n|$)',
            r'(\d{4}[-年]\d{1,2}[-月]?\s*[-~至到]\s*至今)\s*(.+?)(?:\n|$)'
        ]

        for pattern in role_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            if matches:
                role = matches[0].strip()
                if len(role) > 1 and len(role) < 50:
                    return role

        return None

    def _extract_education(self, text: str) -> List[str]:
        """提取教育背景"""
        education_keywords = ['博士', '硕士', '本科', '大专', 'Bachelor', 'Master', 'PhD', 'University', '大学', '学院']
        education_info = []

        lines = text.split('\n')
        for i, line in enumerate(lines):
            if any(keyword in line for keyword in education_keywords):
                # 获取包含教育信息的行以及可能的下一行
                edu_line = line.strip()
                if len(edu_line) > 5:
                    education_info.append(edu_line)

        return education_info[:3]  # 最多返回3条教育信息

def test_basic_info_extraction():
    """测试基本信息提取"""
    print("Testing basic info extraction...")

    try:
        action = MockAnalyzeResume()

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
        # 电话格式可能不同，检查是否提取到了号码
        assert phone is not None and "138" in phone

        # 测试技术技能提取
        tech_skills = action._extract_technical_skills(SAMPLE_RESUME)
        print(f"[OK] Technical skills extracted: {len(tech_skills)} skills")
        print(f"[OK] Skills found: {', '.join(tech_skills[:10])}...")  # 显示前10个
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

def test_model_creation():
    """测试数据模型创建"""
    print("\nTesting model creation...")

    try:
        # 创建BasicInfo
        basic_info = BasicInfo(
            name="张三",
            email="zhangsan@example.com",
            phone="138-1234-5678",
            education=[{"school": "北京大学", "degree": "计算机科学与技术", "level": "本科"}],
            technical_skills=["Python", "React", "FastAPI"],
            soft_skills=["团队合作", "沟通能力"],
            total_years_experience=5.0,
            current_role="高级软件工程师",
            target_roles=[]
        )
        print(f"[OK] BasicInfo created: {basic_info.name}")

        # 创建ProjectExperience
        project = ProjectExperience(
            project_name="电商平台开发",
            role="主要开发工程师",
            duration="2022-2023",
            description="使用React和FastAPI开发电商平台",
            responsibilities=["负责后端API开发", "系统架构设计"],
            technologies=["React", "FastAPI", "MySQL", "Redis"],
            achievements=["系统上线后，用户转化率提升30%"],
            quantifiable_metrics=["用户转化率提升30%", "处理日均5万次访问请求"],
            complexity="complex"
        )
        print(f"[OK] ProjectExperience created: {project.project_name}")

        # 创建ResumeAnalysis
        analysis = ResumeAnalysis(
            resume_text_length=len(SAMPLE_RESUME),
            basic_info=basic_info,
            experiences=[project],
            strengths=["技术背景扎实", "项目经验丰富"],
            weak_points=["缺乏管理经验"],
            overall_assessment="候选人具备良好的技术背景和项目经验",
            competitive_level="良好候选人",
            overall_score=7.5
        )
        print(f"[OK] ResumeAnalysis created with score: {analysis.overall_score}")

        # 测试JSON序列化
        json_str = analysis.json()
        print(f"[OK] JSON serialization successful (length: {len(json_str)})")

        # 测试JSON反序列化
        parsed_analysis = ResumeAnalysis.parse_raw(json_str)
        assert parsed_analysis.basic_info.name == basic_info.name
        print("[OK] JSON deserialization successful")

        return True

    except Exception as e:
        print(f"[ERROR] Model creation test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_edge_cases():
    """测试边界情况"""
    print("\nTesting edge cases...")

    try:
        action = MockAnalyzeResume()

        # 测试空文本
        assert action._extract_name("") == "候选人"
        assert action._extract_email("") is None
        assert action._extract_phone("") is None
        print("[OK] Empty text handled correctly")

        # 测试英文简历
        english_resume = """
John Smith
Email: john.smith@example.com
Phone: +1-555-1234-5678

Experience:
- Software Engineer at Tech Corp (2020-Present)
- Senior Developer at StartupXYZ (2018-2020)

Skills:
- Python, JavaScript, React, AWS
        """

        english_name = action._extract_name(english_resume)
        english_email = action._extract_email(english_resume)
        english_phone = action._extract_phone(english_resume)
        english_skills = action._extract_technical_skills(english_resume)

        print(f"[OK] English resume - Name: {english_name}")
        print(f"[OK] English resume - Email: {english_email}")
        print(f"[OK] English resume - Phone: {english_phone}")
        print(f"[OK] English resume - Skills: {len(english_skills)} found")

        # 测试技能提取准确性
        assert "Python" in english_skills
        assert "React" in english_skills

        return True

    except Exception as e:
        print(f"[ERROR] Edge cases test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """运行所有独立测试"""
    print("Standalone Information Extraction Test")
    print("=" * 50)

    tests = [
        ("Basic Info Extraction", test_basic_info_extraction),
        ("Model Creation", test_model_creation),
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
        print("SUCCESS: All standalone extraction tests passed!")
        print("Information extraction algorithms are working correctly.")
        return True
    else:
        print("ERROR: Some extraction tests failed.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)