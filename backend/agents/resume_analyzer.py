"""
ResumeAnalyzer Agent - Alice
资深简历分析师，负责深度分析候选人简历，识别核心优势和潜在追问点。
"""

import re
import json
from typing import Dict, List, Optional, Any
from datetime import datetime

from metagpt.actions.action import Action
from metagpt.roles.role import Role
from metagpt.schema.message import Message
from metagpt.const import MESSAGE_ROUTE_TO_ALL

from ..models.resume import BasicInfo, ProjectExperience, ResumeAnalysis
from ..utils.logger import get_logger
from ..exceptions.custom_exceptions import ResumeAnalysisError
from ..utils.cost_tracker import CostTracker
from ..config.settings import settings

logger = get_logger(__name__)
cost_tracker = CostTracker()


class AnalyzeResume(Action):
    """
    简历分析Action - 实现具体的简历分析逻辑
    使用PRP五层上下文Prompt设计
    """

    def __init__(self):
        super().__init__()
        self.name = "AnalyzeResume"
        self.desc = "分析候选人简历，提取关键信息并评估竞争力"

    async def run(self, resume_text: str, **kwargs) -> ResumeAnalysis:
        """
        执行简历分析

        Args:
            resume_text: 简历文本内容

        Returns:
            ResumeAnalysis: 结构化的简历分析结果

        Raises:
            ResumeAnalysisError: 简历分析失败时抛出
        """
        try:
            logger.info(f"Starting resume analysis, text length: {len(resume_text)}")

            # 记录成本追踪开始
            start_time = datetime.now()

            # 输入验证
            if not resume_text or len(resume_text.strip()) < 50:
                raise ResumeAnalysisError("简历文本过短，请提供有效的简历内容")

            # 执行简历分析的主要步骤
            basic_info = self._extract_basic_info(resume_text)
            experiences = self._extract_project_experiences(resume_text)
            strengths = self._identify_strengths(basic_info, experiences)
            weak_points = self._identify_weak_points(basic_info, experiences)
            overall_assessment = self._generate_overall_assessment(
                basic_info, experiences, strengths, weak_points
            )

            # 计算整体评分
            overall_score = self._calculate_overall_score(
                basic_info, experiences, strengths, weak_points
            )

            # 确定竞争力等级
            competitive_level = self._determine_competitive_level(overall_score)

            # 构建分析结果
            analysis_result = ResumeAnalysis(
                resume_text_length=len(resume_text),
                basic_info=basic_info,
                experiences=experiences,
                strengths=strengths,
                weak_points=weak_points,
                overall_assessment=overall_assessment,
                competitive_level=competitive_level,
                overall_score=overall_score
            )

            # 记录成本追踪（模拟LLM调用）
            processing_time = (datetime.now() - start_time).total_seconds()
            cost_tracker.record_call(
                agent="ResumeAnalyzer",
                action="AnalyzeResume",
                input_tokens=len(resume_text) // 4,  # 粗略估算
                output_tokens=500  # 粗略估算
            )

            logger.info(f"Resume analysis completed in {processing_time:.2f}s")
            return analysis_result

        except Exception as e:
            logger.error(f"Resume analysis failed: {str(e)}")
            raise ResumeAnalysisError(f"简历分析失败: {str(e)}")

    def _extract_basic_info(self, resume_text: str) -> BasicInfo:
        """提取基本信息"""
        try:
            # 姓名提取 - 简单模式，寻找第一行的中文姓名
            name = self._extract_name(resume_text)

            # 邮箱提取
            email = self._extract_email(resume_text)

            # 电话提取
            phone = self._extract_phone(resume_text)

            # 技能提取
            technical_skills = self._extract_technical_skills(resume_text)

            # 软技能提取
            soft_skills = self._extract_soft_skills(resume_text)

            # 工作经验计算
            total_years_experience = self._calculate_experience(resume_text)

            # 当前职位提取
            current_role = self._extract_current_role(resume_text)

            # 教育背景提取
            education = self._extract_education(resume_text)

            return BasicInfo(
                name=name,
                email=email,
                phone=phone,
                location=None,  # 可选字段，暂不实现
                linkedin=None,  # 可选字段，暂不实现
                github=None,    # 可选字段，暂不实现
                education=education,
                technical_skills=technical_skills,
                soft_skills=soft_skills,
                total_years_experience=total_years_experience,
                current_role=current_role,
                target_roles=[]  # 可选字段，暂不实现
            )

        except Exception as e:
            logger.error(f"Basic info extraction failed: {str(e)}")
            # 返回默认值避免完全失败
            return BasicInfo(
                name="候选人",
                email=None,
                phone=None,
                education=[],
                technical_skills=[],
                soft_skills=[],
                total_years_experience=0.0,
                current_role=None,
                target_roles=[]
            )

    def _extract_project_experiences(self, resume_text: str) -> List[ProjectExperience]:
        """提取项目经历"""
        try:
            # 使用正则表达式和关键词匹配提取项目经历
            projects = []

            # 寻找项目经历的模式
            project_patterns = [
                r'项目[一二三四五六七八九十\d]+[:：]\s*(.+?)(?=\n(?:项目|工作经历|教育|$))',
                r'Project\s*\d*[:：]\s*(.+?)(?=\n(?:Project|Work Experience|Education|$))',
                r'(\d{4}[-年]\d{1,2}[-月]?\s*[-~至到]\s*\d{4}[-年]\d{1,2}[-月]?)\s*(.+?)(?=\n\d{4}|$)',
                r'【(.+?)】.*?(\d{4}[-年]\d{1,2}[-月]?\s*[-~至到]\s*\d{4}[-年]\d{1,2}[-月]?)'
            ]

            for pattern in project_patterns:
                matches = re.findall(pattern, resume_text, re.DOTALL | re.IGNORECASE)
                for match in matches:
                    if isinstance(match, tuple):
                        if len(match) == 2:
                            # 模式4: 项目名和时间
                            project_name, duration = match
                            description = self._extract_project_description(resume_text, project_name)
                        else:
                            continue
                    else:
                        # 模式1,2: 项目描述
                        project_desc = match.strip()
                        project_name = self._extract_project_name_from_desc(project_desc)
                        duration = self._extract_duration_from_desc(project_desc)
                        description = project_desc

                    # 提取项目角色
                    role = self._extract_project_role(description)

                    # 提取技术栈
                    technologies = self._extract_technologies_from_project(description)

                    # 提取职责
                    responsibilities = self._extract_responsibilities(description)

                    # 提取成就
                    achievements = self._extract_achievements(description)

                    # 提取量化指标
                    quantifiable_metrics = self._extract_quantifiable_metrics(description)

                    # 评估项目复杂度
                    complexity = self._assess_project_complexity(description, technologies)

                    if project_name and len(project_name) > 1:
                        project = ProjectExperience(
                            project_name=project_name,
                            role=role,
                            duration=duration or "未知",
                            description=description,
                            responsibilities=responsibilities,
                            technologies=technologies,
                            achievements=achievements,
                            quantifiable_metrics=quantifiable_metrics,
                            complexity=complexity
                        )
                        projects.append(project)

            # 去重 - 避免重复项目
            seen_projects = set()
            unique_projects = []
            for project in projects:
                project_key = f"{project.project_name}_{project.duration}"
                if project_key not in seen_projects:
                    seen_projects.add(project_key)
                    unique_projects.append(project)

            return unique_projects[:5]  # 最多返回5个项目经历

        except Exception as e:
            logger.error(f"Project extraction failed: {str(e)}")
            return []

    def _identify_strengths(self, basic_info: BasicInfo, experiences: List[ProjectExperience]) -> List[str]:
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

    def _identify_weak_points(self, basic_info: BasicInfo, experiences: List[ProjectExperience]) -> List[str]:
        """识别薄弱点"""
        weak_points = []

        # 1. 经验连贯性检查
        if self._has_experience_gaps(experiences):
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

    

class ResumeAnalyzer(Role):
    """
    简历分析师Agent - Alice
    资深简历分析师和面试专家，专门负责深度分析候选人简历
    """

    def __init__(self):
        super().__init__()
        self.set_actions([AnalyzeResume])
        self._watch({Message})

        # Agent配置
        self.name = "Alice"
        self.profile = "资深简历分析师和面试专家"
        self.goal = "深入分析候选人简历，识别优势和潜在追问点"
        self.constraints = "必须客观、专业，提供可执行的分析结果"

        # 状态管理
        self.analysis_count = 0
        self.total_processed_time = 0.0

        logger.info(f"ResumeAnalyzer agent '{self.name}' initialized")

    async def _think(self) -> None:
        """Agent思考逻辑 - 决定是否执行分析"""
        # 根据消息内容和当前状态决定行动
        if self.received_message_count == 0:
            logger.info("No messages received, waiting for resume text")
            return

        logger.info(f"Received {self.received_message_count} messages, ready to analyze")

    async def _act(self) -> Message:
        """Agent行动逻辑 - 执行简历分析"""
        logger.info("ResumeAnalyzer starting action")

        # 获取最新的消息
        message = self.get_latest_message()
        if not message:
            return Message(content="No resume text provided", send_to="User")

        try:
            # 提取简历文本
            resume_text = self._extract_resume_text_from_message(message)

            # 执行分析
            start_time = datetime.now()
            analysis_result = await AnalyzeResume().run(resume_text)
            processing_time = (datetime.now() - start_time).total_seconds()

            # 更新统计
            self.analysis_count += 1
            self.total_processed_time += processing_time

            # 格式化结果为可读文本
            result_text = self._format_analysis_result(analysis_result)

            logger.info(f"Analysis #{self.analysis_count} completed in {processing_time:.2f}s")

            # 返回分析结果
            return Message(
                content=result_text,
                send_to=MESSAGE_ROUTE_TO_ALL,
                cause_by=AnalyzeResume
            )

        except Exception as e:
            error_msg = f"Resume analysis failed: {str(e)}"
            logger.error(error_msg)
            return Message(content=error_msg, send_to="User")

    def _extract_resume_text_from_message(self, message: Message) -> str:
        """从消息中提取简历文本"""
        if hasattr(message, 'content'):
            return message.content
        elif isinstance(message, dict) and 'content' in message:
            return message['content']
        else:
            return str(message)

    def _format_analysis_result(self, analysis: ResumeAnalysis) -> str:
        """格式化分析结果为可读文本"""
        result = f"""
# 简历分析报告

## 基本信息
- 姓名: {analysis.basic_info.name}
- 邮箱: {analysis.basic_info.email}
- 技术技能: {', '.join(analysis.basic_info.technical_skills)}
- 工作经验: {analysis.basic_info.total_years_experience}年

## 项目经历 ({len(analysis.experiences)}个)
"""

        for i, exp in enumerate(analysis.experiences, 1):
            result += f"""
### 项目 {i}: {exp.project_name}
- 角色: {exp.role}
- 时间: {exp.duration}
- 技术栈: {', '.join(exp.technologies)}
- 描述: {exp.description}
"""

        result += f"""
## 分析结果
- 整体评分: {analysis.overall_score}/10
- 竞争力等级: {analysis.competitive_level}
- 整体评估: {analysis.overall_assessment}

### 核心优势
"""
        for strength in analysis.strengths:
            result += f"- {strength}\n"

        result += "\n### 待改进点\n"
        for weak_point in analysis.weak_points:
            result += f"- {weak_point}\n"

        return result

    def get_statistics(self) -> Dict[str, Any]:
        """获取Agent统计信息"""
        avg_time = self.total_processed_time / self.analysis_count if self.analysis_count > 0 else 0
        return {
            "agent_name": self.name,
            "analysis_count": self.analysis_count,
            "total_processing_time": self.total_processed_time,
            "average_processing_time": avg_time,
            "profile": self.profile,
            "goal": self.goal
        }

    # Helper methods for information extraction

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

    def _extract_education(self, text: str) -> List[Dict[str, str]]:
        """提取教育背景"""
        education_keywords = ['博士', '硕士', '本科', '大专', 'Bachelor', 'Master', 'PhD', 'University', '大学', '学院']
        education_info = []

        lines = text.split('\n')
        for i, line in enumerate(lines):
            if any(keyword in line for keyword in education_keywords):
                # 获取包含教育信息的行以及可能的下一行
                edu_line = line.strip()
                if len(edu_line) > 5:
                    # 解析教育信息为结构化格式
                    edu_dict = self._parse_education_line(edu_line)
                    if edu_dict:
                        education_info.append(edu_dict)

        return education_info[:3]  # 最多返回3条教育信息

    def _parse_education_line(self, line: str) -> Optional[Dict[str, str]]:
        """解析教育信息行为结构化数据"""
        # 尝试匹配常见的教育信息格式
        patterns = [
            r'(\d{4}[-年]\d{1,2}[-月]?)\s*[-~至到]\s*(\d{4}[-年]\d{1,2}[-月]?).*?([^\s]+大学?[^\s]*).*?([^\s]+专业?[^\s]*)',
            r'([^\s]+大学?[^\s]*).*?([^\s]+专业?[^\s]*).*?(\w+)',
            r'(Bachelor|Master|PhD).*?in\s*([^\s]+).*?at\s*([^\s]+)'
        ]

        for pattern in patterns:
            match = re.search(pattern, line, re.IGNORECASE)
            if match:
                groups = match.groups()
                if len(groups) >= 2:
                    return {
                        "school": groups[0] if not groups[0].isdigit() else groups[1],
                        "degree": groups[1] if groups[1] else groups[-1],
                        "level": self._determine_education_level(groups[1] if groups[1] else groups[-1])
                    }

        # 如果没有匹配到复杂模式，返回简单解析
        return {
            "school": "未知学校",
            "degree": line,
            "level": self._determine_education_level(line)
        }

    def _determine_education_level(self, text: str) -> str:
        """确定教育等级"""
        if any(keyword in text for keyword in ['博士', 'PhD', 'Doctor']):
            return "博士"
        elif any(keyword in text for keyword in ['硕士', 'Master']):
            return "硕士"
        elif any(keyword in text for keyword in ['本科', 'Bachelor']):
            return "本科"
        elif any(keyword in text for keyword in ['大专', 'College']):
            return "大专"
        else:
            return "其他"

    def _extract_project_name_from_desc(self, description: str) -> str:
        """从项目描述中提取项目名称"""
        lines = description.strip().split('\n')
        if lines:
            first_line = lines[0].strip()
            if len(first_line) > 1 and len(first_line) < 100:
                # 移除常见的前缀
                prefixes = ['项目名称：', '项目：', 'Project：', 'Project Name：']
                for prefix in prefixes:
                    if first_line.startswith(prefix):
                        return first_line.replace(prefix, '').strip()
                return first_line
        return "未知项目"

    def _extract_duration_from_desc(self, description: str) -> Optional[str]:
        """从项目描述中提取项目时间"""
        duration_patterns = [
            r'(\d{4}[-年]\d{1,2}[-月]?\s*[-~至到]\s*\d{4}[-年]\d{1,2}[-月]?)',
            r'(\d{4}[-年]\d{1,2}[-月]?\s*[-~至到]\s*至今)',
            r'(\d{4}\.\d+\s*[-~至到]\s*\d{4}\.\d+)',
            r'(\d{1,2}\s*个月)',
            r'(\d+\s*周)'
        ]

        for pattern in duration_patterns:
            matches = re.findall(pattern, description)
            if matches:
                return matches[0]

        return None

    def _extract_project_description(self, text: str, project_name: str) -> str:
        """从全文中提取特定项目的描述"""
        # 寻找包含项目名称的段落
        lines = text.split('\n')
        description_lines = []
        capturing = False

        for line in lines:
            if project_name in line:
                capturing = True
                description_lines.append(line)
            elif capturing:
                if line.strip() == '' or any(keyword in line for keyword in ['项目', '工作经历', '教育', 'Project']):
                    break
                description_lines.append(line)

        return '\n'.join(description_lines) if description_lines else f"项目：{project_name}"

    def _extract_project_role(self, description: str) -> str:
        """从项目描述中提取角色"""
        role_keywords = ['负责人', '开发工程师', '前端开发', '后端开发', '全栈开发', '架构师',
                        '技术经理', '产品经理', '项目经理', '核心开发', '主要开发', 'Lead',
                        'Developer', 'Engineer', 'Manager', 'Architect']

        for keyword in role_keywords:
            if keyword in description:
                return keyword

        return "参与者"

    def _extract_technologies_from_project(self, description: str) -> List[str]:
        """从项目描述中提取技术栈"""
        return self._extract_technical_skills(description)

    def _extract_responsibilities(self, description: str) -> List[str]:
        """从项目描述中提取职责"""
        responsibility_patterns = [
            r'[•·\-*]\s*(.+)',
            r'(\d+\.\s*.+)',
            r'(职责[：:].+)',
            r'(负责[：:].+)'
        ]

        responsibilities = []
        for pattern in responsibility_patterns:
            matches = re.findall(pattern, description)
            for match in matches:
                resp = match.strip()
                if len(resp) > 10 and len(resp) < 200:
                    responsibilities.append(resp)

        return responsibilities[:5]  # 最多返回5条职责

    def _extract_achievements(self, description: str) -> List[str]:
        """从项目描述中提取成就"""
        achievement_keywords = ['完成', '实现', '优化', '提升', '降低', '增加', '达到', '获得', '赢得']
        lines = description.split('\n')

        achievements = []
        for line in lines:
            if any(keyword in line for keyword in achievement_keywords):
                # 寻找包含数字的成就
                if re.search(r'\d+', line):
                    achievements.append(line.strip())

        return achievements[:3]  # 最多返回3条成就

    def _extract_quantifiable_metrics(self, description: str) -> List[str]:
        """从项目描述中提取量化指标"""
        # 匹配包含数字的指标
        metric_patterns = [
            r'(\d+%?)',  # 百分比
            r'(\d+\s*[万千十百]?[元人次次])',  # 数量+单位
            r'(\d+\s*倍)',  # 倍数
            r'(\d+\s*[个项款])',  # 数量
            r'(\d+\.\d+)',  # 小数
            r'(第\d+[名位])',  # 排名
            r'(TOP\d+)',  # 排名
        ]

        metrics = []
        for pattern in metric_patterns:
            matches = re.findall(pattern, description)
            for match in matches:
                # 获取包含这个指标的完整短语
                context = self._get_metric_context(description, match)
                if context and len(context) < 100:
                    metrics.append(context)

        return list(set(metrics))  # 去重

    def _get_metric_context(self, text: str, metric: str) -> str:
        """获取指标所在的上下文"""
        lines = text.split('\n')
        for line in lines:
            if metric in line:
                return line.strip()
        return ""

    def _assess_project_complexity(self, description: str, technologies: List[str]) -> str:
        """评估项目复杂度"""
        complexity_score = 0

        # 基于技术栈数量
        complexity_score += min(len(technologies) // 2, 3)

        # 基于描述长度
        if len(description) > 500:
            complexity_score += 1
        elif len(description) > 200:
            complexity_score += 0.5

        # 基于关键词
        complex_keywords = ['架构', '设计', '优化', '性能', '高并发', '分布式', '微服务', '大数据', '人工智能', '机器学习']
        for keyword in complex_keywords:
            if keyword in description:
                complexity_score += 0.5

        # 基于团队协作指标
        team_keywords = ['团队', '协作', '沟通', '管理', '领导']
        if any(keyword in description for keyword in team_keywords):
            complexity_score += 0.5

        # 确定复杂度等级
        if complexity_score >= 4:
            return "highly_complex"
        elif complexity_score >= 2.5:
            return "complex"
        elif complexity_score >= 1:
            return "medium"
        else:
            return "simple"

    # Helper methods for strengths and weaknesses analysis

    def _assess_technical_depth(self, basic_info: BasicInfo, experiences: List[ProjectExperience]) -> float:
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

    def _has_experience_gaps(self, experiences: List[ProjectExperience]) -> bool:
        """检查工作经验是否有空档期"""
        if len(experiences) < 2:
            return False

        # 简单检查：如果项目时间跨度很大但项目数量少，可能有空档
        # 这里简化处理，实际应用中可以更精确地解析时间
        return len(experiences) < 3 and len(experiences) > 0

    def _has_deep_tech_skills(self, basic_info: BasicInfo, experiences: List[ProjectExperience]) -> bool:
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

    def _has_modern_tech_stack(self, experiences: List[ProjectExperience]) -> bool:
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

    def _has_career_progression(self, experiences: List[ProjectExperience]) -> bool:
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

    def _generate_overall_assessment(self, basic_info: BasicInfo,
                                   experiences: List[ProjectExperience],
                                   strengths: List[str],
                                   weak_points: List[str]) -> str:
        """生成整体评估"""
        assessment_parts = []

        # 基础评估
        if basic_info.total_years_experience >= 5:
            assessment_parts.append(f"候选人拥有{basic_info.total_years_experience}年工作经验")
        elif basic_info.total_years_experience >= 2:
            assessment_parts.append(f"候选人具备{basic_info.total_years_experience}年工作经验")
        else:
            assessment_parts.append("候选人处于职业发展初期")

        # 技术能力评估
        tech_count = len(basic_info.technical_skills)
        if tech_count >= 8:
            assessment_parts.append("技术栈全面，覆盖多个领域")
        elif tech_count >= 5:
            assessment_parts.append("技术基础扎实，具备良好的技术广度")
        else:
            assessment_parts.append("具备基础的技术能力")

        # 项目经验评估
        if len(experiences) >= 3:
            assessment_parts.append("项目经验丰富")
        elif len(experiences) >= 1:
            assessment_parts.append("有实际项目经验")
        else:
            assessment_parts.append("项目经验相对有限")

        # 优势总结
        if len(strengths) >= 3:
            assessment_parts.append("整体表现优秀")
        elif len(strengths) >= 1:
            assessment_parts.append("具备良好的发展潜力")
        else:
            assessment_parts.append("需要在多个方面进一步提升")

        # 改进建议
        if weak_points:
            assessment_parts.append("建议在相关领域加强积累")

        return "，".join(assessment_parts) + "。"

    def _calculate_overall_score(self, basic_info: BasicInfo,
                               experiences: List[ProjectExperience],
                               strengths: List[str],
                               weak_points: List[str]) -> float:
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

    def _determine_competitive_level(self, score: float) -> str:
        """确定竞争力等级"""
        if score >= 8.5:
            return "优秀候选人"
        elif score >= 7.0:
            return "良好候选人"
        elif score >= 5.5:
            return "一般候选人"
        else:
            return "需提升候选人"