"""数据库连接管理"""

from common_utils.database import Database
from conversation_manager.core.config import get_settings

# 全局数据库实例
db: Database = None


async def init_database() -> Database:
    """初始化数据库连接池"""
    global db
    settings = get_settings()
    
    db = Database(
        database_url=settings.DATABASE_URL,
        min_size=settings.DB_POOL_SIZE,
        max_size=settings.DB_POOL_SIZE + settings.DB_MAX_OVERFLOW
    )
    
    await db.connect()
    return db


async def close_database():
    """关闭数据库连接池"""
    global db
    if db:
        await db.close()


def get_database() -> Database:
    """获取数据库实例"""
    if db is None:
        raise RuntimeError("Database not initialized. Call init_database() first.")
    return db
