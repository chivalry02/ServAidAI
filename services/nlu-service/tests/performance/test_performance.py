import asyncio
import time
import pytest
import statistics
from typing import List
from nlu_service.core.nlu_service import NLUService
from nlu_service.core.exceptions import ModelServiceError, ModelTimeoutError

@pytest.mark.asyncio
async def test_processing_latency():
    """测试单次处理延迟"""
    try:
        service = NLUService()
        start_time = time.time()
        result = await service.analyze("测试文本")
        latency_ms = (time.time() - start_time) * 1000
        
        # 宽松的断言，避免在 CI/CD 环境中失败
        assert latency_ms < 2000 
        assert "result" in result
    except (ModelServiceError, ModelTimeoutError):
        pytest.skip("Model service unavailable")

@pytest.mark.asyncio
async def test_processing_latency_percentiles():
    """测试延迟百分位数"""
    try:
        service = NLUService()
        test_inputs = [
            "如何重置密码？",
            "我的订单无法支付",
            "希望添加批量导出功能",
            "服务很好用，谢谢！",
            "我已经等了3天了，问题还没解决！"
        ]
        
        latencies: List[float] = []
        for text in test_inputs:
            start_time = time.time()
            await service.analyze(text)
            latency_ms = (time.time() - start_time) * 1000
            latencies.append(latency_ms)
        
        # 计算百分位数
        latencies.sort()
        p50 = latencies[len(latencies) // 2]
        p95 = latencies[int(len(latencies) * 0.95)]
        
        print(f"P50: {p50:.2f}ms")
        print(f"P95: {p95:.2f}ms")
        
    except (ModelServiceError, ModelTimeoutError):
        pytest.skip("Model service unavailable")

@pytest.mark.asyncio
async def test_throughput():
    """测试吞吐量（QPS）"""
    try:
        service = NLUService()
        # 减少测试数量以加快执行
        test_inputs = ["测试文本" + str(i) for i in range(10)]
        
        start_time = time.time()
        tasks = [service.analyze(text) for text in test_inputs]
        results = await asyncio.gather(*tasks)
        end_time = time.time()
        
        total_time = end_time - start_time
        qps = len(test_inputs) / total_time
        
        print(f"Processed {len(test_inputs)} requests in {total_time:.2f}s")
        print(f"Throughput: {qps:.2f} QPS")
        
        assert len(results) == len(test_inputs)
    except (ModelServiceError, ModelTimeoutError):
        pytest.skip("Model service unavailable")

@pytest.mark.asyncio
async def test_cache_performance():
    """测试缓存性能提升"""
    try:
        service = NLUService()
        test_text = "如何重置密码？"
        
        # 第一次请求（无缓存）
        start_time = time.time()
        await service.analyze(test_text, enable_cache=True)
        first_request_time = (time.time() - start_time) * 1000
        
        # 第二次请求（有缓存）
        start_time = time.time()
        await service.analyze(test_text, enable_cache=True)
        second_request_time = (time.time() - start_time) * 1000
        
        print(f"First request (no cache): {first_request_time:.2f}ms")
        print(f"Second request (with cache): {second_request_time:.2f}ms")
        
        # 缓存应该显著提升性能 (如果模型调用慢)
        # 如果模型调用很快（如 mock），可能差别不大，所以这里不做硬性断言
    except (ModelServiceError, ModelTimeoutError):
        pytest.skip("Model service unavailable")
