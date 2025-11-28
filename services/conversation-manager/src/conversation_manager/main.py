"""FastAPI 应用主入口"""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import PlainTextResponse
import structlog
from prometheus_client import generate_latest, CONTENT_TYPE_LATEST

from conversation_manager.core.config import get_settings
from conversation_manager.db import init_database, close_database, get_db_pool
from common_utils.logging import configure_logging
from conversation_manager.monitoring.logging import setup_operation_logging

# 配置日志
settings = get_settings()
logger = configure_logging(
    log_level=settings.LOG_LEVEL,
    log_format=settings.LOG_FORMAT
)

# 设置操作日志
setup_operation_logging()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    # 启动时初始化
    logger.info("Starting Conversation Manager service", version=settings.APP_VERSION)
    
    try:
        # 初始化数据库连接
        await init_database()
        logger.info("Database initialized successfully")
        
        yield
        
    finally:
        # 关闭时清理
        logger.info("Shutting down Conversation Manager service")
        await close_database()
        logger.info("Database connection closed")


# 创建 FastAPI 应用
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="对话与会话管理服务 - 维护会话状态、管理对话上下文、追踪多轮对话历史",
    lifespan=lifespan
)

# 配置 CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境应配置具体域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册 API 路由
from conversation_manager.api.v1.routes import router as v1_router
app.include_router(v1_router)


@app.get("/")
async def root():
    """根路径"""
    return {
        "service": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "running"
    }


@app.get("/health")
async def health_check():
    """健康检查 - 检查服务和数据库状态"""
    db_healthy = False
    
    try:
        pool = await get_db_pool()
        async with pool.acquire() as conn:
            await conn.fetchval("SELECT 1")
        db_healthy = True
    except Exception as e:
        logger.error("Database health check failed", error=str(e))
    
    status = "healthy" if db_healthy else "unhealthy"
    
    return {
        "status": status,
        "service": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "database": "connected" if db_healthy else "disconnected"
    }


@app.get("/ready")
async def readiness_check():
    """就绪检查 - 检查服务是否准备好接收请求"""
    try:
        pool = await get_db_pool()
        async with pool.acquire() as conn:
            await conn.fetchval("SELECT 1")
        
        return {
            "status": "ready",
            "service": settings.APP_NAME
        }
    except Exception as e:
        logger.error("Readiness check failed", error=str(e))
        return {
            "status": "not_ready",
            "service": settings.APP_NAME,
            "error": str(e)
        }


@app.get("/live")
async def liveness_check():
    """存活检查 - 检查服务是否存活"""
    return {
        "status": "alive",
        "service": settings.APP_NAME
    }


@app.get("/metrics", response_class=PlainTextResponse)
async def metrics():
    """Prometheus指标端点"""
    return generate_latest()


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "conversation_manager.main:app",
        host=settings.SERVER_HOST,
        port=settings.SERVER_PORT,
        reload=settings.DEBUG,
        log_level=settings.LOG_LEVEL.lower()
    )

