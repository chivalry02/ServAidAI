from fastapi import HTTPException, Security, status
from fastapi.security import APIKeyHeader
from channel_gateway.config import settings
from channel_gateway.core.logging import logger

api_key_header = APIKeyHeader(name=settings.API_KEY_HEADER, auto_error=False)

async def verify_api_key(api_key: str = Security(api_key_header)) -> str:
    """
    验证 API Key
    
    Args:
        api_key: API Key
        
    Returns:
        API Key（如果有效）
        
    Raises:
        HTTPException: 如果 API Key 无效
    """
    if not api_key:
        logger.warning("API key missing")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="API key is required",
        )
    
    # 验证 API Key（从配置或数据库读取）
    valid_keys = settings.API_KEYS
    if valid_keys and api_key not in valid_keys:
        logger.warning("Invalid API key", api_key_prefix=api_key[:8])
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid API key",
        )
    
    return api_key
