from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from contextlib import asynccontextmanager
import time
from channel_gateway.core.logging import logger
from channel_gateway.config import settings
from channel_gateway.api.v1.routes import router as v1_router
from channel_gateway.core.database import init_db, close_db
from channel_gateway.core.metrics import setup_metrics

@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    # 启动时执行
    logger.info("Starting Channel Gateway", version=settings.APP_VERSION)
    await init_db()
    yield
    # 关闭时执行
    logger.info("Shutting down Channel Gateway")
    await close_db()

# 创建 FastAPI 应用
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="SaaS 客服智能 Agent - 渠道接入层",
    lifespan=lifespan,
)

# 设置 Prometheus 监控
setup_metrics(app)

# CORS 中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境应配置具体域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 请求日志中间件
@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    logger.info(
        "Request processed",
        method=request.method,
        path=request.url.path,
        status_code=response.status_code,
        process_time=process_time,
    )
    return response

# 异常处理
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    logger.warning("Validation error", errors=exc.errors(), path=request.url.path)
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={
            "success": False,
            "error": {
                "code": "VALIDATION_ERROR",
                "message": "请求参数验证失败",
                "details": {"errors": exc.errors()}
            }
        },
    )

@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    logger.error("Unhandled exception", exc_info=exc, path=request.url.path)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "success": False,
            "error": {
                "code": "INTERNAL_ERROR",
                "message": "服务器内部错误"
            }
        },
    )

# 注册路由
app.include_router(v1_router, prefix="/api/v1")

# 健康检查
@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "service": "channel-gateway",
        "version": settings.APP_VERSION,
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "channel_gateway.main:app",
        host=settings.SERVER_HOST,
        port=settings.SERVER_PORT,
        reload=settings.DEBUG,
    )
