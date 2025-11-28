"""会话快照数据访问层"""

from datetime import datetime
from typing import Dict, Any, Optional
import structlog
from conversation_manager.db.database import get_database
from conversation_manager.core.models import SessionSnapshot

logger = structlog.get_logger()


class SnapshotRepository:
    """会话快照数据访问对象"""
    
    async def create_snapshot(
        self,
        snapshot_id: str,
        session_id: str,
        snapshot_data: Dict[str, Any],
        format: str = "json",
        created_by: Optional[str] = None
    ) -> SessionSnapshot:
        """创建会话快照"""
        db = get_database()
        
        query = """
            INSERT INTO session_snapshots (
                snapshot_id, session_id, snapshot_data,
                format, created_at, created_by
            )
            VALUES ($1, $2, $3, $4, $5, $6)
            RETURNING *
        """
        
        now = datetime.utcnow()
        
        row = await db.fetchrow(
            query,
            snapshot_id,
            session_id,
            snapshot_data,
            format,
            now,
            created_by
        )
        
        logger.info(
            "Session snapshot created",
            snapshot_id=snapshot_id,
            session_id=session_id,
            format=format
        )
        
        return SessionSnapshot(
            snapshot_id=row['snapshot_id'],
            session_id=row['session_id'],
            snapshot_data=row['snapshot_data'],
            format=row['format'],
            created_at=row['created_at'],
            created_by=row['created_by']
        )
    
    async def get_snapshot(self, snapshot_id: str) -> Optional[SessionSnapshot]:
        """获取会话快照"""
        db = get_database()
        
        query = "SELECT * FROM session_snapshots WHERE snapshot_id = $1"
        row = await db.fetchrow(query, snapshot_id)
        
        if not row:
            return None
        
        return SessionSnapshot(
            snapshot_id=row['snapshot_id'],
            session_id=row['session_id'],
            snapshot_data=row['snapshot_data'],
            format=row['format'],
            created_at=row['created_at'],
            created_by=row['created_by']
        )
    
    async def get_latest_snapshot(self, session_id: str) -> Optional[SessionSnapshot]:
        """获取会话的最新快照"""
        db = get_database()
        
        query = """
            SELECT * FROM session_snapshots
            WHERE session_id = $1
            ORDER BY created_at DESC
            LIMIT 1
        """
        
        row = await db.fetchrow(query, session_id)
        
        if not row:
            return None
        
        return SessionSnapshot(
            snapshot_id=row['snapshot_id'],
            session_id=row['session_id'],
            snapshot_data=row['snapshot_data'],
            format=row['format'],
            created_at=row['created_at'],
            created_by=row['created_by']
        )
