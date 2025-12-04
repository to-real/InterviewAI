# InterviewAI 生产环境优化方案

> **基于实际生产经验的必备优化**
> **包含：错误处理、成本追踪、配置管理**

---

## 🎯 优化目标

基于MetaGPT研究和生产环境经验，InterviewAI需要实现以下核心优化：

1. **错误处理和重试机制** - 处理LLM API不稳定
2. **成本追踪和预算控制** - 避免API费用超支
3. **配置管理和环境检查** - 确保系统稳定运行

---

## 🛠️ 实现方案

### 1. 错误处理和重试机制

#### 核心重试装饰器
```python
# utils/retry_handler.py
import asyncio
import logging
from functools import wraps
from typing import Callable, TypeVar, Union
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type

logger = logging.getLogger(__name__)

T = TypeVar('T')

def llm_retry(
    max_attempts: int = 3,
    wait_min: float = 1.0,
    wait_max: float = 60.0,
    retryable_exceptions: tuple = (Exception,)
):
    """LLM调用的重试装饰器"""

    def decorator(func: Callable[..., T]) -> Callable[..., T]:
        @wraps(func)
        async def wrapper(*args, **kwargs) -> T:
            @retry(
                stop=stop_after_attempt(max_attempts),
                wait=wait_exponential(multiplier=1, min=wait_min, max=wait_max),
                retry=retry_if_exception_type(retryable_exceptions),
                before_sleep=lambda retry_state: logger.warning(
                    f"LLM调用失败，第{retry_state.attempt_number}次重试..."
                ),
                reraise=True
            )
            async def retry_func():
                return await func(*args, **kwargs)

            return await retry_func()

        return wrapper
    return decorator

# 特定异常类型的重试
@llm_retry(
    max_attempts=3,
    retryable_exceptions=(
        # OpenAI异常
        "openai.RateLimitError",
        "openai.APITimeoutError",
        "openai.APIConnectionError",
        # Anthropic异常
        "anthropic.RateLimitError",
        "anthropic.APITimeoutError",
        "anthropic.APIConnectionError",
        # 通用异常
        "ConnectionError",
        "TimeoutError",
        "asyncio.TimeoutError"
    )
)
async def safe_llm_call(self, prompt: str):
    """安全的LLM调用"""
    try:
        return await self.llm.acomplete(prompt)
    except Exception as e:
        logger.error(f"LLM调用最终失败: {e}")
        raise InterviewAIError(f"LLM服务暂时不可用，请稍后重试: {str(e)}")

class InterviewAIError(Exception):
    """InterviewAI自定义异常"""
    pass
```

#### 优雅降级机制
```python
# utils/graceful_degradation.py
import logging
from typing import Optional, Dict, Any

logger = logging.getLogger(__name__)

class GracefulDegradation:
    """优雅降级处理器"""

    @staticmethod
    async def fallback_response(
        primary_func: Callable,
        fallback_func: Callable,
        error_context: str
    ) -> Dict[str, Any]:
        """主函数失败时使用备选方案"""
        try:
            return await primary_func()
        except Exception as e:
            logger.error(f"主要功能失败 ({error_context}): {e}")
            logger.info("启动备选方案...")

            try:
                result = await fallback_func()
                logger.info("备选方案执行成功")
                return result
            except Exception as fallback_error:
                logger.error(f"备选方案也失败了: {fallback_error}")
                return GracefulDegradation.emergency_response(error_context)

    @staticmethod
    def emergency_response(context: str) -> Dict[str, Any]:
        """紧急响应 - 当所有方案都失败时"""
        responses = {
            "resume_analysis": {
                "basic_info": {"status": "failed"},
                "experiences": [],
                "strengths": ["系统暂时无法分析，请稍后重试"],
                "weak_points": [],
                "overall_assessment": "分析服务暂时不可用"
            },
            "question_generation": {
                "question": "请介绍一下您最近参与的项目",
                "category": "project",
                "why_ask": "了解项目经验",
                "expected_points": ["项目背景", "个人贡献", "技术挑战"],
                "difficulty_level": 5
            },
            "answer_scoring": {
                "scores": {
                    "completeness": 5.0,
                    "clarity": 5.0,
                    "data_driven": 5.0,
                    "technical_depth": 5.0,
                    "product_thinking": 5.0
                },
                "overall_score": 5.0,
                "strengths": ["回答完整"],
                "weak_points": ["需要更多细节"],
                "feedback": "评分服务暂时不可用，请继续回答"
            },
            "career_advice": {
                "overall_performance": "表现良好",
                "strengths": ["积极参与"],
                "improvement_areas": [{
                    "area": "技术深度",
                    "suggestion": "建议深入学习相关技术"
                }],
                "next_steps": ["继续练习面试", "补充项目经验"]
            }
        }

        return responses.get(context, {"error": "服务暂时不可用，请稍后重试"})
```

### 2. 成本追踪和预算控制

#### 简单成本追踪器
```python
# utils/cost_tracker.py
import logging
import time
from typing import Dict, Optional
from dataclasses import dataclass, field
from enum import Enum

logger = logging.getLogger(__name__)

class LLMProvider(Enum):
    ANTHROPIC = "anthropic"
    OPENAI = "openai"
    ZHIPUAI = "zhipuai"
    QWEN = "qwen"
    DEEPSEEK = "deepseek"

@dataclass
class CallRecord:
    """单次调用记录"""
    provider: LLMProvider
    model: str
    input_tokens: int
    output_tokens: int
    cost: float
    timestamp: float
    session_id: Optional[str] = None
    action_type: Optional[str] = None

class CostTracker:
    """成本追踪器"""

    # 定价表 (每1M tokens的价格，美元)
    PRICING = {
        LLMProvider.ANTHROPIC: {
            "claude-sonnet-4-20250514": {"input": 3.0, "output": 15.0},
            "claude-3-5-sonnet-20241022": {"input": 3.0, "output": 15.0},
        },
        LLMProvider.OPENAI: {
            "gpt-4": {"input": 30.0, "output": 60.0},
            "gpt-3.5-turbo": {"input": 1.0, "output": 2.0},
        },
        LLMProvider.ZHIPUAI: {
            "glm-4": {"input": 2.5, "output": 12.5},
            "glm-3-turbo": {"input": 0.5, "output": 2.0},
        },
        LLMProvider.QWEN: {
            "qwen-plus": {"input": 0.8, "output": 2.0},
            "qwen-turbo": {"input": 0.3, "output": 0.6},
        },
        LLMProvider.DEEPSEEK: {
            "deepseek-chat": {"input": 0.14, "output": 0.28},
        }
    }

    def __init__(self, budget_limit: float = 5.0):
        self.budget_limit = budget_limit
        self.calls: list[CallRecord] = []
        self.total_cost = 0.0
        self.total_calls = 0

    def calculate_cost(
        self,
        provider: LLMProvider,
        model: str,
        input_tokens: int,
        output_tokens: int
    ) -> float:
        """计算单次调用成本"""
        try:
            pricing = self.PRICING[provider][model]
            cost = (input_tokens * pricing["input"] + output_tokens * pricing["output"]) / 1_000_000
            return round(cost, 6)
        except KeyError:
            logger.warning(f"未知模型定价: {provider}/{model}，使用默认价格")
            return (input_tokens * 3.0 + output_tokens * 15.0) / 1_000_000

    def log_call(
        self,
        provider: LLMProvider,
        model: str,
        input_tokens: int,
        output_tokens: int,
        session_id: Optional[str] = None,
        action_type: Optional[str] = None
    ) -> float:
        """记录一次调用"""
        cost = self.calculate_cost(provider, model, input_tokens, output_tokens)

        record = CallRecord(
            provider=provider,
            model=model,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            cost=cost,
            timestamp=time.time(),
            session_id=session_id,
            action_type=action_type
        )

        self.calls.append(record)
        self.total_cost += cost
        self.total_calls += 1

        logger.info(
            f"LLM调用记录: {provider.value}/{model} | "
            f"输入: {input_tokens}, 输出: {output_tokens} | "
            f"成本: ${cost:.6f} | 累计: ${self.total_cost:.6f}"
        )

        return cost

    def check_budget(self, additional_cost: float = 0.0) -> bool:
        """检查预算是否超限"""
        projected_total = self.total_cost + additional_cost
        if projected_total > self.budget_limit:
            logger.warning(
                f"预算即将超限! 当前: ${self.total_cost:.4f}, "
                f"预计: ${projected_total:.4f}, 限制: ${self.budget_limit:.4f}"
            )
            return False
        return True

    def get_usage_summary(self) -> Dict:
        """获取使用摘要"""
        return {
            "total_cost": round(self.total_cost, 4),
            "total_calls": self.total_calls,
            "budget_limit": self.budget_limit,
            "budget_remaining": round(self.budget_limit - self.total_cost, 4),
            "budget_usage_percent": round((self.total_cost / self.budget_limit) * 100, 1),
            "average_cost_per_call": round(self.total_cost / max(self.total_calls, 1), 4)
        }

    def get_session_usage(self, session_id: str) -> Dict:
        """获取特定会话的使用情况"""
        session_calls = [call for call in self.calls if call.session_id == session_id]
        if not session_calls:
            return {"error": "会话不存在"}

        session_cost = sum(call.cost for call in session_calls)
        session_tokens = sum(call.input_tokens + call.output_tokens for call in session_calls)

        return {
            "session_id": session_id,
            "call_count": len(session_calls),
            "total_cost": round(session_cost, 4),
            "total_tokens": session_tokens,
            "actions": {call.action_type: 1 for call in session_calls if call.action_type}
        }

# 全局成本追踪器实例
cost_tracker = CostTracker(budget_limit=5.0)
```

#### 装饰器集成成本追踪
```python
# utils/cost_aware_decorator.py
from functools import wraps
from typing import Callable, TypeVar
import logging

logger = logging.getLogger(__name__)

T = TypeVar('T')

def track_llm_cost(
    provider: str,
    model: str,
    action_type: Optional[str] = None
):
    """追踪LLM调用成本的装饰器"""
    def decorator(func: Callable[..., T]) -> Callable[..., T]:
        @wraps(func)
        async def wrapper(self, *args, **kwargs) -> T:
            # 获取session_id（如果存在）
            session_id = getattr(self, 'session_id', None) or kwargs.get('session_id')

            # 记录调用前的状态
            pre_cost = cost_tracker.total_cost

            try:
                result = await func(self, *args, **kwargs)

                # 尝试估算token使用量（这里简化处理）
                # 实际实现中应该从LLM响应中获取准确的token计数
                input_text = str(args[0]) if args else ""
                estimated_input = len(input_text.split()) * 1.3  # 粗略估算
                estimated_output = len(str(result)) * 0.7  # 粗略估算

                # 记录成本
                from utils.cost_tracker import LLMProvider
                provider_enum = LLMProvider(provider.lower())

                cost_tracker.log_call(
                    provider=provider_enum,
                    model=model,
                    input_tokens=int(estimated_input),
                    output_tokens=int(estimated_output),
                    session_id=session_id,
                    action_type=action_type or func.__name__
                )

                return result

            except Exception as e:
                logger.error(f"LLM调用失败，无法记录成本: {e}")
                raise

        return wrapper
    return decorator

# 使用示例
@track_llm_cost(provider="anthropic", model="claude-sonnet-4-20250514", action_type="resume_analysis")
async def analyze_resume(self, resume_text: str):
    # 检查预算
    if not cost_tracker.check_budget(0.01):  # 预估成本0.01美元
        raise BudgetExceededError("预算不足，无法继续分析")

    # 实际的LLM调用
    result = await self.llm.acomplete(f"分析简历: {resume_text}")
    return result

class BudgetExceededError(Exception):
    """预算超限异常"""
    pass
```

### 3. 配置管理和环境检查

#### 配置管理器
```python
# config/manager.py
import os
import yaml
import logging
from pathlib import Path
from typing import Dict, Any, Optional
from dataclasses import dataclass
from enum import Enum

logger = logging.getLogger(__name__)

class Environment(Enum):
    DEVELOPMENT = "development"
    TESTING = "testing"
    PRODUCTION = "production"

@dataclass
class LLMConfig:
    provider: str
    model: str
    api_key: str
    base_url: Optional[str] = None
    max_tokens: int = 4000
    temperature: float = 0.7
    timeout: int = 60

@dataclass
class DatabaseConfig:
    redis_url: str = "redis://localhost:6379/0"
    redis_password: Optional[str] = None
    redis_db: int = 0

@dataclass
class ServerConfig:
    host: str = "0.0.0.0"
    port: int = 8000
    debug: bool = False
    log_level: str = "INFO"
    cors_origins: list[str] = None

@dataclass
class InterviewConfig:
    max_rounds: int = 10
    session_timeout: int = 3600  # 1小时
    max_concurrent_sessions: int = 100
    budget_per_session: float = 0.5

class ConfigManager:
    """配置管理器"""

    def __init__(self, config_path: Optional[str] = None):
        self.config_path = config_path or self._get_default_config_path()
        self.environment = Environment(os.getenv("ENVIRONMENT", "development"))
        self._config = {}
        self.llm_config = None
        self.db_config = None
        self.server_config = None
        self.interview_config = None

    def _get_default_config_path(self) -> str:
        """获取默认配置文件路径"""
        return str(Path(__file__).parent.parent / "config.yaml")

    def load_config(self) -> Dict[str, Any]:
        """加载配置"""
        try:
            # 1. 加载YAML配置文件
            if os.path.exists(self.config_path):
                with open(self.config_path, 'r', encoding='utf-8') as f:
                    file_config = yaml.safe_load(f) or {}
            else:
                file_config = {}
                logger.warning(f"配置文件不存在: {self.config_path}")

            # 2. 加载环境变量
            env_config = self._load_env_config()

            # 3. 合并配置（环境变量优先）
            self._config = self._merge_configs(file_config, env_config)

            # 4. 解析为结构化配置
            self._parse_config()

            logger.info(f"配置加载成功 - 环境: {self.environment.value}")
            return self._config

        except Exception as e:
            logger.error(f"配置加载失败: {e}")
            raise ConfigError(f"配置加载失败: {e}")

    def _load_env_config(self) -> Dict[str, Any]:
        """从环境变量加载配置"""
        return {
            "llm": {
                "provider": os.getenv("LLM_PROVIDER", "anthropic"),
                "model": os.getenv("LLM_MODEL", "claude-sonnet-4-20250514"),
                "api_key": os.getenv("ANTHROPIC_API_KEY") or os.getenv("OPENAI_API_KEY"),
                "base_url": os.getenv("LLM_BASE_URL"),
                "max_tokens": int(os.getenv("LLM_MAX_TOKENS", "4000")),
                "temperature": float(os.getenv("LLM_TEMPERATURE", "0.7")),
                "timeout": int(os.getenv("LLM_TIMEOUT", "60"))
            },
            "database": {
                "redis_url": os.getenv("REDIS_URL", "redis://localhost:6379/0"),
                "redis_password": os.getenv("REDIS_PASSWORD"),
                "redis_db": int(os.getenv("REDIS_DB", "0"))
            },
            "server": {
                "host": os.getenv("HOST", "0.0.0.0"),
                "port": int(os.getenv("PORT", "8000")),
                "debug": os.getenv("DEBUG", "false").lower() == "true",
                "log_level": os.getenv("LOG_LEVEL", "INFO"),
                "cors_origins": os.getenv("CORS_ORIGINS", "").split(",") if os.getenv("CORS_ORIGINS") else None
            },
            "interview": {
                "max_rounds": int(os.getenv("MAX_ROUNDS", "10")),
                "session_timeout": int(os.getenv("SESSION_TIMEOUT", "3600")),
                "max_concurrent_sessions": int(os.getenv("MAX_CONCURRENT_SESSIONS", "100")),
                "budget_per_session": float(os.getenv("BUDGET_PER_SESSION", "0.5"))
            }
        }

    def _merge_configs(self, file_config: Dict, env_config: Dict) -> Dict:
        """合并配置"""
        merged = {}

        # 合并每个配置节
        sections = ["llm", "database", "server", "interview"]
        for section in sections:
            file_section = file_config.get(section, {})
            env_section = env_config.get(section, {})
            merged[section] = {**file_section, **env_section}  # 环境变量优先

        return merged

    def _parse_config(self):
        """解析为结构化配置"""
        try:
            # LLM配置
            llm_cfg = self._config.get("llm", {})
            self.llm_config = LLMConfig(**llm_cfg)

            # 数据库配置
            db_cfg = self._config.get("database", {})
            self.db_config = DatabaseConfig(**db_cfg)

            # 服务器配置
            server_cfg = self._config.get("server", {})
            self.server_config = ServerConfig(**server_cfg)

            # 面试配置
            interview_cfg = self._config.get("interview", {})
            self.interview_config = InterviewConfig(**interview_cfg)

        except Exception as e:
            raise ConfigError(f"配置解析失败: {e}")

    def validate_config(self) -> bool:
        """验证配置"""
        errors = []

        # 验证LLM配置
        if not self.llm_config.api_key:
            errors.append("LLM API key未配置")

        if self.llm_config.provider not in ["anthropic", "openai", "zhipuai", "qwen", "deepseek"]:
            errors.append(f"不支持的LLM provider: {self.llm_config.provider}")

        # 验证服务器配置
        if not (1 <= self.server_config.port <= 65535):
            errors.append(f"无效的端口号: {self.server_config.port}")

        # 验证面试配置
        if not (1 <= self.interview_config.max_rounds <= 20):
            errors.append(f"无效的最大轮数: {self.interview_config.max_rounds}")

        if errors:
            error_msg = "配置验证失败:\n" + "\n".join(f"  - {error}" for error in errors)
            logger.error(error_msg)
            raise ConfigError(error_msg)

        logger.info("配置验证通过")
        return True

class ConfigError(Exception):
    """配置异常"""
    pass

# 全局配置管理器
config_manager = ConfigManager()
```

#### 环境检查器
```python
# utils/health_checker.py
import asyncio
import logging
from typing import Dict, List
from dataclasses import dataclass
from enum import Enum

logger = logging.getLogger(__name__)

class HealthStatus(Enum):
    HEALTHY = "healthy"
    DEGRADED = "degraded"
    UNHEALTHY = "unhealthy"

@dataclass
class HealthCheckResult:
    name: str
    status: HealthStatus
    message: str
    response_time: float
    details: Dict = None

class HealthChecker:
    """健康检查器"""

    def __init__(self):
        self.checks = {
            "config": self._check_config,
            "llm": self._check_llm,
            "redis": self._check_redis,
            "budget": self._check_budget
        }

    async def run_all_checks(self) -> Dict[str, HealthCheckResult]:
        """运行所有健康检查"""
        results = {}

        for name, check_func in self.checks.items():
            try:
                result = await check_func()
                results[name] = result
            except Exception as e:
                results[name] = HealthCheckResult(
                    name=name,
                    status=HealthStatus.UNHEALTHY,
                    message=f"检查失败: {str(e)}",
                    response_time=0.0
                )
                logger.error(f"健康检查 {name} 失败: {e}")

        return results

    async def _check_config(self) -> HealthCheckResult:
        """检查配置"""
        start_time = asyncio.get_event_loop().time()

        try:
            config_manager.load_config()
            config_manager.validate_config()

            return HealthCheckResult(
                name="config",
                status=HealthStatus.HEALTHY,
                message="配置加载和验证成功",
                response_time=asyncio.get_event_loop().time() - start_time
            )

        except Exception as e:
            return HealthCheckResult(
                name="config",
                status=HealthStatus.UNHEALTHY,
                message=f"配置错误: {str(e)}",
                response_time=asyncio.get_event_loop().time() - start_time
            )

    async def _check_llm(self) -> HealthCheckResult:
        """检查LLM连接"""
        start_time = asyncio.get_event_loop().time()

        try:
            # 简单的LLM连接测试
            from metagpt.llm import LLM

            llm = LLM()
            test_result = await llm.acomplete("Hello", max_tokens=10)

            return HealthCheckResult(
                name="llm",
                status=HealthStatus.HEALTHY,
                message=f"LLM连接正常，响应: {test_result[:50]}...",
                response_time=asyncio.get_event_loop().time() - start_time
            )

        except Exception as e:
            return HealthCheckResult(
                name="llm",
                status=HealthStatus.UNHEALTHY,
                message=f"LLM连接失败: {str(e)}",
                response_time=asyncio.get_event_loop().time() - start_time
            )

    async def _check_redis(self) -> HealthCheckResult:
        """检查Redis连接"""
        start_time = asyncio.get_event_loop().time()

        try:
            import redis.asyncio as redis

            redis_client = redis.from_url(config_manager.db_config.redis_url)
            await redis_client.ping()
            await redis_client.close()

            return HealthCheckResult(
                name="redis",
                status=HealthStatus.HEALTHY,
                message="Redis连接正常",
                response_time=asyncio.get_event_loop().time() - start_time
            )

        except Exception as e:
            return HealthCheckResult(
                name="redis",
                status=HealthStatus.DEGRADED,
                message=f"Redis连接失败，将使用内存存储: {str(e)}",
                response_time=asyncio.get_event_loop().time() - start_time
            )

    async def _check_budget(self) -> HealthCheckResult:
        """检查预算状态"""
        start_time = asyncio.get_event_loop().time()

        try:
            from utils.cost_tracker import cost_tracker

            summary = cost_tracker.get_usage_summary()
            usage_percent = summary["budget_usage_percent"]

            if usage_percent < 80:
                status = HealthStatus.HEALTHY
                message = f"预算使用正常: {usage_percent:.1f}%"
            elif usage_percent < 95:
                status = HealthStatus.DEGRADED
                message = f"预算即将耗尽: {usage_percent:.1f}%"
            else:
                status = HealthStatus.UNHEALTHY
                message = f"预算即将超限: {usage_percent:.1f}%"

            return HealthCheckResult(
                name="budget",
                status=status,
                message=message,
                response_time=asyncio.get_event_loop().time() - start_time,
                details=summary
            )

        except Exception as e:
            return HealthCheckResult(
                name="budget",
                status=HealthStatus.UNHEALTHY,
                message=f"预算检查失败: {str(e)}",
                response_time=asyncio.get_event_loop().time() - start_time
            )

# 全局健康检查器
health_checker = HealthChecker()
```

---

## 🔧 集成使用示例

### 在FastAPI中的集成
```python
# main.py
from fastapi import FastAPI, HTTPException
from contextlib import asynccontextmanager
import logging

from config.manager import config_manager, ConfigError
from utils.health_checker import health_checker
from utils.cost_tracker import cost_tracker, BudgetExceededError

# 配置日志
logging.basicConfig(level=logging.INFO)

@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用启动和关闭时的处理"""
    # 启动时
    try:
        # 加载和验证配置
        config_manager.load_config()
        config_manager.validate_config()

        # 运行健康检查
        health_results = await health_checker.run_all_checks()
        logger.info(f"健康检查结果: {health_results}")

        logger.info("InterviewAI 启动成功!")

    except Exception as e:
        logger.error(f"启动失败: {e}")
        raise

    yield

    # 关闭时
    logger.info("InterviewAI 正在关闭...")

app = FastAPI(lifespan=lifespan)

@app.get("/health")
async def health_check():
    """健康检查端点"""
    results = await health_checker.run_all_checks()

    overall_status = "healthy"
    for result in results.values():
        if result.status == HealthStatus.UNHEALTHY:
            overall_status = "unhealthy"
            break
        elif result.status == HealthStatus.DEGRADED:
            overall_status = "degraded"

    return {
        "status": overall_status,
        "checks": {
            name: {
                "status": result.status.value,
                "message": result.message,
                "response_time": result.response_time
            }
            for name, result in results.items()
        }
    }

@app.get("/usage")
async def get_usage():
    """获取使用情况"""
    return cost_tracker.get_usage_summary()

@app.exception_handler(BudgetExceededError)
async def budget_exceeded_handler(request, exc):
    """预算超限异常处理"""
    return HTTPException(
        status_code=429,
        detail={
            "error": "预算不足",
            "message": str(exc),
            "usage": cost_tracker.get_usage_summary()
        }
    )
```

---

## 📋 实施优先级

### 🔴 必须实现（Day 1）
1. **错误处理和重试机制** - 确保系统稳定性
2. **基础成本追踪** - 避免费用超支
3. **配置管理** - 支持多环境部署

### 🟡 应该实现（Day 2-3）
1. **优雅降级** - 提高用户体验
2. **健康检查** - 监控系统状态
3. **详细成本分析** - 支持成本优化

### 🟢 可以实现（Day 4+）
1. **性能监控** - 响应时间追踪
2. **日志聚合** - 集中化日志管理
3. **告警机制** - 主动问题发现

这些优化将确保InterviewAI在生产环境中的稳定性和可靠性！