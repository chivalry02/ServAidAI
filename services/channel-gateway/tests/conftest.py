import pytest
import os
from unittest.mock import AsyncMock, MagicMock

# 设置测试环境变量
os.environ["DATABASE_URL"] = "postgresql://test:test@localhost:5432/test"
os.environ["NLU_SERVICE_URL"] = "http://test-nlu:8000"
os.environ["DEEPSEEK_API_KEY"] = "test-key"

@pytest.fixture(scope="session")
def event_loop():
    """创建事件循环"""
    import asyncio
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()

@pytest.fixture(autouse=True)
async def mock_database(monkeypatch):
    """模拟数据库连接"""
    from channel_gateway.core import database
    
    # 创建模拟的数据库实例
    mock_db = MagicMock()
    mock_db.connect = AsyncMock()
    mock_db.close = AsyncMock()
    mock_db.pool = MagicMock()
    
    # 替换全局数据库实例
    monkeypatch.setattr(database, "db", mock_db)
    
    # 模拟 init_db 和 close_db
    async def mock_init_db():
        pass
    
    async def mock_close_db():
        pass
    
    monkeypatch.setattr(database, "init_db", mock_init_db)
    monkeypatch.setattr(database, "close_db", mock_close_db)
