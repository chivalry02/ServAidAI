from common_utils.database import Database
from channel_gateway.config import settings

# 全局数据库实例
db = Database(
    database_url=settings.DATABASE_URL,
    min_size=5,
    max_size=settings.DATABASE_POOL_SIZE
)

async def init_db():
    """初始化数据库连接"""
    await db.connect()

async def close_db():
    """关闭数据库连接"""
    await db.close()
