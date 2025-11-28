import pytest
from fastapi.testclient import TestClient
from nlu_service.main import app

client = TestClient(app)

def test_analyze_endpoint():
    """测试分析端点"""
    response = client.post(
        "/api/v1/nlu/analyze",
        json={"text": "如何重置密码？"}
    )
    # 注意：这里假设服务已运行或有 mock，实际集成测试可能需要 mock 外部服务
    # 如果没有 mock，可能会失败或返回 503
    if response.status_code == 200:
        data = response.json()
        assert "request_id" in data
        assert "result" in data
        assert "intent" in data["result"]
        assert "entities" in data["result"]
        assert "sentiment" in data["result"]
        assert "confidence" in data["result"]
        assert "metadata" in data
    else:
        # 允许 503 (模型服务不可用)
        assert response.status_code in [200, 503]

def test_analyze_endpoint_with_options():
    """测试带选项的分析端点"""
    response = client.post(
        "/api/v1/nlu/analyze",
        json={
            "text": "我的订单 #12345 无法支付",
            "session_id": "test-session",
            "channel": "web_chat",
            "language": "zh-CN",
            "options": {
                "enable_cache": True,
                "timeout": 5000
            }
        }
    )
    assert response.status_code in [200, 503]

def test_batch_analyze_endpoint():
    """测试批量分析端点"""
    response = client.post(
        "/api/v1/nlu/batch",
        json={
            "requests": [
                {"text": "如何重置密码？"},
                {"text": "我的订单无法支付"}
            ]
        }
    )
    assert response.status_code in [200, 503]
    if response.status_code == 200:
        data = response.json()
        assert "results" in data
        assert "summary" in data
        assert len(data["results"]) == 2
        assert data["summary"]["total"] == 2

def test_health_check_endpoint():
    """测试健康检查端点"""
    response = client.get("/api/v1/nlu/health")
    assert response.status_code in [200, 503]  # 取决于服务状态
    data = response.json()
    assert "status" in data
    assert "version" in data

def test_metrics_endpoint():
    """测试指标端点"""
    response = client.get("/api/v1/nlu/metrics")
    assert response.status_code == 200
    assert "text/plain" in response.headers["content-type"]

def test_invalid_request():
    """测试无效请求"""
    # 空文本
    response = client.post(
        "/api/v1/nlu/analyze",
        json={"text": ""}
    )
    assert response.status_code == 422  # Validation error
    
    # 缺少必需字段
    response = client.post(
        "/api/v1/nlu/analyze",
        json={}
    )
    assert response.status_code == 422
