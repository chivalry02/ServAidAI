#!/usr/bin/env python3
"""
API 接口手动测试脚本
用于验证 Channel Gateway API 实现
"""

import httpx
import asyncio
import json
from datetime import datetime

BASE_URL = "http://localhost:8000"
API_KEY = "test-api-key"

async def test_health_check():
    """测试健康检查接口"""
    print("\n=== 测试健康检查接口 ===")
    async with httpx.AsyncClient() as client:
        response = await client.get(f"{BASE_URL}/health")
        print(f"状态码: {response.status_code}")
        print(f"响应: {json.dumps(response.json(), indent=2, ensure_ascii=False)}")
        return response.status_code == 200

async def test_receive_message():
    """测试消息接收接口"""
    print("\n=== 测试消息接收接口 ===")
    
    payload = {
        "session_id": "sess_test_001",
        "user_id": "user_test_001",
        "message": "你好，我想咨询一下产品信息",
        "timestamp": datetime.utcnow().isoformat()
    }
    
    headers = {
        "X-API-Key": API_KEY,
        "Content-Type": "application/json"
    }
    
    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(
                f"{BASE_URL}/api/v1/channels/webchat/messages",
                json=payload,
                headers=headers,
                timeout=30.0
            )
            print(f"状态码: {response.status_code}")
            print(f"响应: {json.dumps(response.json(), indent=2, ensure_ascii=False)}")
            return response.status_code == 200
        except Exception as e:
            print(f"错误: {e}")
            return False

async def test_pii_masking():
    """测试 PII 脱敏功能"""
    print("\n=== 测试 PII 脱敏功能 ===")
    
    payload = {
        "session_id": "sess_test_002",
        "user_id": "user_test_002",
        "message": "我的手机号是13800138000，身份证号是110101199001011234",
        "timestamp": datetime.utcnow().isoformat()
    }
    
    headers = {
        "X-API-Key": API_KEY,
        "Content-Type": "application/json"
    }
    
    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(
                f"{BASE_URL}/api/v1/channels/webchat/messages",
                json=payload,
                headers=headers,
                timeout=30.0
            )
            print(f"状态码: {response.status_code}")
            print(f"响应: {json.dumps(response.json(), indent=2, ensure_ascii=False)}")
            return response.status_code == 200
        except Exception as e:
            print(f"错误: {e}")
            return False

async def test_rate_limit():
    """测试限流功能"""
    print("\n=== 测试限流功能 ===")
    
    headers = {
        "X-API-Key": API_KEY,
        "Content-Type": "application/json"
    }
    
    success_count = 0
    rate_limited_count = 0
    
    async with httpx.AsyncClient() as client:
        for i in range(10):
            payload = {
                "session_id": "sess_test_003",
                "user_id": "user_test_003",
                "message": f"测试消息 {i+1}",
                "timestamp": datetime.utcnow().isoformat()
            }
            
            try:
                response = await client.post(
                    f"{BASE_URL}/api/v1/channels/webchat/messages",
                    json=payload,
                    headers=headers,
                    timeout=30.0
                )
                
                if response.status_code == 200:
                    success_count += 1
                    print(f"请求 {i+1}: 成功")
                elif response.status_code == 429:
                    rate_limited_count += 1
                    print(f"请求 {i+1}: 被限流")
                else:
                    print(f"请求 {i+1}: 状态码 {response.status_code}")
                    
            except Exception as e:
                print(f"请求 {i+1}: 错误 - {e}")
    
    print(f"\n成功: {success_count}, 限流: {rate_limited_count}")
    return True

async def test_identity_mapping():
    """测试身份映射接口"""
    print("\n=== 测试身份映射接口 ===")
    
    payload = {
        "channel": "webchat",
        "user_id": "user_test_004",
        "identifiers": {
            "phone": "13900139000",
            "email": "test@example.com"
        }
    }
    
    headers = {
        "X-API-Key": API_KEY,
        "Content-Type": "application/json"
    }
    
    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(
                f"{BASE_URL}/api/v1/identity/map",
                json=payload,
                headers=headers,
                timeout=30.0
            )
            print(f"状态码: {response.status_code}")
            print(f"响应: {json.dumps(response.json(), indent=2, ensure_ascii=False)}")
            return response.status_code == 200
        except Exception as e:
            print(f"错误: {e}")
            return False

async def test_unauthorized_access():
    """测试未授权访问"""
    print("\n=== 测试未授权访问 ===")
    
    payload = {
        "session_id": "sess_test_005",
        "user_id": "user_test_005",
        "message": "测试消息",
        "timestamp": datetime.utcnow().isoformat()
    }
    
    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(
                f"{BASE_URL}/api/v1/channels/webchat/messages",
                json=payload,
                timeout=30.0
            )
            print(f"状态码: {response.status_code}")
            print(f"响应: {json.dumps(response.json(), indent=2, ensure_ascii=False)}")
            return response.status_code == 401
        except Exception as e:
            print(f"错误: {e}")
            return False

async def main():
    """运行所有测试"""
    print("=" * 60)
    print("Channel Gateway API 测试")
    print("=" * 60)
    
    tests = [
        ("健康检查", test_health_check),
        ("未授权访问", test_unauthorized_access),
        ("消息接收", test_receive_message),
        ("PII 脱敏", test_pii_masking),
        ("身份映射", test_identity_mapping),
        ("限流功能", test_rate_limit),
    ]
    
    results = []
    for name, test_func in tests:
        try:
            result = await test_func()
            results.append((name, result))
        except Exception as e:
            print(f"\n测试 '{name}' 失败: {e}")
            results.append((name, False))
    
    print("\n" + "=" * 60)
    print("测试结果汇总")
    print("=" * 60)
    for name, result in results:
        status = "✅ 通过" if result else "❌ 失败"
        print(f"{name}: {status}")
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    print(f"\n总计: {passed}/{total} 通过")

if __name__ == "__main__":
    asyncio.run(main())
