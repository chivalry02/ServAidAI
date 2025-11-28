import uuid
from datetime import datetime
from typing import Dict, Any
from channel_gateway.adapters.base import ChannelAdapter
from channel_gateway.models.domain import StandardMessage, MessageRequest, Channel, MessageType

class WebChatAdapter(ChannelAdapter):
    """Web Chat 渠道适配器"""
    
    def validate(self, request: MessageRequest) -> bool:
        """验证 Web Chat 消息格式"""
        if not request.message or len(request.message.strip()) == 0:
            return False
        if len(request.message) > 10000:  # 最大长度限制
            return False
        return True
    
    async def normalize(self, request: MessageRequest, raw_data: Dict[str, Any]) -> StandardMessage:
        """标准化 Web Chat 消息"""
        # 生成 event_id
        event_id = str(uuid.uuid4())
        
        # 确定消息类型（简化版，实际可能需要检测富媒体）
        message_type = MessageType.TEXT
        
        # 构建 payload
        payload = {
            "text": request.message,
            "attachments": request.attachments or [],
        }
        
        # 创建标准化消息
        standard_message = StandardMessage(
            event_id=event_id,
            session_id=request.session_id,
            customer_id="",  # 将在身份映射后填充
            channel=Channel.WEBCHAT,
            timestamp=request.timestamp or datetime.utcnow(),
            message_type=message_type,
            message_id=request.message_id,
            payload=payload,
            original_payload=raw_data,
        )
        
        return standard_message
    
    def extract_identifiers(self, request: MessageRequest, raw_data: Dict[str, Any]) -> Dict[str, str]:
        """提取用户标识符"""
        identifiers = {}
        
        # 从 raw_data 中提取可能的标识符
        if "phone" in raw_data:
            identifiers["phone"] = raw_data["phone"]
        if "email" in raw_data:
            identifiers["email"] = raw_data["email"]
        if "openid" in raw_data:
            identifiers["openid"] = raw_data["openid"]
        
        return identifiers
