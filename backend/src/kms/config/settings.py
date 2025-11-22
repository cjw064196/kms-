from pydantic_settings import BaseSettings
from functools import lru_cache
from typing import Optional, List
import os

class Settings(BaseSettings):
    # 应用配置
    app_name: str = "KMS"
    app_version: str = "0.1.0"
    debug: bool = False
    environment: str = "development"

    # 安全配置
    secret_key: str
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    refresh_token_expire_days: int = 7

    # 数据库配置
    database_url: str
    database_echo: bool = False

    # Redis配置
    redis_url: str = "redis://localhost:6379/0"

    # 文件上传配置
    upload_dir: str = "storage/uploads"
    max_file_size: int = 100 * 1024 * 1024  # 100MB
    allowed_file_types: str = "application/pdf,application/msword,application/vnd.openxmlformats-officedocument.wordprocessingml.document,text/plain,image/jpeg,image/png"

    # CORS配置
    cors_origins: str = "http://localhost:3000"

    # 邮件配置
    smtp_server: Optional[str] = None
    smtp_port: int = 587
    smtp_username: Optional[str] = None
    smtp_password: Optional[str] = None

    # 日志配置
    log_level: str = "INFO"
    log_format: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"

    # Celery配置
    celery_broker_url: str = "redis://localhost:6379/1"
    celery_result_backend: str = "redis://localhost:6379/2"

    class Config:
        env_file = ".env"
        case_sensitive = False

    def get_allowed_file_types(self) -> List[str]:
        """获取允许的文件类型列表"""
        return [t.strip() for t in self.allowed_file_types.split(",")]

    def get_cors_origins(self) -> List[str]:
        """获取CORS允许的源列表"""
        return [o.strip() for o in self.cors_origins.split(",")]

@lru_cache()
def get_settings() -> Settings:
    return Settings()