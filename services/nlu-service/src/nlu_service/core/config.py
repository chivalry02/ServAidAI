"""NLU 服务配置管理"""
from pydantic import Field
from typing import Optional
from functools import lru_cache
from common_utils.config import BaseAppSettings


class Settings(BaseAppSettings):
    """NLU 服务配置"""
    
    # 覆盖基础配置
    APP_NAME: str = "nlu-service"
    APP_VERSION: str = "1.0.0"
    SERVER_PORT: int = Field(default=8001, env="SERVER_PORT")
    
    # DeepSeek 模型服务配置
    DEEPSEEK_MODEL_ENDPOINT: str = Field(
        default="http://localhost:8000",
        env="DEEPSEEK_MODEL_ENDPOINT"
    )
    DEEPSEEK_MODEL_TIMEOUT: int = Field(
        default=30,
        env="DEEPSEEK_MODEL_TIMEOUT"
    )
    DEEPSEEK_MODEL_MAX_RETRIES: int = Field(
        default=3,
        env="DEEPSEEK_MODEL_MAX_RETRIES"
    )
    DEEPSEEK_MODEL_TEMPERATURE: float = Field(
        default=0.7,
        env="DEEPSEEK_MODEL_TEMPERATURE"
    )
    DEEPSEEK_MODEL_MAX_TOKENS: int = Field(
        default=2048,
        env="DEEPSEEK_MODEL_MAX_TOKENS"
    )
    
    # 缓存配置
    CACHE_ENABLED: bool = Field(default=True, env="CACHE_ENABLED")
    CACHE_TTL: int = Field(default=3600, env="CACHE_TTL")
    CACHE_MAX_SIZE: int = Field(default=10000, env="CACHE_MAX_SIZE")
    POSTGRESQL_HOST: str = Field(default="localhost", env="POSTGRESQL_HOST")
    POSTGRESQL_PORT: int = Field(default=5432, env="POSTGRESQL_PORT")
    POSTGRESQL_DB: str = Field(default="nlu_cache", env="POSTGRESQL_DB")
    POSTGRESQL_USER: str = Field(default="nlu_user", env="POSTGRESQL_USER")
    POSTGRESQL_PASSWORD: Optional[str] = Field(default=None, env="POSTGRESQL_PASSWORD")
    
    # 性能配置
    MAX_CONCURRENT_REQUESTS: int = Field(
        default=50,
        env="MAX_CONCURRENT_REQUESTS"
    )
    REQUEST_TIMEOUT: int = Field(
        default=5000,
        env="REQUEST_TIMEOUT"
    )
    MAX_BATCH_SIZE: int = Field(
        default=100,
        env="MAX_BATCH_SIZE"
    )
    
    # 监控配置
    METRICS_ENABLED: bool = Field(default=True, env="METRICS_ENABLED")
    METRICS_PORT: int = Field(default=9090, env="METRICS_PORT")
    
    # 日志配置
    LOG_FILE_PATH: str = Field(
        default="logs/nlu_service.log",
        env="LOG_FILE_PATH"
    )


@lru_cache()
def get_settings() -> Settings:
    """获取配置实例(单例)"""
    return Settings()
