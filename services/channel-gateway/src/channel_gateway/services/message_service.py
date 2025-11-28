from typing import Optional, List, Dict, Any
from datetime import datetime
from channel_gateway.core.database import db
from channel_gateway.models.domain import StandardMessage
from channel_gateway.core.logging import logger

class MessageService:
    """消息服务"""
    
    async def save_message(
        self, 
        message: StandardMessage, 
        nlu_response: Optional[Dict[str, Any]] = None
    ):
        """保存消息到数据库"""
        await db.execute(
            """
            INSERT INTO messages (
                event_id, session_id, customer_id, channel,
                message_id, message_type, content_hash,
                payload, original_payload, pii_detected,
                nlu_response, created_at
            ) VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11, $12)
            """,
            message.event_id,
            message.session_id,
            message.customer_id,
            message.channel.value,
            message.message_id,
            message.message_type.value,
            message.content_hash,
            message.payload,
            message.original_payload,
            message.pii_detected,
            nlu_response,
            message.created_at,
        )
        
        logger.info("Message saved", event_id=message.event_id)
    
    async def get_message(self, event_id: str) -> Optional[Dict[str, Any]]:
        """获取消息详情"""
        message = await db.fetchrow(
            "SELECT * FROM messages WHERE event_id = $1",
            event_id
        )
        
        if message:
            return dict(message)
        
        return None
    
    async def get_session_messages(
        self, 
        session_id: str, 
        limit: int = 50
    ) -> List[Dict[str, Any]]:
        """获取会话历史消息"""
        messages = await db.fetch(
            """
            SELECT * FROM messages 
            WHERE session_id = $1 
            ORDER BY created_at DESC 
            LIMIT $2
            """,
            session_id,
            limit,
        )
        
        return [dict(msg) for msg in messages]
    
    async def get_duplicate_message_response(
        self, 
        event_id: str
    ) -> Optional[Dict[str, Any]]:
        """获取重复消息的响应（如果已存储）"""
        message = await self.get_message(event_id)
        if message and message.get("nlu_response"):
            return message["nlu_response"]
        return None
