"""
Interviewer Agent Unit Tests
测试Interviewer智能体的核心功能
"""

import pytest
import asyncio
from unittest.mock import Mock, patch, AsyncMock
from datetime import datetime

from agents.interviewer import Interviewer, GenerateQuestion, EvaluateAndFollowUp
from models.resume import ResumeAnalysis, BasicInfo, ProjectExperience
from models.interview import (
    InterviewQuestion, InterviewState, QuestionType, InterviewPhase, DifficultyLevel
)
from exceptions.custom_exceptions import InterviewError


class TestGenerateQuestion:
    """测试问题生成Action"""

    @pytest.fixture
    def sample_resume_analysis(self):
        """示例简历分析结果"""
        basic_info = BasicInfo(
            name="张三",
            email="zhangsan@example.com",
            phone="13800138000",
            education=[{"school": "清华大学", "degree": "计算机科学硕士", "level": "硕士"}],
            technical_skills=["Python", "机器学习", "React", "Node.js"],
            soft_skills=["团队合作", "沟通能力", "项目管理"],
            total_years_experience=3.5,
            current_role="AI产品经理",
            target_roles=[]
        )

        project = ProjectExperience(
            project_name="智能客服系统",
            role="产品经理",
            duration="2023.01-2023.12",
            description="负责AI客服产品的需求分析和功能设计",
            responsibilities=["需求分析", "功能设计", "项目管理"],
            technologies=["Python", "TensorFlow", "React", "Node.js"],
            achievements=["提升客服效率30%", "用户满意度提升20%"],
            quantifiable_metrics=["30%", "20%", "100万用户"],
            complexity="complex"
        )

        return ResumeAnalysis(
            resume_text_length=1000,
            basic_info=basic_info,
            experiences=[project],
            strengths=["技术背景强", "项目经验丰富", "数据驱动思维"],
            weak_points=["管理经验较少", "商业敏感度需提升"],
            overall_assessment="候选人具备良好的技术背景和产品思维",
            competitive_level="良好候选人",
            overall_score=7.5
        )

    @pytest.fixture
    def sample_interview_state(self):
        """示例面试状态"""
        return InterviewState(
            session_id="test_session_001",
            target_role="AI产品经理",
            max_rounds=10,
            current_round=1,
            resume_analysis=Mock()  # 使用Mock避免循环依赖
        )

    @pytest.mark.asyncio
    async def test_generate_opening_question(self, sample_resume_analysis, sample_interview_state):
        """测试生成开场问题"""
        # 设置第一轮
        sample_interview_state.current_round = 1
        sample_interview_state.resume_analysis = sample_resume_analysis

        action = GenerateQuestion()
        question = await action.run(sample_resume_analysis, sample_interview_state)

        # 验证问题属性
        assert question.question_type == QuestionType.OPENING
        assert question.difficulty_level == DifficultyLevel.EASY
        assert "自我介绍" in question.question
        assert question.estimated_time_minutes <= 5
        assert len(question.expected_points) > 0
        assert question.question_id is not None

    @pytest.mark.asyncio
    async def test_generate_project_question(self, sample_resume_analysis, sample_interview_state):
        """测试生成项目深挖问题"""
        # 设置项目深挖轮次
        sample_interview_state.current_round = 2
        sample_interview_state.resume_analysis = sample_resume_analysis

        action = GenerateQuestion()
        question = await action.run(sample_resume_analysis, sample_interview_state)

        # 验证问题属性
        assert question.question_type == QuestionType.PROJECT_DEEP_DIVE
        assert question.difficulty_level == DifficultyLevel.MEDIUM
        assert "智能客服系统" in question.question  # 应该引用具体项目
        assert "项目" in question.category

    @pytest.mark.asyncio
    async def test_generate_technical_question(self, sample_resume_analysis, sample_interview_state):
        """测试生成技术理解问题"""
        # 设置技术理解轮次
        sample_interview_state.current_round = 4
        sample_interview_state.resume_analysis = sample_resume_analysis

        action = GenerateQuestion()
        question = await action.run(sample_resume_analysis, sample_interview_state)

        # 验证问题属性
        assert question.question_type == QuestionType.TECHNICAL_UNDERSTANDING
        assert "技术" in question.category
        assert "AI" in question.question or "技术" in question.question

    @pytest.mark.asyncio
    async def test_generate_product_question(self, sample_resume_analysis, sample_interview_state):
        """测试生成产品思维问题"""
        # 设置产品思维轮次
        sample_interview_state.current_round = 6
        sample_interview_state.resume_analysis = sample_resume_analysis

        action = GenerateQuestion()
        question = await action.run(sample_resume_analysis, sample_interview_state)

        # 验证问题属性
        assert question.question_type == QuestionType.PRODUCT_THINKING
        assert "产品" in question.category
        assert "需求" in question.question or "设计" in question.question

    @pytest.mark.asyncio
    async def test_generate_closing_question(self, sample_resume_analysis, sample_interview_state):
        """测试生成收尾问题"""
        # 设置收尾轮次
        sample_interview_state.current_round = 10
        sample_interview_state.resume_analysis = sample_resume_analysis

        action = GenerateQuestion()
        question = await action.run(sample_resume_analysis, sample_interview_state)

        # 验证问题属性
        assert question.question_type == QuestionType.CLOSING
        assert question.difficulty_level == DifficultyLevel.EASY
        assert "问题" in question.question or "总结" in question.question

    @pytest.mark.asyncio
    async def test_question_generation_with_empty_resume(self, sample_interview_state):
        """测试空简历的问题生成"""
        empty_resume = ResumeAnalysis(
            resume_text_length=0,
            basic_info=None,
            experiences=[],
            strengths=[],
            weak_points=[],
            overall_assessment="",
            competitive_level="",
            overall_score=0.0
        )

        sample_interview_state.current_round = 2
        sample_interview_state.resume_analysis = empty_resume

        action = GenerateQuestion()
        question = await action.run(empty_resume, sample_interview_state)

        # 即使没有简历，也应该能生成基础问题
        assert question.question is not None
        assert len(question.question) > 10


class TestEvaluateAndFollowUp:
    """测试回答评估和追问Action"""

    @pytest.fixture
    def sample_question(self):
        """示例问题"""
        return InterviewQuestion(
            question_id="q001",
            question="请介绍一下你最熟悉的项目",
            question_type=QuestionType.PROJECT_DEEP_DIVE,
            category="项目经历深挖",
            why_ask="了解项目经验",
            expected_points=["项目背景", "个人角色", "具体工作"],
            difficulty_level=DifficultyLevel.MEDIUM,
            target_skills=["项目经验", "表达能力"]
        )

    @pytest.mark.asyncio
    async def test_evaluate_good_answer(self, sample_question):
        """测试评估好的回答"""
        good_answer = """
        我负责的智能客服项目背景是提升客服效率。我的角色是产品经理，主要负责需求分析和功能设计。
        具体工作包括用户调研、竞品分析和PRD撰写。最终项目成功上线，客服效率提升了30%。
        """

        action = EvaluateAndFollowUp()
        should_follow, follow_up = await action.run(
            sample_question, good_answer, {"current_round": 1, "follow_up_count": 0}
        )

        # 好的回答不应该追问
        assert should_follow is False
        assert follow_up is None

    @pytest.mark.asyncio
    async def test_evaluate_short_answer(self, sample_question):
        """测试评估过短的回答"""
        short_answer = "我做过一个项目。"

        action = EvaluateAndFollowUp()
        should_follow, follow_up = await action.run(
            sample_question, short_answer, {"current_round": 1, "follow_up_count": 0}
        )

        # 过短回答应该追问
        assert should_follow is True
        assert follow_up is not None
        assert "展开" in follow_up or "详细" in follow_up

    @pytest.mark.asyncio
    async def test_evaluate_no_star_structure(self, sample_question):
        """测试评估没有STAR结构的回答"""
        no_star_answer = """
        我做了很多工作。这个项目很重要。我们团队很努力。
        结果也很好。大家都很满意。
        """

        action = EvaluateAndFollowUp()
        should_follow, follow_up = await action.run(
            sample_question, no_star_answer, {"current_round": 2, "follow_up_count": 0}
        )

        # 没有STAR结构的项目问题应该追问
        assert should_follow is True
        assert "STAR" in follow_up or "背景" in follow_up

    @pytest.mark.asyncio
    async def test_evaluate_no_data_points(self, sample_question):
        """测试评估没有数据点的回答"""
        no_data_answer = """
        我负责了一个客服系统项目，背景是为了提升效率。
        我的角色是产品经理，主要负责需求分析。
        我做了很多调研和设计工作，项目最后成功了。
        """

        action = EvaluateAndFollowUp()
        should_follow, follow_up = await action.run(
            sample_question, no_data_answer, {"current_round": 2, "follow_up_count": 0}
        )

        # 没有数据点可能需要追问
        assert should_follow is True
        assert "数据" in follow_up or "指标" in follow_up

    @pytest.mark.asyncio
    async def test_max_follow_up_limit(self, sample_question):
        """测试追问次数限制"""
        short_answer = "我做过一个项目。"

        action = EvaluateAndFollowUp()
        should_follow, follow_up = await action.run(
            sample_question, short_answer, {"current_round": 1, "follow_up_count": 2}
        )

        # 已经追问2次，不应该再追问
        assert should_follow is False
        assert follow_up is None

    @pytest.mark.asyncio
    async def test_closing_question_no_follow_up(self):
        """测试收尾问题不追问"""
        closing_question = InterviewQuestion(
            question_id="q010",
            question="你有什么问题问我吗？",
            question_type=QuestionType.CLOSING,
            category="收尾",
            why_ask="了解求职意愿",
            expected_points=["提问质量"],
            difficulty_level=DifficultyLevel.EASY
        )

        action = EvaluateAndFollowUp()
        should_follow, follow_up = await action.run(
            closing_question, "没有问题", {"current_round": 10, "follow_up_count": 0}
        )

        # 收尾问题不应该追问
        assert should_follow is False
        assert follow_up is None


class TestInterviewer:
    """测试Interviewer智能体"""

    @pytest.fixture
    def interviewer(self):
        """创建Interviewer实例"""
        return Interviewer()

    def test_interviewer_initialization(self, interviewer):
        """测试Interviewer初始化"""
        assert interviewer.name == "Bob"
        assert interviewer.profile == "严谨但友好的AI产品经理面试官"
        assert interviewer.goal == "通过结构化提问，全面评估候选人能力"
        assert len(interviewer.actions) == 2  # GenerateQuestion, EvaluateAndFollowUp

    def test_set_resume_context(self, interviewer):
        """测试设置简历上下文"""
        resume_analysis = Mock(spec=ResumeAnalysis)
        interviewer.set_resume_context(resume_analysis)

        assert interviewer.resume_context is resume_analysis

    def test_get_interview_statistics(self, interviewer):
        """测试获取面试统计信息"""
        stats = interviewer.get_interview_statistics()

        assert "agent_name" in stats
        assert stats["agent_name"] == "Bob"
        assert "interviews_completed" in stats
        assert "total_questions_generated" in stats
        assert "profile" in stats
        assert "goal" in stats

    @pytest.mark.asyncio
    async def test_handle_start_interview(self, interviewer):
        """测试处理开始面试"""
        message_data = {
            "action_type": "start_interview",
            "resume_text": "我是张三，有3年产品经理经验...",
            "target_role": "AI产品经理",
            "session_id": "test_001"
        }

        with patch('agents.interviewer.GenerateQuestion.run') as mock_generate:
            mock_question = Mock(spec=InterviewQuestion)
            mock_question.question = "请做个自我介绍"
            mock_question.question_id = "q001"
            mock_question.why_ask = "了解背景"
            mock_question.expected_points = ["背景", "优势"]
            mock_question.estimated_time_minutes = 3
            mock_question.max_time_minutes = 5
            mock_generate.return_value = mock_question

            response = await interviewer._handle_start_interview(message_data)

            assert "第1轮面试问题" in response
            assert "请做个自我介绍" in response
            assert "q001" in response

    @pytest.mark.asyncio
    async def test_handle_submit_answer(self, interviewer):
        """测试处理提交回答"""
        # 先设置一个问题历史
        question = InterviewQuestion(
            question_id="q001",
            question="请介绍你的项目经验",
            question_type=QuestionType.PROJECT_DEEP_DIVE,
            category="项目经验",
            why_ask="了解项目",
            expected_points=["背景", "角色", "成果"],
            difficulty_level=DifficultyLevel.MEDIUM
        )
        interviewer.question_history.append(question)

        message_data = {
            "action_type": "submit_answer",
            "answer_text": "我负责了一个AI项目...",
            "question_id": "q001"
        }

        with patch('agents.interviewer.EvaluateAndFollowUp.run') as mock_evaluate:
            mock_evaluate.return_value = (False, None)  # 不需要追问

            response = await interviewer._handle_submit_answer(message_data)

            assert "回答收到" in response

    @pytest.mark.asyncio
    async def test_handle_next_question(self, interviewer):
        """测试处理下一个问题"""
        # 设置面试状态
        interviewer.current_interview_state = InterviewState(
            session_id="test_001",
            target_role="AI产品经理",
            max_rounds=10,
            current_round=1,
            resume_analysis=Mock()
        )

        with patch('agents.interviewer.GenerateQuestion.run') as mock_generate:
            mock_question = Mock(spec=InterviewQuestion)
            mock_question.question = "你如何处理技术决策？"
            mock_question.question_id = "q002"
            mock_question.why_ask = "了解技术思维"
            mock_question.expected_points = ["分析", "决策"]
            mock_question.estimated_time_minutes = 5
            mock_question.max_time_minutes = 8
            mock_generate.return_value = mock_question

            response = await interviewer._handle_next_question({})

            assert "第2轮面试问题" in response
            assert "技术决策" in response

    @pytest.mark.asyncio
    async def test_handle_next_question_completed(self, interviewer):
        """测试处理已完成面试的下一个问题请求"""
        interviewer.current_interview_state = InterviewState(
            session_id="test_001",
            target_role="AI产品经理",
            max_rounds=10,
            current_round=10,  # 已到最大轮次
            resume_analysis=Mock()
        )

        response = await interviewer._handle_next_question({})

        assert "面试已完成" in response

    def test_determine_message_type(self, interviewer):
        """测试确定消息类型"""
        from metagpt.schema.message import Message

        # 测试开始面试消息
        start_msg = Message(content="start_interview", send_to="Interviewer")
        assert interviewer._determine_message_type(start_msg) == "start_interview"

        # 测试提交回答消息
        answer_msg = Message(content="submit_answer", send_to="Interviewer")
        assert interviewer._determine_message_type(answer_msg) == "submit_answer"

        # 测试下一个问题消息
        next_msg = Message(content="next_question", send_to="Interviewer")
        assert interviewer._determine_message_type(next_msg) == "next_question"

        # 测试未知消息
        unknown_msg = Message(content="hello", send_to="Interviewer")
        assert interviewer._determine_message_type(unknown_msg) == "unknown"

    def test_parse_message_json(self, interviewer):
        """测试解析JSON消息"""
        from metagpt.schema.message import Message

        json_content = '{"action_type": "start_interview", "resume_text": "test"}'
        json_msg = Message(content=json_content, send_to="Interviewer")

        parsed = interviewer._parse_message(json_msg)

        assert parsed["action_type"] == "start_interview"
        assert parsed["resume_text"] == "test"

    def test_parse_message_text(self, interviewer):
        """测试解析文本消息"""
        from metagpt.schema.message import Message

        text_msg = Message(content="hello world", send_to="Interviewer")

        parsed = interviewer._parse_message(text_msg)

        assert parsed["content"] == "hello world"
        assert parsed["action_type"] == "unknown"

    def test_format_question_response(self, interviewer):
        """测试格式化问题响应"""
        question = InterviewQuestion(
            question_id="q001",
            question="请做个自我介绍",
            question_type=QuestionType.OPENING,
            category="开场",
            why_ask="了解背景和动机",
            expected_points=["个人背景", "核心优势", "求职动机"],
            difficulty_level=DifficultyLevel.EASY,
            estimated_time_minutes=3,
            max_time_minutes=5
        )

        response = interviewer._format_question_response(question, 1)

        assert "第1轮面试问题" in response
        assert "请做个自我介绍" in response
        assert "了解背景和动机" in response
        assert "个人背景" in response
        assert "q001" in response
        assert "3分钟" in response


if __name__ == "__main__":
    # 运行测试
    pytest.main([__file__, "-v"])