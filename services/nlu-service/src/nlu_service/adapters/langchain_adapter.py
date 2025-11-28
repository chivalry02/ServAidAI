"""LangChain 适配器"""
from langchain.llms.base import LLM
from langchain.callbacks.manager import CallbackManagerForLLMRun
from typing import Optional, List, Any
from nlu_service.adapters.model_adapter import DeepSeekModelAdapter
import asyncio


class DeepSeekLLM(LLM):
    """DeepSeek LLM 包装器(用于 LangChain)"""
    
    model_adapter: DeepSeekModelAdapter
    temperature: float = 0.7
    max_tokens: int = 2048
    
    @property
    def _llm_type(self) -> str:
        return "deepseek"
    
    def _call(
        self,
        prompt: str,
        stop: Optional[List[str]] = None,
        run_manager: Optional[CallbackManagerForLLMRun] = None,
        **kwargs: Any,
    ) -> str:
        """同步调用(内部转换为异步)
        
        Args:
            prompt: 输入提示词
            stop: 停止词列表(可选)
            run_manager: 回调管理器(可选)
            **kwargs: 其他参数
            
        Returns:
            生成的文本
        """
        loop = asyncio.get_event_loop()
        return loop.run_until_complete(
            self._acall(prompt, stop, run_manager, **kwargs)
        )
    
    async def _acall(
        self,
        prompt: str,
        stop: Optional[List[str]] = None,
        run_manager: Optional[CallbackManagerForLLMRun] = None,
        **kwargs: Any,
    ) -> str:
        """异步调用
        
        Args:
            prompt: 输入提示词
            stop: 停止词列表(可选)
            run_manager: 回调管理器(可选)
            **kwargs: 其他参数
            
        Returns:
            生成的文本
        """
        return await self.model_adapter.generate(
            prompt=prompt,
            temperature=self.temperature,
            max_tokens=self.max_tokens,
            **kwargs
        )
