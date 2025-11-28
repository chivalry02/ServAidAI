from abc import ABC, abstractmethod
from typing import Dict, Any
from channel_gateway.models.domain import StandardMessage, MessageRequest

class ChannelAdapter(ABC):
    """渠道适配器基类"""
    
    @abstractmethod
    async def normalize(self, request: MessageRequest, raw_data: Dict[str, Any]) -> StandardMessage:
        """
        将渠道特定消息转换为标准格式
        
        Args:
            request: 消息请求
            raw_data: 原始请求数据
            
        Returns:
            标准化消息
        """
        pass
    
    @abstractmethod
    def validate(self, request: MessageRequest) -> bool:
        """
        验证消息请求格式
        
        Args:
            request: 消息请求
            
        Returns:
            是否有效
        """
        pass
    
    @abstractmethod
    def extract_identifiers(self, request: MessageRequest, raw_data: Dict[str, Any]) -> Dict[str, str]:
        """
        提取用户标识符（手机号、邮箱等）
        
        Args:
            request: 消息请求
            raw_data: 原始请求数据
            
        Returns:
            标识符字典
        """
        pass
