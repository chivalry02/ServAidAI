from common_utils.logging import configure_logging
from channel_gateway.config import settings

# 创建全局 logger
logger = configure_logging(
    log_level=settings.LOG_LEVEL,
    log_format=settings.LOG_FORMAT
)
