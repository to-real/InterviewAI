"""
Tests for ResumeAnalyzer Agent
测试简历分析师Agent的基础功能
"""

import pytest
import sys
from pathlib import Path

# Add backend to Python path
backend_dir = Path(__file__).parent.parent
sys.path.insert(0, str(backend_dir))

from agents.resume_analyzer import ResumeAnalyzer, AnalyzeResume
from models.resume import BasicInfo, ProjectExperience, ResumeAnalysis
from exceptions.custom_exceptions import ResumeAnalysisError


class TestAnalyzeResume:
    """测试简历分析Action类"""

    def test_action_initialization(self):
        """测试Action初始化"""
        action = AnalyzeResume()
        assert action.name == "AnalyzeResume"
        assert action.desc == "分析候选人简历，提取关键信息并评估竞争力"

    @pytest.mark.asyncio
    async def test_empty_resume_text_error(self):
        """测试空简历文本的错误处理"""
        action = AnalyzeResume()

        with pytest.raises(ResumeAnalysisError) as exc_info:
            await action.run("")

        assert "简历文本过短" in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_short_resume_text_error(self):
        """测试过短简历文本的错误处理"""
        action = AnalyzeResume()

        with pytest.raises(ResumeAnalysisError) as exc_info:
            await action.run("太短")

        assert "简历文本过短" in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_basic_resume_analysis(self):
        """测试基础简历分析功能"""
        action = AnalyzeResume()

        # 提供一个基础的简历文本
        resume_text = """
张三
邮箱: zhangsan@example.com
电话: 138-0000-0000

工作经验:
- 2020-2023: ABC科技公司，软件工程师
- 2023-至今: XYZ公司，高级软件工程师

技能:
- Python, JavaScript, React, FastAPI
- 数据库: MySQL, MongoDB

项目经历:
1. 电商平台开发 (2022-2023)
   - 使用React和FastAPI开发电商平台
   - 实现用户管理、商品展示、订单处理等功能
   - 技术栈: React, FastAPI, MySQL

2. 数据分析系统 (2023-2024)
   - 开发企业数据分析系统
   - 实现数据可视化、报表生成等功能
   - 技术栈: Python, Pandas, Matplotlib
        """

        result = await action.run(resume_text)

        # 验证返回结果是ResumeAnalysis类型
        assert isinstance(result, ResumeAnalysis)
        assert result.resume_text_length > 0
        assert isinstance(result.basic_info, BasicInfo)
        assert isinstance(result.experiences, list)
        assert isinstance(result.strengths, list)
        assert isinstance(result.weak_points, list)
        assert isinstance(result.overall_assessment, str)
        assert isinstance(result.competitive_level, str)
        assert 0 <= result.overall_score <= 10

    def test_extract_basic_info_placeholder(self):
        """测试基本信息提取（占位符实现）"""
        action = AnalyzeResume()
        basic_info = action._extract_basic_info("dummy text")

        assert isinstance(basic_info, BasicInfo)
        assert basic_info.name == "候选人"
        assert basic_info.email == "candidate@example.com"

    def test_extract_project_experiences_placeholder(self):
        """测试项目经历提取（占位符实现）"""
        action = AnalyzeResume()
        experiences = action._extract_project_experiences("dummy text")

        assert isinstance(experiences, list)
        assert len(experiences) == 1
        assert isinstance(experiences[0], ProjectExperience)
        assert experiences[0].project_name == "示例项目"

    def test_identify_strengths_placeholder(self):
        """测试优势识别（占位符实现）"""
        action = AnalyzeResume()
        basic_info = BasicInfo(name="测试", email="test@example.com")
        experiences = []

        strengths = action._identify_strengths(basic_info, experiences)

        assert isinstance(strengths, list)
        assert "技术背景扎实" in strengths

    def test_identify_weak_points_placeholder(self):
        """测试薄弱点识别（占位符实现）"""
        action = AnalyzeResume()
        basic_info = BasicInfo(name="测试", email="test@example.com")
        experiences = []

        weak_points = action._identify_weak_points(basic_info, experiences)

        assert isinstance(weak_points, list)
        assert "缺乏团队管理经验" in weak_points

    def test_generate_overall_assessment_placeholder(self):
        """测试整体评估生成（占位符实现）"""
        action = AnalyzeResume()
        basic_info = BasicInfo(name="测试", email="test@example.com")
        experiences = []
        strengths = []
        weak_points = []

        assessment = action._generate_overall_assessment(
            basic_info, experiences, strengths, weak_points
        )

        assert isinstance(assessment, str)
        assert len(assessment) > 0

    def test_calculate_overall_score_placeholder(self):
        """测试整体评分计算（占位符实现）"""
        action = AnalyzeResume()
        basic_info = BasicInfo(name="测试", email="test@example.com")
        experiences = []
        strengths = []
        weak_points = []

        score = action._calculate_overall_score(
            basic_info, experiences, strengths, weak_points
        )

        assert isinstance(score, float)
        assert 0 <= score <= 10

    def test_determine_competitive_level(self):
        """测试竞争力等级确定"""
        action = AnalyzeResume()

        # 测试不同分数的等级
        assert action._determine_competitive_level(9.0) == "优秀候选人"
        assert action._determine_competitive_level(7.5) == "良好候选人"
        assert action._determine_competitive_level(6.0) == "一般候选人"
        assert action._determine_competitive_level(4.0) == "需提升候选人"


class TestResumeAnalyzer:
    """测试ResumeAnalyzer Agent类"""

    def test_agent_initialization(self):
        """测试Agent初始化"""
        agent = ResumeAnalyzer()

        assert agent.name == "Alice"
        assert agent.profile == "资深简历分析师和面试专家"
        assert agent.goal == "深入分析候选人简历，识别优势和潜在追问点"
        assert agent.constraints == "必须客观、专业，提供可执行的分析结果"
        assert agent.analysis_count == 0
        assert agent.total_processed_time == 0.0
        assert len(agent.actions) == 1
        assert isinstance(agent.actions[0], AnalyzeResume)

    def test_get_statistics(self):
        """测试获取统计信息"""
        agent = ResumeAnalyzer()
        stats = agent.get_statistics()

        assert isinstance(stats, dict)
        assert stats["agent_name"] == "Alice"
        assert stats["analysis_count"] == 0
        assert stats["total_processing_time"] == 0.0
        assert stats["average_processing_time"] == 0.0
        assert "profile" in stats
        assert "goal" in stats

    def test_extract_resume_text_from_message_content(self):
        """测试从消息中提取简历文本"""
        agent = ResumeAnalyzer()

        # 模拟消息对象
        class MockMessage:
            def __init__(self, content):
                self.content = content

        message = MockMessage("测试简历内容")
        text = agent._extract_resume_text_from_message(message)
        assert text == "测试简历内容"

    def test_extract_resume_text_from_dict(self):
        """测试从字典中提取简历文本"""
        agent = ResumeAnalyzer()

        message = {"content": "测试简历内容"}
        text = agent._extract_resume_text_from_message(message)
        assert text == "测试简历内容"

    def test_extract_resume_text_from_string(self):
        """测试从字符串中提取简历文本"""
        agent = ResumeAnalyzer()

        text = agent._extract_resume_text_from_message("测试简历内容")
        assert text == "测试简历内容"

    def test_format_analysis_result(self):
        """测试分析结果格式化"""
        agent = ResumeAnalyzer()

        # 创建测试数据
        basic_info = BasicInfo(
            name="张三",
            email="zhangsan@example.com",
            technical_skills=["Python", "React"],
            total_years_experience=3.0
        )

        project = ProjectExperience(
            project_name="测试项目",
            role="开发工程师",
            duration="2023-2024",
            description="项目描述",
            technologies=["Python", "FastAPI"]
        )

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

        formatted_result = agent._format_analysis_result(analysis)

        assert isinstance(formatted_result, str)
        assert "张三" in formatted_result
        assert "zhangsan@example.com" in formatted_result
        assert "测试项目" in formatted_result
        assert "技术背景扎实" in formatted_result
        assert "缺乏管理经验" in formatted_result
        assert "7.5/10" in formatted_result


if __name__ == "__main__":
    # 运行测试
    pytest.main([__file__, "-v"])