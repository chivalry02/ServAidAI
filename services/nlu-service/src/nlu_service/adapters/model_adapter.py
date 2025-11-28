"""DeepSeek 模型适配器"""
import httpx
import asyncio
from typing import Dict, Any, Optional
from nlu_service.core.config import get_settings
from nlu_service.core.exceptions import ModelServiceError, ModelTimeoutError
from common_utils.logging import configure_logging

logger = configure_logging()


class DeepSeekModelAdapter:
    """DeepSeek 模型适配器"""
    
    def __init__(self):
        self.settings = get_settings()
        self.client: Optional[httpx.AsyncClient] = None
        self._initialize_client()
    
    def _initialize_client(self):
        """初始化 HTTP 客户端"""
        self.client = httpx.AsyncClient(
            base_url=self.settings.DEEPSEEK_MODEL_ENDPOINT,
            timeout=self.settings.DEEPSEEK_MODEL_TIMEOUT,
            limits=httpx.Limits(
                max_keepalive_connections=20,
                max_connections=100
            )
        )
    
    async def generate(
        self,
        prompt: str,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> str:
        """调用模型生成文本
        
        Args:
            prompt: 输入提示词
            temperature: 温度参数(可选)
            max_tokens: 最大生成 token 数(可选)
            **kwargs: 其他参数
            
        Returns:
            生成的文本
            
        Raises:
            ModelTimeoutError: 模型超时
            ModelServiceError: 模型服务错误
        """
        if not self.client:
            self._initialize_client()
        
        temperature = temperature or self.settings.DEEPSEEK_MODEL_TEMPERATURE
        max_tokens = max_tokens or self.settings.DEEPSEEK_MODEL_MAX_TOKENS
        
        payload = {
            "prompt": prompt,
            "temperature": temperature,
            "max_tokens": max_tokens,
            **kwargs
        }
        
        for attempt in range(self.settings.DEEPSEEK_MODEL_MAX_RETRIES):
            try:
                response = await self.client.post(
                    "/v1/completions",
                    json=payload
                )
                response.raise_for_status()
                result = response.json()
                return result.get("choices", [{}])[0].get("text", "")
            
            except httpx.TimeoutException as e:
                logger.error(
                    "Model timeout",
                    attempt=attempt + 1,
                    error=str(e)
                )
                if attempt == self.settings.DEEPSEEK_MODEL_MAX_RETRIES - 1:
                    raise ModelTimeoutError("Model service timeout")
                await asyncio.sleep(2 ** attempt)  # 指数退避
            
            except httpx.HTTPStatusError as e:
                logger.error(
                    "Model HTTP error",
                    status_code=e.response.status_code,
                    error=str(e)
                )
                raise ModelServiceError(f"Model service error: {e}")
            
            except Exception as e:
                logger.error(
                    "Unexpected model error",
                    error=str(e),
                    exc_info=True
                )
                if attempt == self.settings.DEEPSEEK_MODEL_MAX_RETRIES - 1:
                    raise ModelServiceError(f"Unexpected error: {e}")
                await asyncio.sleep(2 ** attempt)
        
        raise ModelServiceError("Failed after all retries")
    
    async def close(self):
        """关闭客户端连接"""
        if self.client:
            await self.client.aclose()
            self.client = None
    
    async def health_check(self) -> bool:
        """健康检查
        
        Returns:
            True 如果服务健康,否则 False
        """
        try:
            if not self.client:
                self._initialize_client()
            response = await self.client.get("/health", timeout=5.0)
            return response.status_code == 200
        except Exception as e:
            logger.error("Model health check failed", error=str(e))
            return False
