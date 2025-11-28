from pydantic import Field
from common_utils.config import BaseAppSettings

class Settings(BaseAppSettings):
    """应用配置"""
    
    # 数据库配置
    DATABASE_URL: str = Field(..., env="DATABASE_URL")
    DATABASE_POOL_SIZE: int = Field(default=20, env="DATABASE_POOL_SIZE")
    DATABASE_MAX_OVERFLOW: int = Field(default=10, env="DATABASE_MAX_OVERFLOW")
    
    # API 认证
    API_KEY_HEADER: str = Field(default="X-API-Key", env="API_KEY_HEADER")
    API_KEYS: list[str] = Field(default_factory=list, env="API_KEYS")
    
    # NLU 服务配置
    NLU_SERVICE_URL: str = Field(..., env="NLU_SERVICE_URL")
    NLU_SERVICE_TIMEOUT: int = Field(default=30, env="NLU_SERVICE_TIMEOUT")
    NLU_SERVICE_MAX_RETRIES: int = Field(default=3, env="NLU_SERVICE_MAX_RETRIES")
    
    # DeepSeek API 配置
    DEEPSEEK_API_KEY: str = Field(..., env="DEEPSEEK_API_KEY")
    DEEPSEEK_API_URL: str = Field(
        default="https://api.deepseek.com/v1/chat/completions",
        env="DEEPSEEK_API_URL"
    )
    DEEPSEEK_MODEL: str = Field(default="deepseek-chat", env="DEEPSEEK_MODEL")
    LLM_TIMEOUT: int = Field(default=30, env="LLM_TIMEOUT")
    
    # LangChain/LangGraph 配置
    LANGCHAIN_TRACING_V2: bool = Field(default=False, env="LANGCHAIN_TRACING_V2")
    LANGCHAIN_PROJECT: str = Field(default="servaid-gateway", env="LANGCHAIN_PROJECT")
    
    # 限流配置
    RATE_LIMIT_ENABLED: bool = Field(default=True, env="RATE_LIMIT_ENABLED")
    RATE_LIMIT_TOKENS_PER_MINUTE: int = Field(
        default=60, env="RATE_LIMIT_TOKENS_PER_MINUTE"
    )
    RATE_LIMIT_TOKENS_PER_HOUR: int = Field(
        default=1000, env="RATE_LIMIT_TOKENS_PER_HOUR"
    )
    
    # PII 脱敏配置
    PII_MASKING_ENABLED: bool = Field(default=True, env="PII_MASKING_ENABLED")
    PII_DETECT_PHONES: bool = Field(default=True, env="PII_DETECT_PHONES")
    PII_DETECT_ID_CARDS: bool = Field(default=True, env="PII_DETECT_ID_CARDS")
    PII_DETECT_BANK_CARDS: bool = Field(default=True, env="PII_DETECT_BANK_CARDS")
    
    # 消息配置
    MESSAGE_MAX_LENGTH: int = Field(default=10000, env="MESSAGE_MAX_LENGTH")
    DEDUPLICATION_WINDOW_MINUTES: int = Field(
        default=5, env="DEDUPLICATION_WINDOW_MINUTES"
    )
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True

# 全局配置实例
settings = Settings()
