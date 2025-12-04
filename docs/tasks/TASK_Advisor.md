# CareerAdvisorAgent 任务拆分文档
> **Agent名称：** David - 职业顾问
> **Agent类型：** MetaGPT智能体
> **预估总工时：** 6小时
> **任务数量：** 4个原子任务

---

## 🎯 Agent概述

### 角色定义
David是一位经验丰富的职业发展顾问，专门基于10轮面试的整体表现，为候选人提供个性化的改进建议和职业发展规划。

### 核心职责
1. **整体表现分析** - 综合分析10轮面试的表现数据
2. **优势识别** - 识别候选人最突出的2-3个核心优势
3. **改进建议** - 提供具体、可执行的改进方案
4. **学习规划** - 制定个性化的学习计划和资源推荐

### 核心价值
- **数据驱动** - 基于完整的面试数据进行分析
- **个性化** - 针对每个人的具体情况提供建议
- **可执行** - 所有建议都有具体的行动步骤
- **长期视角** - 不仅针对当前面试，更关注长期发展

---

## 📋 任务拆分详情

### Task D-1: 整体表现分析算法
> **预估工时：** 2小时 | **优先级：** P0 | **依赖：** ScoringAgent完成

#### 📝 任务描述
实现基于10轮面试数据的整体表现分析算法，能够全面评估候选人的综合能力。

#### 🎯 具体工作项
1. **定义综合分析数据结构**
   ```python
   from pydantic import BaseModel, Field
   from typing import List, Dict, Optional
   from datetime import datetime

   class PerformanceTrend(BaseModel):
       dimension: str
       scores: List[float]  # 10轮的分数变化
       trend: str  # "improving", "stable", "declining"
       improvement_rate: float
       volatility: float  # 分数波动性

   class OverallPerformance(BaseModel):
       session_id: str
       candidate_profile: str  # 基于简历的候选人画像
       total_rounds: int
       completion_rate: float  # 面试完成率

       # 整体评分统计
       average_scores: Dict[str, float]  # 各维度平均分
       overall_average: float  # 总体平均分
       score_distribution: Dict[str, int]  # 分数段分布

       # 表现趋势分析
       performance_trends: List[PerformanceTrend]
       overall_trend: str  # 整体趋势

       # 能力画像
       strength_domains: List[str]  # 强项领域
       improvement_domains: List[str]  # 需要改进领域
       consistency_score: float  # 表现一致性分数

       # 关键表现指标
       best_round: int  # 表现最好的轮次
       worst_round: int  # 表现最差的轮次
       most_improved_dimension: str  # 进步最大的维度
       most_consistent_dimension: str  # 最稳定的维度

       analysis_timestamp: datetime
   ```

2. **实现综合表现分析器**
   ```python
   class PerformanceAnalyzer:
       def __init__(self):
           self.analysis_framework = self._load_analysis_framework()
           self.benchmark_data = self._load_benchmark_data()

       async def analyze_overall_performance(
           self,
           interview_history: List[ConversationRound],
           resume_analysis: ResumeAnalysis
       ) -> OverallPerformance:
           # 计算各维度平均分
           dimension_averages = self._calculate_dimension_averages(interview_history)

           # 分析表现趋势
           performance_trends = await self._analyze_performance_trends(interview_history)

           # 识别能力画像
           ability_profile = await self._analyze_ability_profile(
               interview_history, resume_analysis
           )

           # 计算关键指标
           key_metrics = self._calculate_key_metrics(interview_history)

           return OverallPerformance(
               session_id=interview_history[0].session_id,
               candidate_profile=self._generate_candidate_profile(resume_analysis),
               total_rounds=len(interview_history),
               average_scores=dimension_averages,
               overall_average=self._calculate_overall_average(dimension_averages),
               performance_trends=performance_trends,
               ability_profile=ability_profile,
               key_metrics=key_metrics
           )
   ```

3. **实现趋势分析算法**
   ```python
   def _analyze_performance_trends(
       self,
       interview_history: List[ConversationRound]
   ) -> List[PerformanceTrend]:
       trends = []

       for dimension in ["completeness", "clarity", "data_driven", "technical_depth", "product_thinking"]:
           scores = [round.evaluation.get_dimension_score(dimension) for round in interview_history]

           # 计算趋势
           trend = self._calculate_trend(scores)
           improvement_rate = self._calculate_improvement_rate(scores)
           volatility = self._calculate_volatility(scores)

           trends.append(PerformanceTrend(
               dimension=dimension,
               scores=scores,
               trend=trend,
               improvement_rate=improvement_rate,
               volatility=volatility
           ))

       return trends

   def _calculate_trend(self, scores: List[float]) -> str:
       # 使用线性回归分析趋势
       if len(scores) < 3:
           return "insufficient_data"

       # 计算斜率
       x = list(range(len(scores)))
       n = len(scores)
       sum_x = sum(x)
       sum_y = sum(scores)
       sum_xy = sum(x[i] * scores[i] for i in range(n))
       sum_x2 = sum(x[i] ** 2 for i in range(n))

       slope = (n * sum_xy - sum_x * sum_y) / (n * sum_x2 - sum_x ** 2)

       if slope > 0.1:
           return "improving"
       elif slope < -0.1:
           return "declining"
       else:
           return "stable"
   ```

4. **实现能力画像分析**
   ```python
   async def _analyze_ability_profile(
       self,
       interview_history: List[ConversationRound],
       resume_analysis: ResumeAnalysis
   ) -> Dict[str, Any]:
       # 基于面试表现识别能力画像
       dimension_scores = self._aggregate_dimension_scores(interview_history)

       # 识别强项领域
       strength_domains = [
           dim for dim, score in dimension_scores.items()
           if score >= 8.0
       ]

       # 识别需要改进的领域
       improvement_domains = [
           dim for dim, score in dimension_scores.items()
           if score < 6.5
       ]

       # 计算表现一致性
       consistency_score = self._calculate_consistency_score(dimension_scores)

       # 与简历中的自我评估对比
       self_assessment_alignment = self._compare_with_self_assessment(
           dimension_scores, resume_analysis
       )

       return {
           "strength_domains": strength_domains,
           "improvement_domains": improvement_domains,
           "consistency_score": consistency_score,
           "self_assessment_alignment": self_assessment_alignment,
           "overall_ability_level": self._determine_ability_level(dimension_scores)
       }
   ```

#### ✅ 验收标准
- [ ] 能准确分析10轮面试的整体表现
- [ ] 趋势分析算法科学合理
- [ ] 能力画像识别准确
- [ ] 关键指标计算正确
- [ ] 分析结果有说服力和参考价值

#### 📦 交付物
- `backend/models/career_advice.py` - 职业建议数据模型
- `backend/agents/advisor/performance_analyzer.py` - 表现分析器
- `backend/algorithms/trend_analysis.py` - 趋势分析算法
- `backend/tests/test_performance_analysis.py` - 表现分析测试

---

### Task D-2: 改进建议生成算法
> **预估工时：** 1.5小时 | **优先级：** P0 | **依赖：** Task D-1

#### 📝 任务描述
实现基于表现分析的个性化改进建议生成算法，提供具体、可执行的改进方案。

#### 🎯 具体工作项
1. **定义改进建议数据结构**
   ```python
   class ImprovementArea(BaseModel):
       area_name: str
       current_level: float  # 当前水平 (0-10)
       target_level: float   # 目标水平 (0-10)
       gap_analysis: str     # 差距分析
       priority: str         # "high", "medium", "low"
       estimated_timeline: str  # 预估改进时间

   class ActionItem(BaseModel):
       action: str
       description: str
       difficulty: str  # "easy", "medium", "hard"
       estimated_time: str
       resources: List[str]  # 推荐资源
       success_criteria: str  # 成功标准

   class ImprovementPlan(BaseModel):
       improvement_area: ImprovementArea
       action_items: List[ActionItem]
       milestones: List[str]
       success_metrics: List[str]
   ```

2. **实现建议生成引擎**
   ```python
   class ImprovementAdvisor:
       def __init__(self):
           self.improvement_strategies = self._load_improvement_strategies()
           self.action_library = self._load_action_library()
           self.resource_database = self._load_resource_database()

       async def generate_improvement_suggestions(
           self,
           overall_performance: OverallPerformance,
           interview_history: List[ConversationRound]
       ) -> List[ImprovementPlan]:
           # 识别需要改进的领域
           improvement_areas = await self._identify_improvement_areas(overall_performance)

           # 为每个领域生成改进计划
           improvement_plans = []
           for area in improvement_areas:
               plan = await self._create_improvement_plan(
                   area, overall_performance, interview_history
               )
               improvement_plans.append(plan)

           # 按优先级排序
           return sorted(improvement_plans, key=lambda x: self._get_priority_score(x.area.priority))

       async def _identify_improvement_areas(
           self,
           overall_performance: OverallPerformance
       ) -> List[ImprovementArea]:
           areas = []

           # 基于低分维度识别改进领域
           for dimension, avg_score in overall_performance.average_scores.items():
               if avg_score < 7.0:  # 低于7分的维度需要改进
                   area = ImprovementArea(
                       area_name=self._translate_dimension_to_area(dimension),
                       current_level=avg_score,
                       target_level=min(avg_score + 2.0, 9.0),
                       gap_analysis=self._analyze_gap(dimension, avg_score),
                       priority=self._determine_priority(dimension, avg_score),
                       estimated_timeline=self._estimate_timeline(dimension, avg_score)
                   )
                   areas.append(area)

           return areas
   ```

3. **实现行动项生成算法**
   ```python
   async def _generate_action_items(
       self,
       improvement_area: ImprovementArea,
       context: Dict[str, Any]
   ) -> List[ActionItem]:
       action_items = []

       # 基于改进领域选择合适的行动策略
       strategies = self.improvement_strategies.get(improvement_area.area_name, [])

       for strategy in strategies:
           action_item = ActionItem(
               action=strategy["action"],
               description=strategy["description"],
               difficulty=strategy["difficulty"],
               estimated_time=strategy["estimated_time"],
               resources=await self._find_relevant_resources(improvement_area.area_name),
               success_criteria=strategy["success_criteria"]
           )
           action_items.append(action_item)

       return action_items[:5]  # 最多5个行动项
   ```

4. **设计改进策略库**
   ```python
   IMPROVEMENT_STRATEGIES = {
       "产品思维": [
           {
               "action": "学习产品分析方法论",
               "description": "系统学习用户研究、需求分析、产品规划等方法论",
               "difficulty": "medium",
               "estimated_time": "2-3周",
               "success_criteria": "能够独立完成产品需求分析文档"
           },
           {
               "action": "参与产品设计项目",
               "description": "在实际项目中应用产品设计思维，从用户角度思考问题",
               "difficulty": "hard",
               "estimated_time": "1-2个月",
               "success_criteria": "主导完成一个完整的产品设计项目"
           }
       ],
       "技术深度": [
           {
               "action": "深入学习核心技术原理",
               "description": "选择1-2项核心技术，深入学习其原理和实现",
               "difficulty": "medium",
               "estimated_time": "3-4周",
               "success_criteria": "能够向他人清晰解释技术原理"
           }
       ],
       "数据驱动": [
           {
               "action": "建立数据分析习惯",
               "description": "在日常工作中养成用数据支撑决策的习惯",
               "difficulty": "easy",
               "estimated_time": "2-3周",
               "success_criteria": "在每次决策时都能提供数据支撑"
           }
       ]
       # ... 更多策略
   }
   ```

#### ✅ 验收标准
- [ ] 改进建议针对性强，基于实际表现
- [ ] 行动项具体可执行，有明确的时间表
- [ ] 资源推荐相关且有价值
- [ ] 优先级设置合理
- [ ] 成功标准清晰可衡量

#### 📦 交付物
- `backend/agents/advisor/improvement_advisor.py` - 改进建议生成器
- `backend/strategies/improvement_strategies.py` - 改进策略库
- `backend/resources/learning_resources.py` - 学习资源库
- `backend/tests/test_improvement_suggestions.py` - 改进建议测试

---

### Task D-3: 学习规划制定算法
> **预估工时：** 1.5小时 | **优先级：** P1 | **依赖：** Task D-2

#### 📝 任务描述
实现个性化学习规划算法，为候选人制定基于时间线的系统化学习计划。

#### 🎯 具体工作项
1. **定义学习规划数据结构**
   ```python
   class LearningMilestone(BaseModel):
       milestone_name: str
       target_date: datetime
       description: str
       prerequisites: List[str]
       learning_activities: List[str]
       assessment_methods: List[str]
       success_indicators: List[str]

   class LearningPlan(BaseModel):
       plan_name: str
       duration_months: int
       focus_areas: List[str]
       milestones: List[LearningMilestone]
       weekly_commitment: int  # 每周学习小时数
       total_estimated_hours: int

       # 资源配置
       recommended_courses: List[Dict[str, str]]
       recommended_books: List[Dict[str, str]]
       recommended_projects: List[Dict[str, str]]

       # 进度跟踪
       progress_tracking_method: str
       review_frequency: str
       adjustment_criteria: List[str]
   ```

2. **实现学习规划引擎**
   ```python
   class LearningPlanner:
       def __init__(self):
           self.learning_frameworks = self._load_learning_frameworks()
           self.milestone_templates = self._load_milestone_templates()
           self.resource_database = self._load_resource_database()

       async def create_learning_plan(
           self,
           improvement_plans: List[ImprovementPlan],
           candidate_profile: Dict[str, Any],
           time_constraint: str  # "1_month", "3_months", "6_months"
       ) -> LearningPlan:
           # 分析学习目标和约束
           learning_goals = self._extract_learning_goals(improvement_plans)
           available_time = self._calculate_available_time(time_constraint)

           # 设计里程碑
           milestones = await self._design_milestones(
               learning_goals, available_time, candidate_profile
           )

           # 配置学习资源
           resources = await self._configure_learning_resources(
               learning_goals, candidate_profile
           )

           # 制定进度跟踪方案
           tracking_plan = self._design_tracking_plan(milestones)

           return LearningPlan(
               plan_name=f"AI产品经理能力提升计划",
               duration_months=self._convert_time_constraint(time_constraint),
               focus_areas=learning_goals,
               milestones=milestones,
               weekly_commitment=self._calculate_weekly_commitment(available_time),
               total_estimated_hours=self._calculate_total_hours(milestones),
               recommended_resources=resources,
               progress_tracking=tracking_plan
           )
   ```

3. **实现里程碑设计算法**
   ```python
   async def _design_milestones(
       self,
       learning_goals: List[str],
       available_time: Dict[str, int],
       candidate_profile: Dict[str, Any]
   ) -> List[LearningMilestone]:
       milestones = []

       # 基于学习目标生成基础里程碑
       for goal in learning_goals:
           milestone_template = self.milestone_templates.get(goal)
           if milestone_template:
               milestone = LearningMilestone(
                   milestone_name=milestone_template["name"],
                   target_date=self._calculate_target_date(available_time, len(milestones)),
                   description=milestone_template["description"],
                   prerequisites=milestone_template["prerequisites"],
                   learning_activities=milestone_template["activities"],
                   assessment_methods=milestone_template["assessments"],
                   success_indicators=milestone_template["success_indicators"]
               )
               milestones.append(milestone)

       # 根据候选人背景调整里程碑
       adjusted_milestones = await self._adjust_milestones_for_candidate(
           milestones, candidate_profile
       )

       # 优化里程碑顺序和依赖关系
       optimized_milestones = self._optimize_milestone_sequence(adjusted_milestones)

       return optimized_milestones
   ```

4. **实现资源推荐算法**
   ```python
   async def _configure_learning_resources(
       self,
       learning_goals: List[str],
       candidate_profile: Dict[str, Any]
   ) -> Dict[str, List[Dict[str, str]]]:
       resources = {
           "courses": [],
           "books": [],
           "projects": [],
           "mentors": []
       }

       for goal in learning_goals:
           # 推荐相关课程
           goal_courses = await self._recommend_courses(goal, candidate_profile)
           resources["courses"].extend(goal_courses)

           # 推荐相关书籍
           goal_books = await self._recommend_books(goal, candidate_profile)
           resources["books"].extend(goal_books)

           # 推荐实践项目
           goal_projects = await self._recommend_projects(goal, candidate_profile)
           resources["projects"].extend(goal_projects)

       # 去重和排序
       for resource_type in resources:
           resources[resource_type] = self._deduplicate_and_rank(
               resources[resource_type]
           )[:5]  # 每类最多推荐5个

       return resources
   ```

#### ✅ 验收标准
- [ ] 学习计划个性化程度高
- [ ] 里程碑设计合理且有挑战性
- [ ] 资源推荐相关且实用
- [ ] 时间安排现实可行
- [ ] 进度跟踪机制完善

#### 📦 交付物
- `backend/agents/advisor/learning_planner.py` - 学习规划器
- `backend/templates/milestone_templates.py` - 里程碑模板
- `backend/repositories/resource_repository.py` - 资源库
- `backend/tests/test_learning_planning.py` - 学习规划测试

---

### Task D-4: 建议质量验证
> **预估工时：** 1小时 | **优先级：** P1 | **依赖：** Task D-3

#### 📝 任务描述
实现建议质量验证机制，确保生成的建议有价值、可执行且符合用户实际情况。

#### 🎯 具体工作项
1. **实现建议质量评估器**
   ```python
   class AdviceQualityAssessor:
       def __init__(self):
           self.quality_criteria = self._load_quality_criteria()
           self.benchmark_advice = self._load_benchmark_advice()

       async def assess_advice_quality(
           self,
           career_advice: CareerAdvice,
           candidate_context: Dict[str, Any]
       ) -> QualityAssessment:
           # 评估建议的相关性
           relevance_score = await self._assess_relevance(
               career_advice, candidate_context
           )

           # 评估建议的可执行性
           feasibility_score = await self._assess_feasibility(
               career_advice, candidate_context
           )

           # 评估建议的完整性
           completeness_score = await self._assess_completeness(career_advice)

           # 评估建议的个性化程度
           personalization_score = await self._assess_personalization(
               career_advice, candidate_context
           )

           return QualityAssessment(
               overall_score=self._calculate_overall_quality_score([
                   relevance_score, feasibility_score, completeness_score, personalization_score
               ]),
               dimension_scores={
                   "relevance": relevance_score,
                   "feasibility": feasibility_score,
                   "completeness": completeness_score,
                   "personalization": personalization_score
               },
               quality_feedback=self._generate_quality_feedback([
                   relevance_score, feasibility_score, completeness_score, personalization_score
               ])
           )
   ```

2. **实现建议优化器**
   ```python
   class AdviceOptimizer:
       def __init__(self):
           self.optimization_rules = self._load_optimization_rules()
           self.success_patterns = self._load_success_patterns()

       async def optimize_advice(
           self,
           career_advice: CareerAdvice,
           quality_assessment: QualityAssessment
       ) -> CareerAdvice:
           optimized_advice = career_advice.copy()

           # 基于质量评估结果优化建议
           if quality_assessment.dimension_scores["relevance"] < 0.8:
               optimized_advice = await self._improve_relevance(optimized_advice)

           if quality_assessment.dimension_scores["feasibility"] < 0.8:
               optimized_advice = await self._improve_feasibility(optimized_advice)

           if quality_assessment.dimension_scores["completeness"] < 0.8:
               optimized_advice = await self._improve_completeness(optimized_advice)

           if quality_assessment.dimension_scores["personalization"] < 0.8:
               optimized_advice = await self._improve_personalization(optimized_advice)

           return optimized_advice
   ```

3. **实现用户反馈收集机制**
   ```python
   class FeedbackCollector:
       def __init__(self):
           self.feedback_questions = self._load_feedback_questions()
           self.feedback_storage = FeedbackStorage()

       async def collect_feedback(
           self,
           session_id: str,
           career_advice: CareerAdvice
       ) -> FeedbackRequest:
           return FeedbackRequest(
               session_id=session_id,
               advice_id=career_advice.advice_id,
               questions=[
                   {
                       "question": "这些建议对您有帮助吗？",
                       "type": "rating",
                       "scale": "1-5"
                   },
                   {
                       "question": "您认为哪些建议最有价值？",
                       "type": "multiple_choice",
                       "options": [suggestion.suggestion for suggestion in career_advice.suggestions]
                   },
                   {
                       "question": "您计划执行哪些行动项？",
                       "type": "checkbox",
                       "options": self._extract_action_items(career_advice)
                   }
               ]
           )

       async def store_feedback(
           self,
           feedback_response: FeedbackResponse
       ) -> None:
           await self.feedback_storage.save(feedback_response)
   ```

4. **实现持续改进机制**
   ```python
   class ContinuousImprovement:
       def __init__(self):
           self.feedback_analyzer = FeedbackAnalyzer()
           self.advice_adjuster = AdviceAdjuster()

       async def improve_advice_quality(
           self,
           feedback_history: List[FeedbackResponse]
       ) -> ImprovementReport:
           # 分析反馈模式
           feedback_patterns = await self.feedback_analyzer.analyze_patterns(feedback_history)

           # 识别改进机会
           improvement_opportunities = await self._identify_improvement_opportunities(
               feedback_patterns
           )

           # 调整建议生成策略
           strategy_adjustments = await self._generate_strategy_adjustments(
               improvement_opportunities
           )

           return ImprovementReport(
               feedback_patterns=feedback_patterns,
               improvement_opportunities=improvement_opportunities,
               strategy_adjustments=strategy_adjustments,
               expected_impact=self._estimate_expected_impact(strategy_adjustments)
           )
   ```

#### ✅ 验收标准
- [ ] 建议质量评估准确
- [ ] 优化机制有效
- [ ] 用户反馈收集便捷
- [ ] 持续改进机制完善
- [ ] 建议满意度 > 85%

#### 📦 交付物
- `backend/agents/advice/quality_assessor.py` - 质量评估器
- `backend/agents/advice/advice_optimizer.py` - 建议优化器
- `backend/feedback/feedback_collector.py` - 反馈收集器
- `backend/tests/test_advice_quality.py` - 建议质量测试

---

## 🔄 任务依赖关系

```mermaid
graph TD
    A[ScoringAgent完成] --> B[Task D-1: 表现分析]
    B --> C[Task D-2: 改进建议]
    C --> D[Task D-3: 学习规划]
    D --> E[Task D-4: 质量验证]

    B --> F[综合评估API]
    C --> G[改进建议API]
    D --> H[学习计划API]
    E --> I[质量监控面板]
```

## 🎯 整体验收标准

### 功能验收
- [ ] 能准确分析10轮面试的整体表现
- [ ] 改进建议个性化且可执行
- [ ] 学习计划系统且实用
- [ ] 建议质量稳定可靠
- [ ] 支持用户反馈和持续改进

### 技术验收
- [ ] 分析响应时间 < 5秒
- [ ] 建议生成准确率 > 85%
- [ ] 个性化程度 > 80%
- [ ] 用户满意度 > 85%
- [ ] 代码测试覆盖率 > 85%

### 用户体验验收
- [ ] 建议内容具体且有用
- [ ] 学习计划现实可行
- [ ] 反馈机制便捷友好
- [ ] 建议更新及时
- [ ] 整体体验有价值

## 🚀 风险和应对

### 主要风险
1. **建议通用化** - 建议可能过于通用，缺乏个性化
2. **执行难度高** - 建议可能过于理想化，执行难度大
3. **质量不稳定** - 自动生成的建议质量可能不稳定

### 应对策略
1. **个性化优化** - 基于用户数据深度个性化
2. **现实性检查** - 设置可行性验证机制
3. **质量控制** - 实施多重质量检查和人工审核

---

**📋 文档版本：** v1.0
**👤 负责人：** Claude Code
**📅 预计完成：** Day 5
**🎯 状态：** Ready for Development