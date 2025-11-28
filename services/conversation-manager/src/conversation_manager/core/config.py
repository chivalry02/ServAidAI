"""配置管理模块"""

from functools import lru_cache
from pydantic import Field
from common_utils.config import BaseAppSettings


class Settings(BaseAppSettings):
    """会话管理器配置"""
    
    # 应用配置
    APP_NAME: str = "conversation-manager"
    APP_VERSION: str = "1.0.0"
    
    # 数据库配置
    DATABASE_URL: str = Field(..., env="DATABASE_URL")
    DB_POOL_SIZE: int = Field(default=10, env="DB_POOL_SIZE")
    DB_MAX_OVERFLOW: int = Field(default=20, env="DB_MAX_OVERFLOW")
    
    # LangChain 配置
    DEEPSEEK_API_BASE: str = Field(..., env="DEEPSEEK_API_BASE")
    DEEPSEEK_API_KEY: str = Field(..., env="DEEPSEEK_API_KEY")
    DEEPSEEK_MODEL: str = Field(default="deepseek-chat", env="DEEPSEEK_MODEL")
    DEEPSEEK_TEMPERATURE: float = Field(default=0.7, env="DEEPSEEK_TEMPERATURE")
    
    # 上下文配置
    MAX_CONTEXT_MESSAGES: int = Field(default=20, env="MAX_CONTEXT_MESSAGES")
    SUMMARY_THRESHOLD: int = Field(default=15, env="SUMMARY_THRESHOLD")
    CONTEXT_TTL_HOURS: int = Field(default=24, env="CONTEXT_TTL_HOURS")
    
    # 路由配置
    ROUTE_RULES_FILE: str = Field(default="config/route_rules.json", env="ROUTE_RULES_FILE")
    
    # 超时配置
    SESSION_TIMEOUT_MINUTES: int = Field(default=30, env="SESSION_TIMEOUT_MINUTES")
    ESCALATION_TIMEOUT_HOURS: int = Field(default=24, env="ESCALATION_TIMEOUT_HOURS")

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    """获取配置单例"""
    return Settings()
