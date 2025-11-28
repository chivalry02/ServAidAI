"""NLU 服务主应用入口"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from nlu_service.api.v1.routes import router as nlu_router, metrics_router
from nlu_service.core.config import get_settings
from common_utils.logging import configure_logging
import uvicorn

# 配置日志
logger = configure_logging()

# 获取配置
settings = get_settings()

# 创建 FastAPI 应用
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="NLU (Natural Language Understanding) 服务",
    docs_url="/docs",
    redoc_url="/redoc"
)

# 配置 CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境应该限制具体域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(nlu_router)
app.include_router(metrics_router)


@app.on_event("startup")
async def startup_event():
    """应用启动事件"""
    logger.info(
        "NLU service starting",
        app_name=settings.APP_NAME,
        version=settings.APP_VERSION,
        port=settings.SERVER_PORT
    )


@app.on_event("shutdown")
async def shutdown_event():
    """应用关闭事件"""
    logger.info("NLU service shutting down")
    
    # 清理资源
    from nlu_service.api.v1.routes import get_nlu_service
    service = get_nlu_service()
    if service:
        await service.close()


@app.get("/")
async def root():
    """根路径"""
    return {
        "service": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "running"
    }


if __name__ == "__main__":
    uvicorn.run(
        "nlu_service.main:app",
        host=settings.SERVER_HOST,
        port=settings.SERVER_PORT,
        reload=settings.DEBUG
    )
