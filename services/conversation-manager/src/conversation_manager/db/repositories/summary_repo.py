"""上下文摘要数据访问层"""

from datetime import datetime
from typing import List
import structlog
from conversation_manager.db.database import get_database
from conversation_manager.core.models import ContextSummary

logger = structlog.get_logger()


class SummaryRepository:
    """上下文摘要数据访问对象"""
    
    async def create_summary(
        self,
        summary_id: str,
        session_id: str,
        summary_text: str,
        message_range_start: int,
        message_range_end: int
    ) -> ContextSummary:
        """创建上下文摘要"""
        db = get_database()
        
        query = """
            INSERT INTO context_summaries (
                summary_id, session_id, summary_text,
                message_range_start, message_range_end, created_at
            )
            VALUES ($1, $2, $3, $4, $5, $6)
            RETURNING *
        """
        
        now = datetime.utcnow()
        
        row = await db.fetchrow(
            query,
            summary_id,
            session_id,
            summary_text,
            message_range_start,
            message_range_end,
            now
        )
        
        logger.info(
            "Context summary created",
            summary_id=summary_id,
            session_id=session_id,
            message_range=f"{message_range_start}-{message_range_end}"
        )
        
        return ContextSummary(
            summary_id=row['summary_id'],
            session_id=row['session_id'],
            summary_text=row['summary_text'],
            message_range_start=row['message_range_start'],
            message_range_end=row['message_range_end'],
            created_at=row['created_at']
        )
    
    async def get_summaries(self, session_id: str) -> List[ContextSummary]:
        """获取会话的所有摘要"""
        db = get_database()
        
        query = """
            SELECT * FROM context_summaries
            WHERE session_id = $1
            ORDER BY created_at ASC
        """
        
        rows = await db.fetch(query, session_id)
        
        return [
            ContextSummary(
                summary_id=row['summary_id'],
                session_id=row['session_id'],
                summary_text=row['summary_text'],
                message_range_start=row['message_range_start'],
                message_range_end=row['message_range_end'],
                created_at=row['created_at']
            )
            for row in rows
        ]
    
    async def get_latest_summary(self, session_id: str) -> ContextSummary:
        """获取最新的摘要"""
        db = get_database()
        
        query = """
            SELECT * FROM context_summaries
            WHERE session_id = $1
            ORDER BY created_at DESC
            LIMIT 1
        """
        
        row = await db.fetchrow(query, session_id)
        
        if not row:
            return None
        
        return ContextSummary(
            summary_id=row['summary_id'],
            session_id=row['session_id'],
            summary_text=row['summary_text'],
            message_range_start=row['message_range_start'],
            message_range_end=row['message_range_end'],
            created_at=row['created_at']
        )
