"""消息数据访问层"""

from datetime import datetime
from typing import Optional, List, Dict, Any
import structlog
from conversation_manager.db.database import get_database
from conversation_manager.core.models import Message, SenderType, PayloadType

logger = structlog.get_logger()


class MessageRepository:
    """消息数据访问对象"""
    
    async def add_message(
        self,
        message_id: str,
        session_id: str,
        sender_type: SenderType,
        text: Optional[str] = None,
        payload_type: PayloadType = PayloadType.TEXT,
        attachments: Optional[Dict[str, Any]] = None,
        nlu_result: Optional[Dict[str, Any]] = None,
        timestamp: Optional[datetime] = None
    ) -> Message:
        """添加消息到会话"""
        db = get_database()
        
        if timestamp is None:
            timestamp = datetime.utcnow()
        
        query = """
            INSERT INTO messages (
                message_id, session_id, sender_type, payload_type,
                text, attachments, nlu_result, timestamp
            )
            VALUES ($1, $2, $3, $4, $5, $6, $7, $8)
            RETURNING *
        """
        
        row = await db.fetchrow(
            query,
            message_id,
            session_id,
            sender_type.value,
            payload_type.value,
            text,
            attachments,
            nlu_result,
            timestamp
        )
        
        logger.info(
            "Message added",
            message_id=message_id,
            session_id=session_id,
            sender_type=sender_type.value
        )
        
        return Message(
            message_id=row['message_id'],
            session_id=row['session_id'],
            sender_type=SenderType(row['sender_type']),
            payload_type=PayloadType(row['payload_type']),
            text=row['text'],
            attachments=row['attachments'],
            nlu_result=row['nlu_result'],
            timestamp=row['timestamp']
        )
    
    async def get_messages(
        self,
        session_id: str,
        limit: Optional[int] = None
    ) -> List[Message]:
        """获取会话的所有消息"""
        db = get_database()
        
        if limit:
            query = """
                SELECT * FROM messages
                WHERE session_id = $1
                ORDER BY timestamp DESC
                LIMIT $2
            """
            rows = await db.fetch(query, session_id, limit)
        else:
            query = """
                SELECT * FROM messages
                WHERE session_id = $1
                ORDER BY timestamp DESC
            """
            rows = await db.fetch(query, session_id)
        
        # 反转顺序,使最早的消息在前
        rows = list(reversed(rows))
        
        return [
            Message(
                message_id=row['message_id'],
                session_id=row['session_id'],
                sender_type=SenderType(row['sender_type']),
                payload_type=PayloadType(row['payload_type']),
                text=row['text'],
                attachments=row['attachments'],
                nlu_result=row['nlu_result'],
                timestamp=row['timestamp']
            )
            for row in rows
        ]
    
    async def get_recent_messages(
        self,
        session_id: str,
        limit: int = 20
    ) -> List[Message]:
        """获取最近 N 条消息"""
        return await self.get_messages(session_id, limit)
    
    async def get_message_count(self, session_id: str) -> int:
        """获取会话的消息数量"""
        db = get_database()
        
        query = "SELECT COUNT(*) FROM messages WHERE session_id = $1"
        count = await db.fetchval(query, session_id)
        
        return count
