from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import time
import uvicorn
import logging
import os
from .routers import receiver

# 配置
APP_NAME = "Event Receiver Service"
APP_VERSION = "1.0.0"
DEBUG = bool(os.getenv("DEBUG", False))
PORT = int(os.getenv("PORT", 8002))
HOST = os.getenv("HOST", "0.0.0.0")
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

# 设置日志
logging.basicConfig(level=getattr(logging, LOG_LEVEL))
logger = logging.getLogger("event_receiver")

# 创建FastAPI应用
app = FastAPI(
    title=APP_NAME,
    version=APP_VERSION,
    description="事件接收服务 - 模拟下游业务系统接收和处理事件数据"
)

# 添加CORS中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# 请求处理时间中间件
@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    response.headers["X-Process-Time"] = str(process_time)
    return response


# 全局异常处理
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Global exception: {str(exc)}")
    return JSONResponse(
        status_code=500,
        content={"success": False, "message": "Internal server error", "error": str(exc)}
    )


# 注册路由
app.include_router(receiver.router, prefix="/api/v1", tags=["receiver"])


@app.get("/")
async def root():
    """根路径"""
    return {
        "service": APP_NAME,
        "version": APP_VERSION,
        "status": "running",
        "description": "Event receiver service for processing fused events",
        "endpoints": {
            "receive": "/api/v1/receive",
            "events": "/api/v1/events",
            "statistics": "/api/v1/statistics",
            "health": "/health"
        }
    }


@app.get("/health")
async def health_check():
    """健康检查"""
    return {
        "status": "healthy",
        "timestamp": "2025-09-27T16:15:00",
        "service": "event-receiver",
        "version": APP_VERSION
    }


@app.on_event("startup")
async def startup_event():
    """应用启动事件"""
    logger.info(f"Starting {APP_NAME} v{APP_VERSION}")
    logger.info(f"Debug mode: {DEBUG}")


@app.on_event("shutdown")
async def shutdown_event():
    """应用关闭事件"""
    logger.info(f"Shutting down {APP_NAME}")


if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host=HOST,
        port=PORT,
        reload=DEBUG,
        log_level=LOG_LEVEL.lower()
    )