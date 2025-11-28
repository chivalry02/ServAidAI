"""API 路由"""
from fastapi import APIRouter, HTTPException, Response
from typing import List
import asyncio
import time
from nlu_service.api.v1.schemas import (
    NLURequest,
    NLUResponse,
    BatchNLURequest,
    BatchNLUResponse
)
from nlu_service.core.nlu_service import NLUService
from nlu_service.core.exceptions import ModelServiceError, ModelTimeoutError
from nlu_service.core.config import get_settings
from prometheus_client import generate_latest, CONTENT_TYPE_LATEST
from common_utils.logging import configure_logging

logger = configure_logging()
router = APIRouter(prefix="/api/v1/nlu", tags=["NLU"])

# 全局 NLU 服务实例
_nlu_service: NLUService = None


def get_nlu_service() -> NLUService:
    """获取 NLU 服务实例(单例)"""
    global _nlu_service
    if _nlu_service is None:
        _nlu_service = NLUService()
    return _nlu_service


@router.post("/analyze", response_model=NLUResponse)
async def analyze_nlu(request: NLURequest):
    """单次 NLU 分析
    
    Args:
        request: NLU 请求
        
    Returns:
        NLU 响应
        
    Raises:
        HTTPException: 处理失败时抛出 HTTP 异常
    """
    try:
        service = get_nlu_service()
        result = await service.analyze(
            text=request.text,
            session_id=request.session_id,
            channel=request.channel,
            language=request.language.value if request.language else None,
            **request.options
        )
        return NLUResponse(**result)
    except ModelTimeoutError as e:
        logger.error("Model timeout", error=str(e))
        raise HTTPException(status_code=504, detail=str(e))
    except ModelServiceError as e:
        logger.error("Model service error", error=str(e))
        raise HTTPException(status_code=503, detail=str(e))
    except Exception as e:
        logger.error("NLU analysis error", error=str(e), exc_info=True)
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@router.post("/batch-analyze", response_model=BatchNLUResponse)
async def batch_analyze_nlu(request: BatchNLURequest):
    """批量 NLU 分析
    
    Args:
        request: 批量 NLU 请求
        
    Returns:
        批量 NLU 响应
        
    Raises:
        HTTPException: 处理失败时抛出 HTTP 异常
    """
    try:
        service = get_nlu_service()
        start_time = time.time()
        
        # 并发执行所有请求
        tasks = [
            service.analyze(
                text=req.text,
                session_id=req.session_id,
                channel=req.channel,
                language=req.language.value if req.language else None,
                **req.options
            )
            for req in request.requests
        ]
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # 处理结果
        success_results = []
        failed_count = 0
        
        for result in results:
            if isinstance(result, Exception):
                failed_count += 1
                logger.error("Batch item failed", error=str(result))
            else:
                success_results.append(NLUResponse(**result))
        
        processing_time = (time.time() - start_time) * 1000
        
        return BatchNLUResponse(
            results=success_results,
            summary={
                "total": len(request.requests),
                "success": len(success_results),
                "failed": failed_count,
                "processing_time_ms": processing_time
            }
        )
    except Exception as e:
        logger.error("Batch NLU analysis error", error=str(e), exc_info=True)
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@router.get("/health")
async def health_check():
    """健康检查
    
    Returns:
        健康状态
    """
    try:
        service = get_nlu_service()
        model_healthy = await service.model_adapter.health_check()
        
        return {
            "status": "healthy" if model_healthy else "degraded",
            "model_service": "healthy" if model_healthy else "unhealthy",
            "timestamp": time.time()
        }
    except Exception as e:
        logger.error("Health check failed", error=str(e))
        return {
            "status": "unhealthy",
            "error": str(e),
            "timestamp": time.time()
        }


# 创建独立的 metrics 路由(不使用 prefix)
metrics_router = APIRouter(tags=["Metrics"])


@metrics_router.get("/metrics")
async def metrics():
    """Prometheus 指标
    
    Returns:
        Prometheus 格式的指标数据
    """
    settings = get_settings()
    if not settings.METRICS_ENABLED:
        raise HTTPException(status_code=404, detail="Metrics disabled")
    
    return Response(
        content=generate_latest(),
        media_type=CONTENT_TYPE_LATEST
    )
