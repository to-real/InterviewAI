# ScoringAgent 任务拆分文档
> **Agent名称：** Carol - 评分专家
> **Agent类型：** MetaGPT智能体
> **预估总工时：** 8小时
> **任务数量：** 4个原子任务

---

## 🎯 Agent概述

### 角色定义
Carol是一位客观的面试评估专家，负责多维度评估候选人回答质量，提供详细、可执行的反馈和改进建议。

### 核心职责
1. **多维度评分** - 从5个维度对回答进行评分
2. **质量分析** - 识别回答中的亮点和不足
3. **反馈生成** - 提供具体、可执行的改进建议
4. **一致性保证** - 确保评分标准的稳定和一致

### 评分维度详解
1. **内容完整性 (Completeness)** - 0-10分：是否全面回答问题
2. **逻辑清晰度 (Clarity)** - 0-10分：表达是否结构化、条理清晰
3. **数据支撑 (Data-Driven)** - 0-10分：是否有具体数字和量化指标
4. **技术深度 (Technical Depth)** - 0-10分：技术原理理解程度
5. **产品思维 (Product Thinking)** - 0-10分：用户视角和商业思考

---

## 📋 任务拆分详情

### Task C-1: 评分算法核心实现
> **预估工时：** 2小时 | **优先级：** P0 | **依赖：** InterviewerAgent完成

#### 📝 任务描述
实现5个维度的评分算法，建立科学的评分模型和计算逻辑。

#### 🎯 具体工作项
1. **定义评分数据结构**
   ```python
   from pydantic import BaseModel, Field
   from typing import List, Dict, Optional
   from enum import Enum

   class DimensionScore(BaseModel):
       dimension: str
       score: float = Field(ge=0, le=10, description="分数范围0-10")
       reasoning: str  # 评分理由
       evidence: List[str]  # 支撑评分的具体证据

   class EvaluationResult(BaseModel):
       session_id: str
       round_number: int
       question_summary: str
       answer_summary: str

       # 5个维度评分
       completeness_score: DimensionScore
       clarity_score: DimensionScore
       data_driven_score: DimensionScore
       technical_depth_score: DimensionScore
       product_thinking_score: DimensionScore

       # 综合评分
       overall_score: float = Field(ge=0, le=10)

       # 详细反馈
       strengths: List[str]  # 做得好的2-3点
       weaknesses: List[str]  # 可以改进的2-3点
       detailed_feedback: str  # 详细文字反馈

       # 改进建议
       improvement_suggestions: List[str]

       evaluation_timestamp: datetime
   ```

2. **实现维度评分器**
   ```python
   class DimensionScorer:
       def __init__(self):
           self.scoring_criteria = self._load_scoring_criteria()
           self.llm_client = AnthropicClient()

       async def score_completeness(
           self,
           question: InterviewQuestion,
           answer: str,
           context: Dict[str, Any]
       ) -> DimensionScore:
           # 评估内容完整性
           pass

       async def score_clarity(
           self,
           question: InterviewQuestion,
           answer: str,
           context: Dict[str, Any]
       ) -> DimensionScore:
           # 评估逻辑清晰度
           pass

       async def score_data_driven(
           self,
           question: InterviewQuestion,
           answer: str,
           context: Dict[str, Any]
       ) -> DimensionScore:
           # 评估数据支撑
           pass

       async def score_technical_depth(
           self,
           question: InterviewQuestion,
           answer: str,
           context: Dict[str, Any]
       ) -> DimensionScore:
           # 评估技术深度
           pass

       async def score_product_thinking(
           self,
           question: InterviewQuestion,
           answer: str,
           context: Dict[str, Any]
       ) -> DimensionScore:
           # 评估产品思维
           pass
   ```

3. **设计评分标准库**
   ```python
   SCORING_CRITERIA = {
       "completeness": {
           "excellent": {
               "score_range": (9, 10),
               "description": "回答全面，覆盖了所有关键要点",
               "indicators": ["提到X个关键点", "涵盖问题的各个角度", "没有遗漏重要信息"]
           },
           "good": {
               "score_range": (7, 8),
               "description": "回答较为全面，覆盖了主要要点",
               "indicators": ["提到大部分关键点", "回答了问题的核心", "有小部分遗漏"]
           },
           # ... 更多评分标准
       },
       "clarity": {
           "excellent": {
               "score_range": (9, 10),
               "description": "表达非常清晰，逻辑性强",
               "indicators": ["使用STAR结构", "逻辑清晰", "层次分明"]
           },
           # ... 更多评分标准
       }
       # ... 其他维度的评分标准
   }
   ```

4. **实现综合评分计算**
   ```python
   def calculate_overall_score(dimension_scores: Dict[str, float]) -> float:
       """
       综合评分算法：
       - 完整性：25%
       - 清晰度：25%
       - 数据支撑：20%
       - 技术深度：15%
       - 产品思维：15%
       """
       weights = {
           "completeness": 0.25,
           "clarity": 0.25,
           "data_driven": 0.20,
           "technical_depth": 0.15,
           "product_thinking": 0.15
       }

       overall_score = sum(
           dimension_scores[dim] * weights[dim]
           for dim in dimension_scores
       )

       return round(overall_score, 1)
   ```

#### ✅ 验收标准
- [ ] 5个维度的评分算法完整实现
- [ ] 评分标准详细且可执行
- [ ] 综合评分计算逻辑合理
- [ ] 评分结果有详细的理由说明
- [ ] 支持不同问题类型的评分

#### 📦 交付物
- `backend/models/evaluation.py` - 评分数据模型
- `backend/agents/scorer/dimension_scorer.py` - 维度评分器
- `backend/criteria/scoring_criteria.py` - 评分标准库
- `backend/tests/test_dimension_scoring.py` - 维度评分测试

---

### Task C-2: 质量分析算法
> **预估工时：** 2小时 | **优先级：** P0 | **依赖：** Task C-1

#### 📝 任务描述
实现回答质量分析算法，能够自动识别回答中的亮点和不足之处。

#### 🎯 具体工作项
1. **实现亮点识别算法**
   ```python
   class StrengthDetector:
       def __init__(self):
           self.strength_patterns = self._load_strength_patterns()
           self.positive_indicators = self._load_positive_indicators()

       async def detect_strengths(
           self,
           answer: str,
           question_type: QuestionType,
           dimension_scores: Dict[str, DimensionScore]
       ) -> List[str]:
           strengths = []

           # 基于高维度的亮点识别
           high_dimensions = [
               dim for dim, score in dimension_scores.items()
               if score.score >= 8.0
           ]

           # 基于内容的亮点识别
           content_strengths = await self._analyze_content_strengths(answer)

           # 基于结构的亮点识别
           structure_strengths = await self._analyze_structure_strengths(answer)

           strengths.extend(high_dimensions)
           strengths.extend(content_strengths)
           strengths.extend(structure_strengths)

           return self._deduplicate_and_rank(strengths)[:3]  # 最多返回3个
   ```

2. **实现不足识别算法**
   ```python
   class WeaknessDetector:
       def __init__(self):
           self.weakness_patterns = self._load_weakness_patterns()
           self.improvement_indicators = self._load_improvement_indicators()

       async def detect_weaknesses(
           self,
           answer: str,
           question_type: QuestionType,
           dimension_scores: Dict[str, DimensionScore]
       ) -> List[str]:
           weaknesses = []

           # 基于低维度的不足识别
           low_dimensions = [
               dim for dim, score in dimension_scores.items()
               if score.score < 6.0
           ]

           # 基于内容的不足识别
           content_weaknesses = await self._analyze_content_weaknesses(answer)

           # 基于结构的不足识别
           structure_weaknesses = await self._analyze_structure_weaknesses(answer)

           weaknesses.extend(low_dimensions)
           weaknesses.extend(content_weaknesses)
           weaknesses.extend(structure_weaknesses)

           return self._deduplicate_and_rank(weaknesses)[:3]  # 最多返回3个
   ```

3. **设计模式和指标库**
   ```python
   STRENGTH_PATTERNS = {
       "star_structure": {
           "pattern": r"(情境|任务|行动|结果)",
           "description": "使用了STAR结构回答问题"
       },
       "quantified_results": {
           "pattern": r"\d+%|\d+倍|\d+个",
           "description": "提供了量化的结果数据"
       },
       "technical_depth": {
           "keywords": ["架构", "算法", "原理", "实现", "优化"],
           "description": "展现了技术深度思考"
       },
       "user_centric": {
           "keywords": ["用户", "体验", "需求", "痛点", "反馈"],
           "description": "体现了用户中心思维"
       }
   }

   WEAKNESS_PATTERNS = {
       "vague_response": {
           "indicators": ["可能", "大概", "好像", "似乎"],
           "description": "回答过于模糊，缺乏具体性"
       },
       "lack_structure": {
           "indicators": ["然后", "还有", "另外", "而且"],
           "description": "回答缺乏清晰的结构"
       },
       "no_data_support": {
           "description": "缺乏数据或事实支撑"
       },
       "technical_superficial": {
           "indicators": ["很简单", "很容易", "不复杂"],
           "description": "技术理解较为表面"
       }
   }
   ```

4. **实现质量分析引擎**
   ```python
   class QualityAnalyzer:
       def __init__(self):
           self.strength_detector = StrengthDetector()
           self.weakness_detector = WeaknessDetector()

       async def analyze_quality(
           self,
           question: InterviewQuestion,
           answer: str,
           dimension_scores: Dict[str, DimensionScore]
       ) -> QualityAnalysis:
           # 识别亮点
           strengths = await self.strength_detector.detect_strengths(
               answer, question.category, dimension_scores
           )

           # 识别不足
           weaknesses = await self.weakness_detector.detect_weaknesses(
               answer, question.category, dimension_scores
           )

           # 生成质量等级
           quality_level = self._calculate_quality_level(dimension_scores)

           return QualityAnalysis(
               strengths=strengths,
               weaknesses=weaknesses,
               quality_level=quality_level,
               analysis_summary=self._generate_summary(strengths, weaknesses)
           )
   ```

#### ✅ 验收标准
- [ ] 能准确识别回答中的亮点（准确率 > 80%）
- [ ] 能准确识别回答中的不足（准确率 > 80%）
- [ ] 分析结果具体且可执行
- [ ] 支持不同问题类型的质量分析
- [ ] 避免重复和矛盾的分析结果

#### 📦 交付物
- `backend/agents/scorer/quality_analyzer.py` - 质量分析器
- `backend/patterns/strength_patterns.py` - 亮点模式库
- `backend/patterns/weakness_patterns.py` - 不足模式库
- `backend/tests/test_quality_analysis.py` - 质量分析测试

---

### Task C-3: 反馈生成算法
> **预估工时：** 2小时 | **优先级：** P1 | **依赖：** Task C-2

#### 📝 任务描述
实现个性化反馈生成算法，提供具体、可执行的改进建议。

#### 🎯 具体工作项
1. **实现反馈模板系统**
   ```python
   class FeedbackTemplate:
       def __init__(self):
           self.templates = self._load_feedback_templates()

       def generate_feedback(
           self,
           dimension_scores: Dict[str, DimensionScore],
           strengths: List[str],
           weaknesses: List[str],
           question_type: QuestionType
       ) -> str:
           # 根据评分结果生成个性化反馈
           pass

       def _generate_strength_feedback(self, strengths: List[str]) -> str:
           # 生成亮点反馈
           pass

       def _generate_improvement_feedback(self, weaknesses: List[str]) -> str:
           # 生成改进建议反馈
           pass
   ```

2. **设计反馈模板库**
   ```python
   FEEDBACK_TEMPLATES = {
       "strength": {
           "completeness": [
               "你在这道题的回答非常全面，覆盖了{key_points}等关键要点。",
               "你对问题的理解很深入，从{aspects}多个角度进行了分析。"
           ],
           "clarity": [
               "你的回答结构很清晰，使用了STAR方法，让听众很容易理解。",
               "你的表达逻辑性强，层次分明，很好地组织了思路。"
           ],
           "data_driven": [
               "你提供了具体的数据支撑（{data_points}），这让你的回答更有说服力。",
               "用数据说话是产品经理的重要能力，你在这方面做得很好。"
           ]
           # ... 更多模板
       },
       "improvement": {
           "completeness": [
               "建议你可以从{missing_aspects}等角度进一步补充，让回答更全面。",
               "可以考虑提到{key_points}，这样会更好地展示你的思考深度。"
           ],
           "clarity": [
               "建议使用STAR结构来组织你的回答：Situation, Task, Action, Result。",
               "可以尝试用'首先...其次...最后...'的结构来让表达更清晰。"
           ],
           "data_driven": [
               "如果可能的话，可以提供一些具体的数据来支撑你的观点，比如'提升了X%'。",
               "建议量化你的成果，这样会让你的贡献更加具体和可衡量。"
           ]
           # ... 更多模板
       }
   }
   ```

3. **实现个性化建议生成**
   ```python
   class PersonalizedAdvisor:
       def __init__(self):
           self.improvement_strategies = self._load_improvement_strategies()
           self.learning_resources = self._load_learning_resources()

       async def generate_improvement_suggestions(
           self,
           dimension_scores: Dict[str, DimensionScore],
           weaknesses: List[str],
           user_context: Dict[str, Any]
       ) -> List[str]:
           suggestions = []

           # 基于低分维度生成针对性建议
           for dim, score in dimension_scores.items():
               if score.score < 6.0:
                   suggestion = await self._generate_dimension_suggestion(dim, score, user_context)
                   suggestions.append(suggestion)

           # 基于历史表现生成建议
           historical_suggestions = await self._analyze_historical_performance(user_context)
           suggestions.extend(historical_suggestions)

           # 去重和排序
           return self._deduplicate_and_prioritize(suggestions)[:5]  # 最多5个建议

       async def _generate_dimension_suggestion(
           self,
           dimension: str,
           score: DimensionScore,
           user_context: Dict[str, Any]
       ) -> str:
           # 针对特定维度的改进建议
           pass
   ```

4. **实现反馈质量优化**
   - **避免负面情绪**：用建设性语言表达改进建议
   - **提供具体方法**：给出明确的改进方法和步骤
   - **结合学习资源**：推荐相关的学习材料
   - **鼓励性结尾**：以积极的语言结束反馈

#### ✅ 验收标准
- [ ] 反馈内容具体且可执行
- [ ] 语言友好且具有建设性
- [ ] 建议针对性强，符合用户实际情况
- [ ] 提供多种改进方案供选择
- [ ] 反馈生成速度快（< 2秒）

#### 📦 交付物
- `backend/agents/scorer/feedback_generator.py` - 反馈生成器
- `backend/templates/feedback_templates.py` - 反馈模板库
- `backend/agents/scorer/personalized_advisor.py` - 个性化建议器
- `backend/tests/test_feedback_generation.py` - 反馈生成测试

---

### Task C-4: 评分一致性验证
> **预估工时：** 2小时 | **优先级：** P1 | **依赖：** Task C-3

#### 📝 任务描述
实现评分一致性验证机制，确保评分标准的稳定性和可复现性。

#### 🎯 具体工作项
1. **实现评分校准系统**
   ```python
   class ScoringCalibrator:
       def __init__(self):
           self.calibration_dataset = self._load_calibration_dataset()
           self.benchmark_scores = self._load_benchmark_scores()

       async def calibrate_scorer(
           self,
           scorer_responses: List[EvaluationResult]
       ) -> CalibrationReport:
           # 使用标准数据集校准评分器
           pass

       def calculate_consistency_score(
           self,
           predicted_scores: List[float],
           benchmark_scores: List[float]
       ) -> float:
           # 计算评分一致性分数
           pass
   ```

2. **创建标准测试数据集**
   ```python
   CALIBRATION_DATASET = [
       {
           "question": "请介绍一个你负责的AI产品项目",
           "sample_answers": [
               {
                   "answer": "我曾经负责一个智能推荐系统的开发...",
                   "benchmark_scores": {
                       "completeness": 8.5,
                       "clarity": 9.0,
                       "data_driven": 7.5,
                       "technical_depth": 8.0,
                       "product_thinking": 8.5
                   }
               }
               # ... 更多样本回答
           ]
       }
       # ... 更多测试用例
   ]
   ```

3. **实现评分一致性监控**
   ```python
   class ConsistencyMonitor:
       def __init__(self):
           self.consistency_threshold = 0.8
           self.monitoring_window = 100  # 最近100次评分

       async def monitor_consistency(
           self,
           new_evaluation: EvaluationResult,
           recent_evaluations: List[EvaluationResult]
       ) -> ConsistencyReport:
           # 监控评分一致性
           pass

       def detect_score_drift(
           self,
           current_scores: Dict[str, float],
           historical_averages: Dict[str, float]
       ) -> List[str]:
           # 检测评分漂移
           pass
   ```

4. **实现评分质量评估**
   ```python
   class ScoringQualityAssessment:
       def __init__(self):
           self.quality_metrics = [
               "consistency",
               "fairness",
               "discriminability",
               "reliability"
           ]

       async def assess_scoring_quality(
           self,
           evaluation_batch: List[EvaluationResult]
       ) -> QualityAssessmentReport:
           # 评估评分质量
           pass

       def calculate_inter_rater_reliability(
           self,
           multiple_ratings: List[List[float]]
       ) -> float:
           # 计算评分者间信度
           pass
   ```

#### ✅ 验收标准
- [ ] 评分一致性 > 85%
- [ ] 评分结果稳定可复现
- [ ] 能及时发现评分漂移
- [ ] 有完整的校准和监控机制
- [ ] 评分质量可量化和追踪

#### 📦 交付物
- `backend/agents/scorer/calibration_system.py` - 评分校准系统
- `backend/data/calibration_dataset.py` - 标准测试数据集
- `backend/agents/scorer/consistency_monitor.py` - 一致性监控
- `backend/tests/test_scoring_consistency.py` - 一致性验证测试

---

## 🔄 任务依赖关系

```mermaid
graph TD
    A[InterviewerAgent完成] --> B[Task C-1: 评分算法]
    B --> C[Task C-2: 质量分析]
    C --> D[Task C-3: 反馈生成]
    D --> E[Task C-4: 一致性验证]

    B --> F[维度评分API]
    C --> G[质量分析API]
    D --> H[反馈API]
    E --> I[质量监控面板]
```

## 🎯 整体验收标准

### 功能验收
- [ ] 5个维度评分准确合理
- [ ] 质量分析深入且具体
- [ ] 反馈生成个性化和可执行
- [ ] 评分一致性稳定可靠
- [ ] 支持批量评分和统计

### 技术验收
- [ ] 单次评分响应时间 < 3秒
- [ ] 评分一致性 > 85%
- [ ] 支持并发评分 > 20次/秒
- [ ] 代码测试覆盖率 > 90%
- [ ] 异常处理完善

### 用户体验验收
- [ ] 评分结果容易理解
- [ ] 改进建议具体可行
- [ ] 反馈语言友好积极
- [ ] 评分过程透明
- [ ] 支持评分历史查看

## 🚀 风险和应对

### 主要风险
1. **评分主观性** - 评分标准可能过于主观
2. **一致性问题** - 不同时间评分可能不一致
3. **反馈质量** - 自动生成的反馈可能不够个性化

### 应对策略
1. **标准化评分** - 建立详细的评分标准和校准机制
2. **持续监控** - 实施一致性监控和定期校准
3. **人工审核** - 重要反馈建议人工审核和优化

---

**📋 文档版本：** v1.0
**👤 负责人：** Claude Code
**📅 预计完成：** Day 4-5
**🎯 状态：** Ready for Development