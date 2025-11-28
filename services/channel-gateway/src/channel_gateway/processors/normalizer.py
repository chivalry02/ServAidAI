from typing import Dict, Any
from channel_gateway.models.domain import StandardMessage, MessageRequest, Channel
from channel_gateway.adapters.base import ChannelAdapter
from channel_gateway.adapters.webchat import WebChatAdapter
from channel_gateway.core.logging import logger

class MessageNormalizer:
    """消息标准化器"""
    
    def __init__(self):
        self._adapters: Dict[Channel, ChannelAdapter] = {
            Channel.WEBCHAT: WebChatAdapter(),
            # Channel.EMAIL: EmailAdapter(),
            # Channel.SLACK: SlackAdapter(),
        }
    
    def get_adapter(self, channel: Channel) -> ChannelAdapter:
        """获取渠道适配器"""
        adapter = self._adapters.get(channel)
        if not adapter:
            raise ValueError(f"Unsupported channel: {channel}")
        return adapter
    
    async def normalize(
        self, 
        channel: Channel, 
        request: MessageRequest, 
        raw_data: Dict[str, Any]
    ) -> StandardMessage:
        """
        标准化消息
        
        Args:
            channel: 渠道类型
            request: 消息请求
            raw_data: 原始请求数据
            
        Returns:
            标准化消息
        """
        # 获取适配器
        adapter = self.get_adapter(channel)
        
        # 验证消息
        if not adapter.validate(request):
            raise ValueError("Invalid message format")
        
        # 标准化消息
        standard_message = await adapter.normalize(request, raw_data)
        
        logger.info(
            "Message normalized",
            event_id=standard_message.event_id,
            channel=channel.value,
            session_id=request.session_id,
        )
        
        return standard_message
    
    def extract_identifiers(
        self, 
        channel: Channel, 
        request: MessageRequest, 
        raw_data: Dict[str, Any]
    ) -> Dict[str, str]:
        """提取用户标识符"""
        adapter = self.get_adapter(channel)
        return adapter.extract_identifiers(request, raw_data)
