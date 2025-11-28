"""会话状态历史数据访问层"""

from datetime import datetime
from typing import Optional, List, Dict, Any
import structlog
from conversation_manager.db.database import get_database
from conversation_manager.core.models import SessionStateHistory, SessionStatus

logger = structlog.get_logger()


class StateHistoryRepository:
    """会话状态历史数据访问对象"""
    
    async def record_state_change(
        self,
        session_id: str,
        old_status: Optional[SessionStatus],
        new_status: SessionStatus,
        changed_by: Optional[str] = None,
        reason: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> SessionStateHistory:
        """记录状态变更"""
        db = get_database()
        
        query = """
            INSERT INTO session_state_history (
                session_id, old_status, new_status, changed_by, reason, metadata, created_at
            )
            VALUES ($1, $2, $3, $4, $5, $6, $7)
            RETURNING *
        """
        
        now = datetime.utcnow()
        
        row = await db.fetchrow(
            query,
            session_id,
            old_status.value if old_status else None,
            new_status.value,
            changed_by,
            reason,
            metadata,
            now
        )
        
        logger.info(
            "State change recorded",
            session_id=session_id,
            old_status=old_status.value if old_status else None,
            new_status=new_status.value,
            reason=reason
        )
        
        return SessionStateHistory(
            history_id=row['history_id'],
            session_id=row['session_id'],
            old_status=SessionStatus(row['old_status']) if row['old_status'] else None,
            new_status=SessionStatus(row['new_status']),
            changed_by=row['changed_by'],
            reason=row['reason'],
            metadata=row['metadata'],
            created_at=row['created_at']
        )
    
    async def get_session_history(
        self,
        session_id: str,
        limit: int = 100
    ) -> List[SessionStateHistory]:
        """获取会话状态变更历史"""
        db = get_database()
        
        query = """
            SELECT * FROM session_state_history
            WHERE session_id = $1
            ORDER BY created_at DESC
            LIMIT $2
        """
        
        rows = await db.fetch(query, session_id, limit)
        
        return [
            SessionStateHistory(
                history_id=row['history_id'],
                session_id=row['session_id'],
                old_status=SessionStatus(row['old_status']) if row['old_status'] else None,
                new_status=SessionStatus(row['new_status']),
                changed_by=row['changed_by'],
                reason=row['reason'],
                metadata=row['metadata'],
                created_at=row['created_at']
            )
            for row in rows
        ]
    
    async def get_history_by_time_range(
        self,
        start_time: datetime,
        end_time: datetime,
        limit: int = 1000
    ) -> List[SessionStateHistory]:
        """按时间范围查询状态变更历史"""
        db = get_database()
        
        query = """
            SELECT * FROM session_state_history
            WHERE created_at >= $1 AND created_at <= $2
            ORDER BY created_at DESC
            LIMIT $3
        """
        
        rows = await db.fetch(query, start_time, end_time, limit)
        
        return [
            SessionStateHistory(
                history_id=row['history_id'],
                session_id=row['session_id'],
                old_status=SessionStatus(row['old_status']) if row['old_status'] else None,
                new_status=SessionStatus(row['new_status']),
                changed_by=row['changed_by'],
                reason=row['reason'],
                metadata=row['metadata'],
                created_at=row['created_at']
            )
            for row in rows
        ]
