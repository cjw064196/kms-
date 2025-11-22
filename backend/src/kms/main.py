from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
import time
import logging

from kms.config.settings import get_settings
from kms.config.logging import setup_logging
from kms.config.database import create_tables
from kms.core.exceptions import KMSException

# 设置日志
setup_logging()
logger = logging.getLogger(__name__)

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    # 启动时执行
    logger.info("🚀 启动 KMS 应用")

    # 创建数据库表
    create_tables()
    logger.info("📊 数据库表初始化完成")

    yield

    # 关闭时执行
    logger.info("🛑 关闭 KMS 应用")


# 创建FastAPI应用
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="团队知识库管理系统",
    lifespan=lifespan,
    docs_url="/api/docs" if settings.debug else None,
    redoc_url="/api/redoc" if settings.debug else None,
)

# CORS中间件配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.get_cors_origins(),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 受信任主机中间件
if not settings.debug:
    app.add_middleware(
        TrustedHostMiddleware,
        allowed_hosts=["*"]  # 生产环境中应该配置具体的域名
    )


@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    """添加请求处理时间中间件"""
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    response.headers["X-Process-Time"] = str(process_time)
    return response


@app.middleware("http")
async def log_requests(request: Request, call_next):
    """请求日志中间件"""
    start_time = time.time()

    # 记录请求信息
    logger.info(f"📥 {request.method} {request.url.path} - {request.client.host if request.client else 'unknown'}")

    response = await call_next(request)

    # 记录响应信息
    process_time = time.time() - start_time
    logger.info(f"📤 {request.method} {request.url.path} - {response.status_code} - {process_time:.4f}s")

    return response


# 全局异常处理器
@app.exception_handler(KMSException)
async def kms_exception_handler(request: Request, exc: KMSException):
    """KMS自定义异常处理器"""
    logger.error(f"KMS异常: {exc.message} - {exc.detail}")
    return JSONResponse(
        status_code=400,
        content={
            "success": False,
            "message": exc.message,
            "detail": exc.detail,
            "timestamp": time.time()
        }
    )


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """HTTP异常处理器"""
    logger.error(f"HTTP异常: {exc.status_code} - {exc.detail}")
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "success": False,
            "message": str(exc.detail),
            "code": exc.status_code,
            "timestamp": time.time()
        }
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """通用异常处理器"""
    logger.error(f"未处理异常: {type(exc).__name__} - {str(exc)}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "success": False,
            "message": "服务器内部错误",
            "code": 500,
            "timestamp": time.time()
        }
    )


# 基础路由
@app.get("/")
async def root():
    """根路径"""
    return {
        "message": f"欢迎使用 {settings.app_name}",
        "version": settings.app_version,
        "environment": settings.environment
    }


@app.get("/api/v1/health")
async def health_check():
    """健康检查"""
    return {
        "status": "healthy",
        "timestamp": time.time(),
        "version": settings.app_version
    }


# TODO: 注册API路由
from kms.api.v1 import auth, documents, tags, teams, search
app.include_router(auth.router, prefix="/api/v1/auth", tags=["认证"])
app.include_router(documents.router, prefix="/api/v1/documents", tags=["文档"])
app.include_router(tags.router, prefix="/api/v1/tags", tags=["标签"])
app.include_router(teams.router, prefix="/api/v1/teams", tags=["团队"])
app.include_router(search.router, prefix="/api/v1/search", tags=["搜索"])
# from kms.api.v1 import users
# app.include_router(users.router, prefix="/api/v1/users", tags=["用户"])

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.debug,
        log_level=settings.log_level.lower()
    )