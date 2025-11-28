"""会话数据访问层"""

from datetime import datetime
from typing import Optional, List, Dict, Any
import structlog
from conversation_manager.db.database import get_database
from conversation_manager.core.models import Session, SessionStatus
from conversation_manager.core.exceptions import SessionNotFoundException

logger = structlog.get_logger()


class SessionRepository:
    """会话数据访问对象"""
    
    async def create_session(
        self,
        session_id: str,
        customer_id: str,
        channel: str,
        language: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> Session:
        """创建新会话"""
        db = get_database()
        
        query = """
            INSERT INTO sessions (
                session_id, customer_id, channel, status, language,
                created_at, last_active_at, metadata
            )
            VALUES ($1, $2, $3, $4, $5, $6, $7, $8)
            RETURNING *
        """
        
        now = datetime.utcnow()
        
        row = await db.fetchrow(
            query,
            session_id,
            customer_id,
            channel,
            SessionStatus.NEW.value,
            language,
            now,
            now,
            metadata
        )
        
        logger.info("Session created", session_id=session_id, customer_id=customer_id)
        
        return Session(
            session_id=row['session_id'],
            customer_id=row['customer_id'],
            channel=row['channel'],
            status=SessionStatus(row['status']),
            language=row['language'],
            route_queue=row['route_queue'],
            priority=row['priority'],
            created_at=row['created_at'],
            last_active_at=row['last_active_at'],
            closed_at=row['closed_at'],
            metadata=row['metadata']
        )
    
    async def get_session(self, session_id: str) -> Session:
        """获取会话详情"""
        db = get_database()
        
        query = "SELECT * FROM sessions WHERE session_id = $1"
        row = await db.fetchrow(query, session_id)
        
        if not row:
            raise SessionNotFoundException(f"Session {session_id} not found")
        
        return Session(
            session_id=row['session_id'],
            customer_id=row['customer_id'],
            channel=row['channel'],
            status=SessionStatus(row['status']),
            language=row['language'],
            route_queue=row['route_queue'],
            priority=row['priority'],
            created_at=row['created_at'],
            last_active_at=row['last_active_at'],
            closed_at=row['closed_at'],
            metadata=row['metadata']
        )
    
    async def update_session_status(
        self,
        session_id: str,
        new_status: SessionStatus,
        reason: Optional[str] = None
    ) -> Session:
        """更新会话状态"""
        db = get_database()
        
        # 更新会话状态
        query = """
            UPDATE sessions
            SET status = $1, last_active_at = $2
            WHERE session_id = $3
            RETURNING *
        """
        
        now = datetime.utcnow()
        row = await db.fetchrow(query, new_status.value, now, session_id)
        
        if not row:
            raise SessionNotFoundException(f"Session {session_id} not found")
        
        logger.info(
            "Session status updated",
            session_id=session_id,
            new_status=new_status.value,
            reason=reason
        )
        
        return Session(
            session_id=row['session_id'],
            customer_id=row['customer_id'],
            channel=row['channel'],
            status=SessionStatus(row['status']),
            language=row['language'],
            route_queue=row['route_queue'],
            priority=row['priority'],
            created_at=row['created_at'],
            last_active_at=row['last_active_at'],
            closed_at=row['closed_at'],
            metadata=row['metadata']
        )
    
    async def close_session(
        self,
        session_id: str,
        reason: Optional[str] = None
    ) -> Session:
        """关闭会话"""
        db = get_database()
        
        query = """
            UPDATE sessions
            SET status = $1, closed_at = $2, last_active_at = $3
            WHERE session_id = $4
            RETURNING *
        """
        
        now = datetime.utcnow()
        row = await db.fetchrow(
            query,
            SessionStatus.CLOSED.value,
            now,
            now,
            session_id
        )
        
        if not row:
            raise SessionNotFoundException(f"Session {session_id} not found")
        
        logger.info("Session closed", session_id=session_id, reason=reason)
        
        return Session(
            session_id=row['session_id'],
            customer_id=row['customer_id'],
            channel=row['channel'],
            status=SessionStatus(row['status']),
            language=row['language'],
            route_queue=row['route_queue'],
            priority=row['priority'],
            created_at=row['created_at'],
            last_active_at=row['last_active_at'],
            closed_at=row['closed_at'],
            metadata=row['metadata']
        )
    
    async def get_active_sessions(
        self,
        customer_id: Optional[str] = None,
        limit: int = 100
    ) -> List[Session]:
        """获取活跃会话列表"""
        db = get_database()
        
        if customer_id:
            query = """
                SELECT * FROM sessions
                WHERE customer_id = $1 AND status != $2
                ORDER BY last_active_at DESC
                LIMIT $3
            """
            rows = await db.fetch(query, customer_id, SessionStatus.CLOSED.value, limit)
        else:
            query = """
                SELECT * FROM sessions
                WHERE status != $1
                ORDER BY last_active_at DESC
                LIMIT $2
            """
            rows = await db.fetch(query, SessionStatus.CLOSED.value, limit)
        
        return [
            Session(
                session_id=row['session_id'],
                customer_id=row['customer_id'],
                channel=row['channel'],
                status=SessionStatus(row['status']),
                language=row['language'],
                route_queue=row['route_queue'],
                priority=row['priority'],
                created_at=row['created_at'],
                last_active_at=row['last_active_at'],
                closed_at=row['closed_at'],
                metadata=row['metadata']
            )
            for row in rows
        ]
    
    async def update_last_active(self, session_id: str):
        """更新最后活跃时间"""
        db = get_database()
        
        query = """
            UPDATE sessions
            SET last_active_at = $1
            WHERE session_id = $2
        """
        
        await db.execute(query, datetime.utcnow(), session_id)
