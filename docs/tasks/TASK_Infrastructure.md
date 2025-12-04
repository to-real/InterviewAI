# 基础设施任务补充文档
> **任务类型：** Infrastructure Setup
> **预估总工时：** 7小时
> **任务数量：** 7个原子任务

---

## 🎯 任务概述

### 新增基础设施任务
根据项目评估，补充4个关键基础设施任务，确保项目稳定性和可维护性。

### 任务优先级
- **P0**：I-1, I-4, I-5 (必须最先完成)
- **P1**：I-6, I-7 (在Agent开发过程中完成)

---

## 📋 详细任务清单

### Task I-4: 配置管理系统
> **预估工时：** 1小时 | **优先级：** P0 | **依赖：** Task I-1

#### 📝 任务描述
实现统一的配置管理系统，支持环境变量、配置文件和配置热更新。

#### 🎯 具体工作项
1. **创建配置管理模块**
   ```python
   # backend/config/settings.py
   from pydantic import BaseSettings
   from typing import Optional

   class Settings(BaseSettings):
       # API配置
       anthropic_api_key: str
       metagpt_model_type: str = "anthropic"
       metagpt_model_name: str = "claude-sonnet-4"

       # 服务配置
       api_host: str = "0.0.0.0"
       api_port: int = 8000
       cors_origins: str = "http://localhost:3000"

       # 开发配置
       debug: bool = True
       log_level: str = "INFO"

       class Config:
           env_file = ".env"
           case_sensitive = False

   # 全局配置实例
   settings = Settings()
   ```

2. **实现配置验证**
   ```python
   def validate_config():
       """验证必需的配置项"""
       required_settings = ["anthropic_api_key"]
       missing = [s for s in required_settings if not getattr(settings, s)]

       if missing:
           raise ValueError(f"Missing required settings: {missing}")
   ```

3. **创建环境配置文件**
   ```bash
   # .env.example
   ANTHROPIC_API_KEY=your_api_key_here
   METAGPT_MODEL_TYPE=anthropic
   METAGPT_MODEL_NAME=claude-sonnet-4
   API_HOST=0.0.0.0
   API_PORT=8000
   DEBUG=True
   LOG_LEVEL=INFO
   ```

#### ✅ 验收标准
- [ ] 配置管理系统正常工作
- [ ] 环境变量正确加载
- [ ] 配置验证功能正常
- [ ] 支持不同环境配置

#### 📦 交付物
- `backend/config/settings.py` - 配置管理模块
- `.env.example` - 环境变量模板
- `backend/tests/test_config.py` - 配置测试

---

### Task I-5: 日志系统搭建
> **预估工时：** 1小时 | **优先级：** P0 | **依赖：** Task I-4

#### 📝 任务描述
实现结构化的日志系统，支持不同级别的日志输出和文件存储。

#### 🎯 具体工作项
1. **配置Python日志系统**
   ```python
   # backend/utils/logger.py
   import logging
   import sys
   from pathlib import Path

   def setup_logger(name: str, level: str = "INFO") -> logging.Logger:
       logger = logging.getLogger(name)
       logger.setLevel(getattr(logging, level.upper()))

       # 控制台输出
       console_handler = logging.StreamHandler(sys.stdout)
       console_formatter = logging.Formatter(
           '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
       )
       console_handler.setFormatter(console_formatter)
       logger.addHandler(console_handler)

       # 文件输出
       log_dir = Path("logs")
       log_dir.mkdir(exist_ok=True)

       file_handler = logging.FileHandler(log_dir / f"{name}.log")
       file_formatter = logging.Formatter(
           '%(asctime)s - %(name)s - %(levelname)s - %(funcName)s:%(lineno)d - %(message)s'
       )
       file_handler.setFormatter(file_formatter)
       logger.addHandler(file_handler)

       return logger
   ```

2. **创建Agent专用日志**
   ```python
   # 为每个Agent创建专用logger
   resume_analyzer_logger = setup_logger("resume_analyzer")
   interviewer_logger = setup_logger("interviewer")
   scorer_logger = setup_logger("scorer")
   advisor_logger = setup_logger("advisor")
   ```

3. **实现性能日志**
   ```python
   import time
   from functools import wraps

   def log_performance(func):
       @wraps(func)
       async def wrapper(*args, **kwargs):
           start_time = time.time()
           try:
               result = await func(*args, **kwargs)
               duration = time.time() - start_time
               logger.info(f"{func.__name__} completed in {duration:.2f}s")
               return result
           except Exception as e:
               duration = time.time() - start_time
               logger.error(f"{func.__name__} failed after {duration:.2f}s: {e}")
               raise
       return wrapper
   ```

#### ✅ 验收标准
- [ ] 日志系统正常输出
- [ ] 支持不同日志级别
- [ ] 日志文件正确保存
- [ ] 性能监控日志正常

#### 📦 交付物
- `backend/utils/logger.py` - 日志工具模块
- `backend/logs/` - 日志文件目录
- `backend/tests/test_logger.py` - 日志测试

---

### Task I-6: 成本追踪机制
> **预估工时：** 0.5小时 | **优先级：** P1 | **依赖：** Task I-5

#### 📝 任务描述
实现API调用成本追踪，监控Claude API的使用量和费用。

#### 🎯 具体工作项
1. **创建成本追踪器**
   ```python
   # backend/utils/cost_tracker.py
   import time
   from dataclasses import dataclass
   from typing import Dict, List

   @dataclass
   class APICall:
       timestamp: float
       agent: str
       action: str
       input_tokens: int
       output_tokens: int
       cost: float

   class CostTracker:
       def __init__(self):
           self.calls: List[APICall] = []
           self.daily_limit = 10.0  # $10/day

       def record_call(self, agent: str, action: str, input_tokens: int, output_tokens: int):
           # Claude Sonnet 4 pricing (approximate)
           input_cost = input_tokens * 0.003 / 1000  # $3 per 1M input tokens
           output_cost = output_tokens * 0.015 / 1000  # $15 per 1M output tokens
           total_cost = input_cost + output_cost

           call = APICall(
               timestamp=time.time(),
               agent=agent,
               action=action,
               input_tokens=input_tokens,
               output_tokens=output_tokens,
               cost=total_cost
           )

           self.calls.append(call)

           # 检查是否超限
           daily_cost = self.get_daily_cost()
           if daily_cost > self.daily_limit:
               logger.warning(f"Daily cost limit exceeded: ${daily_cost:.2f}")

           return call

       def get_daily_cost(self) -> float:
           today = time.time() // (24 * 3600) * (24 * 3600)
           return sum(call.cost for call in self.calls if call.timestamp >= today)

       def get_total_cost(self) -> float:
           return sum(call.cost for call in self.calls)

       def get_summary(self) -> Dict:
           return {
               "total_cost": self.get_total_cost(),
               "daily_cost": self.get_daily_cost(),
               "total_calls": len(self.calls),
               "agent_costs": self._get_agent_costs()
           }

   # 全局成本追踪器
   cost_tracker = CostTracker()
   ```

2. **集成到Agent调用中**
   ```python
   # 在Agent的LLM调用中添加成本追踪
   async def call_llm(self, prompt: str) -> str:
       # 记录输入tokens
       input_tokens = len(prompt.split())  # 简化计算

       response = await self.llm_client.acomplete(prompt)

       # 记录输出tokens和成本
       output_tokens = len(response.split())  # 简化计算
       cost_tracker.record_call(
           agent=self.__class__.__name__,
           action="llm_call",
           input_tokens=input_tokens,
           output_tokens=output_tokens
       )

       return response
   ```

#### ✅ 验收标准
- [ ] 成本追踪正常工作
- [ ] 能正确计算API调用费用
- [ ] 成本超限时有警告
- [ ] 提供成本统计报告

#### 📦 交付物
- `backend/utils/cost_tracker.py` - 成本追踪模块
- `backend/tests/test_cost_tracker.py` - 成本追踪测试

---

### Task I-7: 错误处理框架
> **预估工时：** 1小时 | **优先级：** P1 | **依赖：** Task I-5

#### 📝 任务描述
实现统一的错误处理框架，提供优雅的异常处理和用户友好的错误信息。

#### 🎯 具体工作项
1. **定义异常类型**
   ```python
   # backend/exceptions/custom_exceptions.py
   class InterviewAIException(Exception):
       """基础异常类"""
       def __init__(self, message: str, error_code: str = None):
           self.message = message
           self.error_code = error_code
           super().__init__(message)

   class ResumeParsingError(InterviewAIException):
       """简历解析异常"""
       pass

   class LLMServiceError(InterviewAIException):
       """LLM服务异常"""
       pass

   class InterviewStateError(InterviewAIException):
       """面试状态异常"""
       pass

   class ScoringError(InterviewAIException):
       """评分异常"""
       pass
   ```

2. **实现错误处理装饰器**
   ```python
   # backend/utils/error_handler.py
   import logging
   from functools import wraps
   from typing import Any, Callable

   logger = logging.getLogger(__name__)

   def handle_exceptions(error_mapping: dict = None):
       """异常处理装饰器"""
       def decorator(func: Callable) -> Callable:
           @wraps(func)
           async def wrapper(*args, **kwargs) -> Any:
               try:
                   return await func(*args, **kwargs)
               except Exception as e:
                   # 记录异常
                   logger.error(f"Exception in {func.__name__}: {e}", exc_info=True)

                   # 根据异常类型返回友好的错误信息
                   if error_mapping and type(e) in error_mapping:
                       raise error_mapping[type(e)](str(e))
                   else:
                       raise InterviewAIException(
                           f"An unexpected error occurred: {str(e)}",
                           error_code="INTERNAL_ERROR"
                       )
           return wrapper
       return decorator

   # 常用异常映射
   COMMON_ERROR_MAPPING = {
       ValueError: InterviewAIException,
       KeyError: InterviewAIException,
       ConnectionError: LLMServiceError,
       TimeoutError: LLMServiceError,
   }
   ```

3. **实现重试机制**
   ```python
   import asyncio
   from typing import Callable, Type

   async def retry_on_failure(
       func: Callable,
       max_retries: int = 3,
       delay: float = 1.0,
       backoff: float = 2.0,
       exceptions: tuple = (Exception,)
   ):
       """重试机制"""
       for attempt in range(max_retries + 1):
           try:
               return await func()
           except exceptions as e:
               if attempt == max_retries:
                   logger.error(f"Failed after {max_retries} retries: {e}")
                   raise

               wait_time = delay * (backoff ** attempt)
               logger.warning(f"Attempt {attempt + 1} failed, retrying in {wait_time}s: {e}")
               await asyncio.sleep(wait_time)
   ```

#### ✅ 验收标准
- [ ] 异常处理机制正常工作
- [ ] 错误信息友好且有用
- [ ] 重试机制有效
- [ ] 日志记录完整

#### 📦 交付物
- `backend/exceptions/custom_exceptions.py` - 自定义异常类
- `backend/utils/error_handler.py` - 错误处理工具
- `backend/tests/test_error_handling.py` - 错误处理测试

---

## 🔄 任务执行顺序

```mermaid
graph TD
    A[I-1: 后端环境配置] --> B[I-4: 配置管理]
    B --> C[I-5: 日志系统]
    C --> D[数据模型定义]
    D --> E[Agent开发开始]

    E --> F[I-6: 成本追踪]
    E --> G[I-7: 错误处理]

    style A fill:#e1f5fe
    style B fill:#e8f5e8
    style C fill:#e8f5e8
    style D fill:#f3e5f5
    style E fill:#fff3e0
    style F fill:#fce4ec
    style G fill:#fce4ec
```

## 🎯 验收标准

### 整体验收
- [ ] 所有基础设施模块正常工作
- [ ] 配置管理稳定可靠
- [ ] 日志系统记录完整
- [ ] 成本追踪数据准确
- [ ] 错误处理优雅友好
- [ ] 代码质量符合标准

### 集成验收
- [ ] 与Agent开发无缝集成
- [ ] 不影响核心功能性能
- [ ] 支持开发和生产环境
- [ ] 易于维护和扩展

---

**📋 文档版本：** v1.0
**👤 负责人：** Claude Code
**📅 预计完成：** Day 1
**🎯 状态：** Ready for Development