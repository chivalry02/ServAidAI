import hashlib
from typing import Optional
from channel_gateway.core.database import db
from channel_gateway.config import settings
from channel_gateway.core.logging import logger
from channel_gateway.models.domain import StandardMessage

class MessageDeduplicator:
    """消息去重器"""
    
    def _calculate_content_hash(self, message: StandardMessage) -> str:
        """计算消息内容哈希"""
        content = f"{message.session_id}:{message.payload.get('text', '')}"
        return hashlib.sha256(content.encode()).hexdigest()
    
    async def is_duplicate(self, message: StandardMessage) -> tuple[bool, Optional[str]]:
        """
        检查消息是否重复
        
        Returns:
            (是否重复, 已存在的event_id)
        """
        # 1. 优先检查消息ID（如果存在）
        if message.message_id:
            existing = await db.fetchrow(
                """
                SELECT event_id FROM messages 
                WHERE message_id = $1 
                AND created_at > NOW() - INTERVAL '24 hours'
                """,
                message.message_id
            )
            if existing:
                logger.info(
                    "Duplicate message detected by message_id",
                    message_id=message.message_id,
                    existing_event_id=existing["event_id"],
                )
                return True, existing["event_id"]
        
        # 2. 检查内容哈希（5分钟窗口）
        content_hash = self._calculate_content_hash(message)
        existing = await db.fetchrow(
            """
            SELECT event_id FROM messages 
            WHERE content_hash = $1 
            AND session_id = $2 
            AND created_at > NOW() - INTERVAL '%s minutes'
            """ % settings.DEDUPLICATION_WINDOW_MINUTES,
            content_hash,
            message.session_id
        )
        if existing:
            logger.info(
                "Duplicate message detected by content_hash",
                content_hash=content_hash,
                session_id=message.session_id,
                existing_event_id=existing["event_id"],
            )
            return True, existing["event_id"]
        
        return False, None
    
    async def mark_as_processed(self, message: StandardMessage):
        """标记消息已处理（保存到数据库）"""
        content_hash = self._calculate_content_hash(message)
        message.content_hash = content_hash
        
        await db.execute(
            """
            INSERT INTO messages (
                event_id, session_id, customer_id, channel,
                message_id, message_type, content_hash,
                payload, original_payload, created_at
            ) VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10)
            """,
            message.event_id,
            message.session_id,
            message.customer_id,
            message.channel.value,
            message.message_id,
            message.message_type.value,
            content_hash,
            message.payload,
            message.original_payload,
            message.created_at,
        )
