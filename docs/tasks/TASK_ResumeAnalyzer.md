# ResumeAnalyzerAgent 任务拆分文档
> **Agent名称：** Alice - 简历分析师
> **Agent类型：** MetaGPT智能体
> **预估总工时：** 8小时
> **任务数量：** 4个原子任务

---

## 🎯 Agent概述

### 角色定义
Alice是一位资深的简历分析师和面试专家，专门负责深度分析候选人的简历，识别核心优势和潜在追问点。

### 核心职责
1. **简历信息提取** - 提取结构化的基本信息
2. **项目经历分析** - 深度分析每个项目的技术含量和影响力
3. **竞争力评估** - 识别优势和薄弱环节
4. **面试要点生成** - 为后续面试提供重点关注领域

### 输入输出规范
- **输入：** 简历文本（Markdown或纯文本格式）
- **输出：** 结构化的ResumeAnalysis对象

---

## 📋 任务拆分详情

### Task A-1: 基础Agent框架搭建
> **预估工时：** 2小时 | **优先级：** P0 | **依赖：** 无

#### 📝 任务描述
创建ResumeAnalyzerAgent的基础框架，包括MetaGPT Agent继承、基础配置和核心方法定义。

#### 🎯 具体工作项
1. **创建Agent类结构**
   ```python
   from metagpt.actions.action import Action
   from metagpt.roles.role import Role
   from metagpt.schema.message import Message

   class ResumeAnalyzer(Role):
       def __init__(self):
           super().__init__()
           self.set_actions([AnalyzeResume])
           self._watch({UserRequirement})
   ```

2. **实现基础Action类**
   ```python
   class AnalyzeResume(Action):
       def __init__(self):
           super().__init__()
           self.name = "AnalyzeResume"

       async def run(self, resume_text: str) -> ResumeAnalysis:
           pass  # 待实现
   ```

3. **配置Prompt模板**
   - 设计PRP五层上下文Prompt
   - 包含角色定义、业务逻辑、输出格式等
   - 确保Prompt结构化和可维护

4. **基础错误处理**
   - 输入验证
   - 异常捕获
   - 日志记录

#### ✅ 验收标准
- [ ] Agent类能正确继承MetaGPT的Role
- [ ] 基础Action类结构完整
- [ ] Prompt模板包含完整的PRP五层结构
- [ ] 代码通过语法检查和类型注解
- [ ] 有对应的单元测试框架

#### 📦 交付物
- `backend/agents/resume_analyzer.py` - Agent基础框架
- `backend/tests/test_resume_analyzer.py` - 单元测试
- `docs/design/prompts/ResumeAnalyzer.md` - Prompt设计文档

---

### Task A-2: 简历信息提取算法
> **预估工时：** 2小时 | **优先级：** P0 | **依赖：** Task A-1

#### 📝 任务描述
实现简历文本的结构化信息提取算法，能够准确识别简历中的关键信息。

#### 🎯 具体工作项
1. **定义数据模型**
   ```python
   class BasicInfo(BaseModel):
       name: str
       email: str
       phone: Optional[str]
       education: List[Dict[str, str]]
       skills: List[str]
       total_experience: Optional[str]

   class ProjectExperience(BaseModel):
       project_name: str
       duration: str
       role: str
       description: str
       technologies: List[str]
       achievements: List[str]
       quantifiable_metrics: List[str]

   class ResumeAnalysis(BaseModel):
       basic_info: BasicInfo
       experiences: List[ProjectExperience]
       strengths: List[str]
       weak_points: List[str]
       overall_assessment: str
   ```

2. **实现信息提取算法**
   - **基础信息提取**：使用正则表达式和关键词匹配
   - **项目经历解析**：基于时间和项目名称的模式识别
   - **技能关键词提取**：构建技能词典和匹配规则
   - **量化数据识别**：识别数字、百分比、时间等

3. **优化提取准确性**
   - 处理多种简历格式
   - 处理缩写和同义词
   - 去重和信息合并
   - 数据清洗和标准化

#### ✅ 验收标准
- [ ] 能正确提取90%以上的基础信息
- [ ] 项目经历解析准确率 > 85%
- [ ] 技能关键词提取准确率 > 80%
- [ ] 量化数据识别准确率 > 75%
- [ ] 有完整的边界条件测试用例

#### 📦 交付物
- `backend/models/resume.py` - 数据模型定义
- `backend/agents/resume_analyzer.py` - 信息提取算法
- `backend/tests/test_resume_extraction.py` - 提取算法测试
- `test_data/sample_resumes/` - 测试简历样本

---

### Task A-3: 分析算法实现
> **预估工时：** 2小时 | **优先级：** P0 | **依赖：** Task A-2

#### 📝 任务描述
实现简历的深度分析算法，识别候选人的核心优势和潜在薄弱环节。

#### 🎯 具体工作项
1. **优势识别算法**
   ```python
   def identify_strengths(analysis: ResumeAnalysis) -> List[str]:
       strengths = []

       # 技术深度评估
       if len(analysis.basic_info.skills) > 5:
           strengths.append("技术栈丰富，覆盖面广")

       # 项目复杂度评估
       for exp in analysis.experiences:
           if len(exp.quantifiable_metrics) > 2:
               strengths.append("善于用数据量化工作成果")

       # 职业发展轨迹
       if has_career_progression(analysis.experiences):
           strengths.append("职业发展轨迹清晰，持续成长")

       return strengths
   ```

2. **薄弱点识别算法**
   ```python
   def identify_weak_points(analysis: ResumeAnalysis) -> List[str]:
       weak_points = []

       # 经验连贯性检查
       if has_gaps_in_experience(analysis.experiences):
           weak_points.append("工作经验存在空档期")

       # 技术深度检查
       if not has_deep_tech_skills(analysis):
           weak_points.append("技术深度可能不足")

       # 量化成果检查
       if lacks_quantifiable_achievements(analysis.experiences):
           weak_points.append("缺乏量化成果展示")

       return weak_points
   ```

3. **整体评估算法**
   - 综合评分计算
   - 竞争力等级评估
   - 面试潜力预测
   - 改进建议优先级排序

#### ✅ 验收标准
- [ ] 优势识别符合常理，有说服力
- [ ] 薄弱点识别准确，有针对性
- [ ] 整体评估逻辑合理
- [ ] 分析结果可复现
- [ ] 有多种简历类型的测试用例

#### 📦 交付物
- `backend/agents/resume_analyzer.py` - 分析算法实现
- `backend/tests/test_resume_analysis.py` - 分析算法测试
- `docs/algorithms/resume_analysis.md` - 算法说明文档

---

### Task A-4: 单元测试和优化
> **预估工时：** 2小时 | **优先级：** P0 | **依赖：** Task A-3

#### 📝 任务描述
编写完整的单元测试套件，并基于测试结果优化算法性能和准确性。

#### 🎯 具体工作项
1. **编写全面测试用例**
   ```python
   class TestResumeAnalyzer:
       def test_extract_basic_info(self):
           # 测试基础信息提取
           pass

       def test_parse_project_experiences(self):
           # 测试项目经历解析
           pass

       def test_identify_strengths(self):
           # 测试优势识别
           pass

       def test_identify_weak_points(self):
           # 测试薄弱点识别
           pass

       def test_edge_cases(self):
           # 测试边界情况
           pass
   ```

2. **准备测试数据集**
   - 创建10+份不同类型的简历样本
   - 包含不同行业、经验级别的简历
   - 包含各种格式的简历（PDF、Word、Markdown）
   - 手工标注标准结果作为对比基准

3. **性能优化**
   - 算法复杂度优化
   - 内存使用优化
   - 响应时间优化（目标 < 2秒）
   - 错误处理完善

4. **准确性调优**
   - 基于测试结果调整算法参数
   - 优化关键词匹配规则
   - 改进语义理解能力
   - 提升边界情况处理

#### ✅ 验收标准
- [ ] 单元测试覆盖率 > 90%
- [ ] 所有测试用例通过
- [ ] 分析准确率 > 85%
- [ ] 响应时间 < 2秒
- [ ] 内存使用合理
- [ ] 错误处理完善

#### 📦 交付物
- `backend/tests/test_resume_analyzer_complete.py` - 完整测试套件
- `test_data/resume_dataset/` - 测试数据集
- `test_data/expected_results/` - 期望结果基准
- `backend/performance_tests/resume_analyzer_benchmark.py` - 性能测试
- `docs/performance/resume_analysis_metrics.md` - 性能指标文档

---

## 🔄 任务依赖关系

```mermaid
graph TD
    A[Task A-1: 基础框架] --> B[Task A-2: 信息提取]
    B --> C[Task A-3: 分析算法]
    C --> D[Task A-4: 测试优化]

    B --> E[数据模型定义]
    C --> F[算法文档]
    D --> G[性能指标]
```

## 🎯 整体验收标准

### 功能验收
- [ ] 能正确解析不同格式的简历
- [ ] 信息提取准确率 > 85%
- [ ] 分析结果有实际参考价值
- [ ] 错误处理机制完善

### 技术验收
- [ ] 代码通过mypy类型检查
- [ ] 单元测试覆盖率 > 90%
- [ ] 响应时间 < 2秒
- [ ] 内存使用稳定

### 集成验收
- [ ] 与InterviewerAgent数据交互正常
- [ ] API接口符合设计规范
- [ ] 支持并发调用
- [ ] 日志记录完整

## 🚀 风险和应对

### 主要风险
1. **简历格式多样性** - 不同简历格式解析困难
2. **语义理解准确性** - 复杂项目描述理解可能有偏差
3. **性能瓶颈** - 大量文本处理可能较慢

### 应对策略
1. **格式适配** - 支持主流格式，提供格式转换工具
2. **语义优化** - 使用更智能的NLP技术
3. **性能优化** - 采用异步处理和缓存机制

---

**📋 文档版本：** v1.0
**👤 负责人：** Claude Code
**📅 预计完成：** Day 2
**🎯 状态：** Ready for Development