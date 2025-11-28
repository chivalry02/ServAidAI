"""缓存管理器 - 使用PostgreSQL实现缓存功能"""

import json
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
import structlog

from conversation_manager.db.database import get_db_pool
from conversation_manager.core.models import ConversationContext

logger = structlog.get_logger(__name__)


class CacheManager:
    """缓存管理器 - 基于PostgreSQL实现"""
    
    def __init__(self):
        """初始化缓存管理器"""
        self.pool = None
    
    async def initialize(self):
        """初始化数据库连接池"""
        self.pool = await get_db_pool()
        await self._create_cache_table()
    
    async def _create_cache_table(self):
        """创建缓存表(如果不存在)"""
        create_table_sql = """
        CREATE TABLE IF NOT EXISTS cache_store (
            cache_key VARCHAR(255) PRIMARY KEY,
            cache_value JSONB NOT NULL,
            cache_type VARCHAR(50) NOT NULL,
            created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
            expires_at TIMESTAMP NOT NULL,
            metadata JSONB
        );
        
        CREATE INDEX IF NOT EXISTS idx_cache_expires_at ON cache_store(expires_at);
        CREATE INDEX IF NOT EXISTS idx_cache_type ON cache_store(cache_type);
        """
        
        async with self.pool.acquire() as conn:
            await conn.execute(create_table_sql)
            logger.info("Cache table initialized")
    
    def _generate_session_cache_key(self, session_id: str) -> str:
        """生成会话缓存键"""
        return f"session:state:{session_id}"
    
    def _generate_context_cache_key(self, session_id: str) -> str:
        """生成上下文缓存键"""
        return f"session:context:{session_id}"
    
    async def cache_session_state(
        self,
        session_id: str,
        state: Dict[str, Any],
        ttl: int = 86400  # 24小时
    ) -> bool:
        """
        缓存会话状态
        
        Args:
            session_id: 会话ID
            state: 会话状态数据
            ttl: 过期时间(秒),默认24小时
            
        Returns:
            是否缓存成功
        """
        cache_key = self._generate_session_cache_key(session_id)
        expires_at = datetime.now() + timedelta(seconds=ttl)
        
        try:
            async with self.pool.acquire() as conn:
                await conn.execute(
                    """
                    INSERT INTO cache_store (cache_key, cache_value, cache_type, expires_at)
                    VALUES ($1, $2, $3, $4)
                    ON CONFLICT (cache_key) 
                    DO UPDATE SET 
                        cache_value = EXCLUDED.cache_value,
                        created_at = CURRENT_TIMESTAMP,
                        expires_at = EXCLUDED.expires_at
                    """,
                    cache_key,
                    json.dumps(state),
                    "session_state",
                    expires_at
                )
            
            logger.debug(
                "Session state cached",
                session_id=session_id,
                ttl=ttl
            )
            return True
            
        except Exception as e:
            logger.error(
                "Failed to cache session state",
                session_id=session_id,
                error=str(e)
            )
            return False
    
    async def get_cached_session_state(
        self,
        session_id: str
    ) -> Optional[Dict[str, Any]]:
        """
        获取缓存的会话状态
        
        Args:
            session_id: 会话ID
            
        Returns:
            会话状态数据,如果不存在或已过期则返回None
        """
        cache_key = self._generate_session_cache_key(session_id)
        
        try:
            async with self.pool.acquire() as conn:
                row = await conn.fetchrow(
                    """
                    SELECT cache_value, expires_at
                    FROM cache_store
                    WHERE cache_key = $1 AND expires_at > CURRENT_TIMESTAMP
                    """,
                    cache_key
                )
                
                if row:
                    logger.debug(
                        "Session state cache hit",
                        session_id=session_id
                    )
                    return json.loads(row["cache_value"])
                else:
                    logger.debug(
                        "Session state cache miss",
                        session_id=session_id
                    )
                    return None
                    
        except Exception as e:
            logger.error(
                "Failed to get cached session state",
                session_id=session_id,
                error=str(e)
            )
            return None
    
    async def cache_context(
        self,
        session_id: str,
        context: Dict[str, Any],
        ttl: int = 3600  # 1小时
    ) -> bool:
        """
        缓存会话上下文
        
        Args:
            session_id: 会话ID
            context: 上下文数据
            ttl: 过期时间(秒),默认1小时
            
        Returns:
            是否缓存成功
        """
        cache_key = self._generate_context_cache_key(session_id)
        expires_at = datetime.now() + timedelta(seconds=ttl)
        
        try:
            async with self.pool.acquire() as conn:
                await conn.execute(
                    """
                    INSERT INTO cache_store (cache_key, cache_value, cache_type, expires_at)
                    VALUES ($1, $2, $3, $4)
                    ON CONFLICT (cache_key) 
                    DO UPDATE SET 
                        cache_value = EXCLUDED.cache_value,
                        created_at = CURRENT_TIMESTAMP,
                        expires_at = EXCLUDED.expires_at
                    """,
                    cache_key,
                    json.dumps(context),
                    "context",
                    expires_at
                )
            
            logger.debug(
                "Context cached",
                session_id=session_id,
                ttl=ttl
            )
            return True
            
        except Exception as e:
            logger.error(
                "Failed to cache context",
                session_id=session_id,
                error=str(e)
            )
            return False
    
    async def get_cached_context(
        self,
        session_id: str
    ) -> Optional[Dict[str, Any]]:
        """
        获取缓存的上下文
        
        Args:
            session_id: 会话ID
            
        Returns:
            上下文数据,如果不存在或已过期则返回None
        """
        cache_key = self._generate_context_cache_key(session_id)
        
        try:
            async with self.pool.acquire() as conn:
                row = await conn.fetchrow(
                    """
                    SELECT cache_value, expires_at
                    FROM cache_store
                    WHERE cache_key = $1 AND expires_at > CURRENT_TIMESTAMP
                    """,
                    cache_key
                )
                
                if row:
                    logger.debug(
                        "Context cache hit",
                        session_id=session_id
                    )
                    return json.loads(row["cache_value"])
                else:
                    logger.debug(
                        "Context cache miss",
                        session_id=session_id
                    )
                    return None
                    
        except Exception as e:
            logger.error(
                "Failed to get cached context",
                session_id=session_id,
                error=str(e)
            )
            return None
    
    async def invalidate_session_cache(self, session_id: str) -> bool:
        """
        使会话缓存失效
        
        Args:
            session_id: 会话ID
            
        Returns:
            是否成功
        """
        cache_key = self._generate_session_cache_key(session_id)
        
        try:
            async with self.pool.acquire() as conn:
                await conn.execute(
                    "DELETE FROM cache_store WHERE cache_key = $1",
                    cache_key
                )
            
            logger.debug(
                "Session cache invalidated",
                session_id=session_id
            )
            return True
            
        except Exception as e:
            logger.error(
                "Failed to invalidate session cache",
                session_id=session_id,
                error=str(e)
            )
            return False
    
    async def invalidate_context_cache(self, session_id: str) -> bool:
        """
        使上下文缓存失效
        
        Args:
            session_id: 会话ID
            
        Returns:
            是否成功
        """
        cache_key = self._generate_context_cache_key(session_id)
        
        try:
            async with self.pool.acquire() as conn:
                await conn.execute(
                    "DELETE FROM cache_store WHERE cache_key = $1",
                    cache_key
                )
            
            logger.debug(
                "Context cache invalidated",
                session_id=session_id
            )
            return True
            
        except Exception as e:
            logger.error(
                "Failed to invalidate context cache",
                session_id=session_id,
                error=str(e)
            )
            return False
    
    async def cleanup_expired_cache(self) -> int:
        """
        清理过期的缓存
        
        Returns:
            清理的缓存数量
        """
        try:
            async with self.pool.acquire() as conn:
                result = await conn.execute(
                    "DELETE FROM cache_store WHERE expires_at <= CURRENT_TIMESTAMP"
                )
                
                # 从结果中提取删除的行数
                deleted_count = int(result.split()[-1]) if result else 0
                
                logger.info(
                    "Expired cache cleaned up",
                    deleted_count=deleted_count
                )
                return deleted_count
                
        except Exception as e:
            logger.error(
                "Failed to cleanup expired cache",
                error=str(e)
            )
            return 0
    
    async def get_cache_stats(self) -> Dict[str, Any]:
        """
        获取缓存统计信息
        
        Returns:
            缓存统计数据
        """
        try:
            async with self.pool.acquire() as conn:
                stats = await conn.fetchrow(
                    """
                    SELECT 
                        COUNT(*) as total_count,
                        COUNT(*) FILTER (WHERE cache_type = 'session_state') as session_count,
                        COUNT(*) FILTER (WHERE cache_type = 'context') as context_count,
                        COUNT(*) FILTER (WHERE expires_at <= CURRENT_TIMESTAMP) as expired_count
                    FROM cache_store
                    """
                )
                
                return {
                    "total_count": stats["total_count"],
                    "session_count": stats["session_count"],
                    "context_count": stats["context_count"],
                    "expired_count": stats["expired_count"],
                    "active_count": stats["total_count"] - stats["expired_count"]
                }
                
        except Exception as e:
            logger.error(
                "Failed to get cache stats",
                error=str(e)
            )
            return {
                "total_count": 0,
                "session_count": 0,
                "context_count": 0,
                "expired_count": 0,
                "active_count": 0
            }


# 全局缓存管理器实例
_cache_manager: Optional[CacheManager] = None


async def get_cache_manager() -> CacheManager:
    """获取缓存管理器实例"""
    global _cache_manager
    
    if _cache_manager is None:
        _cache_manager = CacheManager()
        await _cache_manager.initialize()
    
    return _cache_manager
