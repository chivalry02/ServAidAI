import pytest
from httpx import AsyncClient
from channel_gateway.main import app

@pytest.mark.asyncio
async def test_health_check():
    """测试健康检查接口"""
    async with AsyncClient(app=app, base_url="http://test") as ac:
        response = await ac.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["service"] == "channel-gateway"
    assert "version" in data

@pytest.mark.asyncio
async def test_ping():
    """测试 ping 接口"""
    async with AsyncClient(app=app, base_url="http://test") as ac:
        response = await ac.get("/api/v1/ping")
    assert response.status_code == 200
    assert response.json()["message"] == "pong"
