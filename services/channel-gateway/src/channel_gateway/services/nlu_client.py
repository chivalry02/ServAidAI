import httpx
from typing import Dict, Any, Optional
from channel_gateway.config import settings
from channel_gateway.core.logging import logger

class NLUServiceClient:
    """NLU 服务客户端"""
    
    def __init__(self):
        self.base_url = settings.NLU_SERVICE_URL
        self.timeout = settings.NLU_SERVICE_TIMEOUT
        self.max_retries = settings.NLU_SERVICE_MAX_RETRIES
    
    async def call_nlu(
        self, 
        message: str, 
        session_id: str, 
        context: Optional[list] = None
    ) -> Dict[str, Any]:
        """
        调用 NLU 服务
        
        Args:
            message: 用户消息（已脱敏）
            session_id: 会话ID
            context: 会话上下文（可选）
            
        Returns:
            NLU 响应（包含 intent, entities, sentiment, confidence 等）
        """
        payload = {
            "message": message,
            "session_id": session_id,
            "context": context or [],
        }
        
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            for attempt in range(self.max_retries):
                try:
                    response = await client.post(
                        f"{self.base_url}/api/v1/nlu/analyze",
                        json=payload,
                    )
                    response.raise_for_status()
                    
                    result = response.json()
                    logger.info(
                        "NLU service called successfully",
                        session_id=session_id,
                        intent=result.get("intent"),
                        confidence=result.get("confidence"),
                    )
                    return result
                    
                except httpx.TimeoutException:
                    logger.warning(
                        "NLU service timeout",
                        attempt=attempt + 1,
                        session_id=session_id,
                    )
                    if attempt == self.max_retries - 1:
                        raise
                        
                except httpx.HTTPStatusError as e:
                    logger.error(
                        "NLU service error",
                        status_code=e.response.status_code,
                        session_id=session_id,
                    )
                    raise
                    
                except Exception as e:
                    logger.error(
                        "NLU service call failed",
                        error=str(e),
                        session_id=session_id,
                    )
                    if attempt == self.max_retries - 1:
                        raise
        
        raise Exception("NLU service call failed after retries")
