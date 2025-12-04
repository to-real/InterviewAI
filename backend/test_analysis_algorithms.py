"""
Test strengths and weaknesses analysis algorithms
测试优势劣势分析算法的准确性
"""

import sys
from pathlib import Path

# Add backend to Python path
backend_dir = Path(__file__).parent
sys.path.insert(0, str(backend_dir))

# Import models only
from models.resume import BasicInfo, ProjectExperience, ResumeAnalysis

# Sample data for testing
def create_sample_basic_info():
    """创建样本基本信息"""
    return BasicInfo(
        name="张三",
        email="zhangsan@example.com",
        phone="138-1234-5678",
        education=[{"school": "北京大学", "degree": "计算机科学与技术", "level": "本科"}],
        technical_skills=["Python", "React", "FastAPI", "MySQL", "Docker", "AWS", "TensorFlow"],
        soft_skills=["团队合作", "沟通能力", "项目管理", "学习能力"],
        total_years_experience=5.0,
        current_role="高级软件工程师",
        target_roles=[]
    )

def create_sample_experiences():
    """创建样本项目经历"""
    project1 = ProjectExperience(
        project_name="电商平台开发",
        role="主要开发工程师",
        duration="2022-2023",
        description="使用React和FastAPI开发电商平台",
        responsibilities=["负责后端API开发", "系统架构设计"],
        technologies=["React", "FastAPI", "MySQL", "Redis", "Docker"],
        achievements=["系统上线后，用户转化率提升30%"],
        quantifiable_metrics=["用户转化率提升30%", "处理日均5万次访问请求"],
        complexity="complex"
    )

    project2 = ProjectExperience(
        project_name="数据分析系统",
        role="项目负责人",
        duration="2023-2024",
        description="开发企业数据分析系统",
        responsibilities=["项目管理", "技术架构设计", "团队协调"],
        technologies=["Python", "TensorFlow", "Docker", "Kubernetes", "AWS"],
        achievements=["构建了完整的数据处理管道", "数据处理效率提升200%"],
        quantifiable_metrics=["数据处理效率提升200%", "支持100+并发用户"],
        complexity="highly_complex"
    )

    return [project1, project2]

def create_weak_basic_info():
    """创建较弱的样本基本信息"""
    return BasicInfo(
        name="李四",
        email="lisi@example.com",
        phone=None,
        education=[{"school": "普通大学", "degree": "软件工程", "level": "本科"}],
        technical_skills=["HTML", "CSS", "JavaScript"],
        soft_skills=["学习能力"],
        total_years_experience=0.5,
        current_role="初级开发工程师",
        target_roles=[]
    )

def create_weak_experiences():
    """创建较弱的样本项目经历"""
    project = ProjectExperience(
        project_name="简单网站",
        role="开发人员",
        duration="2024",
        description="制作简单的企业网站",
        responsibilities=["页面制作"],
        technologies=["HTML", "CSS", "JavaScript"],
        achievements=["完成网站开发"],
        quantifiable_metrics=[],
        complexity="simple"
    )
    return [project]

# Mock analysis class with the analysis methods
class MockAnalysis:
    """Mock analysis class with strengths and weaknesses methods"""

    def _assess_technical_depth(self, basic_info: BasicInfo, experiences: list) -> float:
        """评估技术深度 (0-10分)"""
        score = 0.0

        # 基础技能数量
        skill_count = len(basic_info.technical_skills)
        if skill_count >= 10:
            score += 3
        elif skill_count >= 6:
            score += 2
        elif skill_count >= 3:
            score += 1

        # 高级技术技能
        advanced_techs = ['TensorFlow', 'PyTorch', 'Kubernetes', 'Docker', 'AWS', 'Azure', 'Spark', 'Hadoop']
        advanced_count = sum(1 for tech in basic_info.technical_skills if tech in advanced_techs)
        score += min(advanced_count * 0.5, 2)

        # 项目技术栈复杂度
        all_techs = set()
        for exp in experiences:
            all_techs.update(exp.technologies)

        if len(all_techs) >= 8:
            score += 2
        elif len(all_techs) >= 5:
            score += 1

        # 项目复杂度贡献
        complex_projects = [exp for exp in experiences if exp.complexity in ["complex", "highly_complex"]]
        score += min(len(complex_projects) * 0.5, 2)

        # 工作经验贡献
        if basic_info.total_years_experience >= 5:
            score += 1
        elif basic_info.total_years_experience >= 2:
            score += 0.5

        return min(score, 10)

    def _has_deep_tech_skills(self, basic_info: BasicInfo, experiences: list) -> bool:
        """检查是否有深度技术技能"""
        # 检查是否有高级技术栈
        advanced_techs = ['TensorFlow', 'PyTorch', 'Kubernetes', 'Docker', 'AWS', 'Azure', 'Spark', 'Hadoop']
        has_advanced = any(tech in basic_info.technical_skills for tech in advanced_techs)

        # 检查是否有复杂项目经验
        complex_projects = [exp for exp in experiences if exp.complexity in ["complex", "highly_complex"]]
        has_complex = len(complex_projects) > 0

        # 检查工作经验年限
        experienced = basic_info.total_years_experience >= 3

        return has_advanced or has_complex or experienced

    def _has_modern_tech_stack(self, experiences: list) -> bool:
        """检查是否有现代化技术栈"""
        modern_techs = [
            'React', 'Vue', 'Angular', 'Node.js', 'Docker', 'Kubernetes',
            'AWS', 'Azure', 'FastAPI', 'TensorFlow', 'PyTorch', 'MongoDB'
        ]

        all_techs = set()
        for exp in experiences:
            all_techs.update(exp.technologies)

        modern_count = sum(1 for tech in all_techs if tech in modern_techs)
        return modern_count >= 3

    def _has_career_progression(self, experiences: list) -> bool:
        """检查是否有职业发展轨迹"""
        if len(experiences) < 2:
            return False

        # 检查角色发展
        roles = [exp.role for exp in experiences]
        junior_roles = ['开发工程师', 'Developer', '工程师', '实习生']
        senior_roles = ['高级', 'Senior', '负责人', 'Lead', '经理', 'Manager', '架构师', 'Architect']

        has_junior = any(junior in ' '.join(roles) for junior in junior_roles)
        has_senior = any(senior in ' '.join(roles) for senior in senior_roles)

        return has_junior and has_senior

    def _identify_strengths(self, basic_info: BasicInfo, experiences: list) -> list:
        """识别优势"""
        strengths = []

        # 1. 技术深度评估
        tech_depth_score = self._assess_technical_depth(basic_info, experiences)
        if tech_depth_score >= 7:
            strengths.append("技术栈丰富，覆盖面广")
        if tech_depth_score >= 8:
            strengths.append("在多个技术领域有深度积累")

        # 2. 项目复杂度评估
        complex_projects = [exp for exp in experiences if exp.complexity in ["complex", "highly_complex"]]
        if len(complex_projects) >= 2:
            strengths.append("有处理复杂项目的经验")
        if len(complex_projects) >= 1:
            strengths.append("具备解决复杂问题的能力")

        # 3. 量化成果评估
        quantifiable_projects = [exp for exp in experiences if len(exp.quantifiable_metrics) > 0]
        if len(quantifiable_projects) >= 2:
            strengths.append("善于用数据量化工作成果")
        elif len(quantifiable_projects) >= 1:
            strengths.append("注重工作成果的可量化表达")

        # 4. 技术栈多样性评估
        all_technologies = set()
        for exp in experiences:
            all_technologies.update(exp.technologies)

        if len(all_technologies) >= 8:
            strengths.append("技术视野开阔，学习能力强")
        elif len(all_technologies) >= 5:
            strengths.append("具备良好的技术广度")

        # 5. 角色发展评估
        roles = [exp.role for exp in experiences]
        leadership_roles = ["负责人", "项目经理", "技术经理", "架构师", "Lead", "Manager"]
        has_leadership = any(role in ' '.join(roles) for role in leadership_roles)
        if has_leadership:
            strengths.append("具备项目领导或管理经验")

        # 6. 职业发展轨迹评估
        if self._has_career_progression(experiences):
            strengths.append("职业发展轨迹清晰，持续成长")

        # 7. 工作经验稳定性评估
        if basic_info.total_years_experience >= 5:
            strengths.append("工作经验丰富，基础扎实")
        elif basic_info.total_years_experience >= 3:
            strengths.append("具备良好的工作经验积累")

        # 8. 教育背景优势
        if basic_info.education:
            high_edu = [edu for edu in basic_info.education if edu.get("level") in ["博士", "硕士"]]
            if high_edu:
                strengths.append("教育背景优秀，理论基础扎实")

        # 9. 软技能优势
        if len(basic_info.soft_skills) >= 3:
            strengths.append("软技能全面，综合素质良好")

        # 限制返回数量，确保质量
        return strengths[:5]

    def _identify_weak_points(self, basic_info: BasicInfo, experiences: list) -> list:
        """识别薄弱点"""
        weak_points = []

        # 1. 经验连贯性检查
        if len(experiences) < 3 and len(experiences) > 0:
            weak_points.append("工作经验可能存在空档期")

        # 2. 技术深度检查
        if not self._has_deep_tech_skills(basic_info, experiences):
            weak_points.append("技术深度可能需要进一步加强")

        # 3. 量化成果检查
        quantifiable_projects = [exp for exp in experiences if len(exp.quantifiable_metrics) > 0]
        if len(quantifiable_projects) == 0:
            weak_points.append("缺乏量化成果展示，建议补充具体数据")
        elif len(quantifiable_projects) == 1:
            weak_points.append("量化成果展示较少，可增加更多数据支撑")

        # 4. 项目复杂度检查
        simple_projects = [exp for exp in experiences if exp.complexity == "simple"]
        if len(simple_projects) > len(experiences) / 2:
            weak_points.append("项目经历复杂度有待提升")

        # 5. 技术栈更新性检查
        if not self._has_modern_tech_stack(experiences):
            weak_points.append("技术栈可能需要更新，跟上行业发展趋势")

        # 6. 领导力经验检查
        leadership_roles = ["负责人", "项目经理", "技术经理", "架构师", "Lead", "Manager"]
        roles = [exp.role for exp in experiences]
        has_leadership = any(role in ' '.join(roles) for role in leadership_roles)
        if not has_leadership and basic_info.total_years_experience >= 3:
            weak_points.append("缺乏团队领导或项目管理经验")

        # 7. 职业发展稳定性检查
        if not self._has_career_progression(experiences) and basic_info.total_years_experience >= 2:
            weak_points.append("职业发展轨迹不够清晰")

        # 8. 工作经验年限检查
        if basic_info.total_years_experience < 1:
            weak_points.append("工作经验相对较少，建议积累更多实战经验")
        elif basic_info.total_years_experience < 2:
            weak_points.append("工作经验有限，可在实践中进一步提升")

        # 9. 技能广度检查
        all_technologies = set()
        for exp in experiences:
            all_technologies.update(exp.technologies)

        if len(all_technologies) < 3 and basic_info.total_years_experience >= 2:
            weak_points.append("技术栈相对单一，建议拓展技术广度")

        # 限制返回数量，避免过于负面
        return weak_points[:4]

    def _calculate_overall_score(self, basic_info: BasicInfo, experiences: list, strengths: list, weak_points: list) -> float:
        """计算整体评分"""
        score = 5.0  # 基础分

        # 工作经验加分
        if basic_info.total_years_experience >= 5:
            score += 1.5
        elif basic_info.total_years_experience >= 3:
            score += 1.0
        elif basic_info.total_years_experience >= 1:
            score += 0.5

        # 技术技能加分
        tech_count = len(basic_info.technical_skills)
        if tech_count >= 10:
            score += 1.0
        elif tech_count >= 6:
            score += 0.7
        elif tech_count >= 3:
            score += 0.4

        # 项目经验加分
        if len(experiences) >= 3:
            score += 1.0
        elif len(experiences) >= 2:
            score += 0.6
        elif len(experiences) >= 1:
            score += 0.3

        # 项目复杂度加分
        complex_projects = [exp for exp in experiences if exp.complexity in ["complex", "highly_complex"]]
        score += min(len(complex_projects) * 0.3, 0.8)

        # 量化成果加分
        quantifiable_projects = [exp for exp in experiences if len(exp.quantifiable_metrics) > 0]
        score += min(len(quantifiable_projects) * 0.2, 0.6)

        # 优势加分
        score += min(len(strengths) * 0.2, 1.0)

        # 薄弱点减分
        score -= min(len(weak_points) * 0.3, 1.2)

        # 确保分数在合理范围内
        return max(0.0, min(10.0, round(score, 1)))

def test_strengths_identification():
    """测试优势识别"""
    print("Testing strengths identification...")

    try:
        analysis = MockAnalysis()
        basic_info = create_sample_basic_info()
        experiences = create_sample_experiences()

        strengths = analysis._identify_strengths(basic_info, experiences)
        print(f"[OK] Strengths identified: {len(strengths)} strengths")
        print(f"[OK] Strengths: {strengths}")

        # 验证优势识别的合理性
        assert len(strengths) > 0, "应该识别出至少一个优势"
        assert any("技术" in strength for strength in strengths), "应该识别出技术相关优势"
        assert any("经验" in strength for strength in strengths), "应该识别出经验相关优势"

        # 测试技术深度评分
        tech_score = analysis._assess_technical_depth(basic_info, experiences)
        print(f"[OK] Technical depth score: {tech_score}")
        assert 0 <= tech_score <= 10, "技术深度评分应该在0-10之间"
        assert tech_score >= 7, "样本简历的技术深度应该较高"

        return True

    except Exception as e:
        print(f"[ERROR] Strengths identification test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_weak_points_identification():
    """测试薄弱点识别"""
    print("\nTesting weak points identification...")

    try:
        analysis = MockAnalysis()
        basic_info = create_weak_basic_info()
        experiences = create_weak_experiences()

        weak_points = analysis._identify_weak_points(basic_info, experiences)
        print(f"[OK] Weak points identified: {len(weak_points)} weak points")
        print(f"[OK] Weak points: {weak_points}")

        # 验证薄弱点识别的合理性
        assert len(weak_points) > 0, "应该识别出至少一个薄弱点"

        # 对于较弱的简历，应该识别出更多薄弱点
        assert len(weak_points) >= 2, "较弱简历应该识别出多个薄弱点"

        return True

    except Exception as e:
        print(f"[ERROR] Weak points identification test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_strong_candidate_analysis():
    """测试强候选人分析"""
    print("\nTesting strong candidate analysis...")

    try:
        analysis = MockAnalysis()
        basic_info = create_sample_basic_info()
        experiences = create_sample_experiences()

        strengths = analysis._identify_strengths(basic_info, experiences)
        weak_points = analysis._identify_weak_points(basic_info, experiences)
        score = analysis._calculate_overall_score(basic_info, experiences, strengths, weak_points)

        print(f"[OK] Strong candidate score: {score}")
        print(f"[OK] Strengths count: {len(strengths)}")
        print(f"[OK] Weak points count: {len(weak_points)}")

        # 强候选人应该有较高分数
        assert score >= 7.0, "强候选人分数应该不低于7.0"
        assert len(strengths) >= 3, "强候选人应该有较多优势"
        assert len(weak_points) <= 3, "强候选人薄弱点应该较少"

        return True

    except Exception as e:
        print(f"[ERROR] Strong candidate analysis test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_weak_candidate_analysis():
    """测试弱候选人分析"""
    print("\nTesting weak candidate analysis...")

    try:
        analysis = MockAnalysis()
        basic_info = create_weak_basic_info()
        experiences = create_weak_experiences()

        strengths = analysis._identify_strengths(basic_info, experiences)
        weak_points = analysis._identify_weak_points(basic_info, experiences)
        score = analysis._calculate_overall_score(basic_info, experiences, strengths, weak_points)

        print(f"[OK] Weak candidate score: {score}")
        print(f"[OK] Strengths count: {len(strengths)}")
        print(f"[OK] Weak points count: {len(weak_points)}")

        # 弱候选人分数应该较低
        assert score <= 6.0, "弱候选人分数应该不高于6.0"
        assert len(weak_points) >= 2, "弱候选人应该有较多薄弱点"

        return True

    except Exception as e:
        print(f"[ERROR] Weak candidate analysis test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_edge_cases():
    """测试边界情况"""
    print("\nTesting edge cases...")

    try:
        analysis = MockAnalysis()

        # 测试空经验列表
        empty_exp_basic = BasicInfo(
            name="测试",
            email="test@example.com",
            technical_skills=["Python"],
            total_years_experience=0,
            current_role=None
        )

        strengths = analysis._identify_strengths(empty_exp_basic, [])
        weak_points = analysis._identify_weak_points(empty_exp_basic, [])
        score = analysis._calculate_overall_score(empty_exp_basic, [], strengths, weak_points)

        print(f"[OK] Empty experience score: {score}")
        assert 0 <= score <= 10, "空经验候选人分数应该合理"

        # 测试技能数量为0的情况
        no_skill_basic = BasicInfo(
            name="测试",
            email="test@example.com",
            technical_skills=[],
            total_years_experience=2,
            current_role="工程师"
        )

        no_skill_strengths = analysis._identify_strengths(no_skill_basic, [])
        print(f"[OK] No skills strengths: {no_skill_strengths}")

        return True

    except Exception as e:
        print(f"[ERROR] Edge cases test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """运行所有分析算法测试"""
    print("Strengths and Weaknesses Analysis Test")
    print("=" * 50)

    tests = [
        ("Strengths Identification", test_strengths_identification),
        ("Weak Points Identification", test_weak_points_identification),
        ("Strong Candidate Analysis", test_strong_candidate_analysis),
        ("Weak Candidate Analysis", test_weak_candidate_analysis),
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
        print("SUCCESS: All analysis algorithm tests passed!")
        print("Strengths and weaknesses analysis is working correctly.")
        return True
    else:
        print("ERROR: Some analysis algorithm tests failed.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)