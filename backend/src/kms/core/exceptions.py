from fastapi import HTTPException, status
from typing import Any, Dict, Optional


class KMSException(Exception):
    """KMS基础异常类"""
    def __init__(self, message: str, detail: Optional[Dict[str, Any]] = None):
        self.message = message
        self.detail = detail or {}
        super().__init__(message)


class ValidationError(KMSException):
    """验证错误"""
    pass


class AuthenticationError(KMSException):
    """认证错误"""
    pass


class AuthorizationError(KMSException):
    """授权错误"""
    pass


class NotFoundError(KMSException):
    """资源未找到错误"""
    pass


class ConflictError(KMSException):
    """冲突错误"""
    pass


class DatabaseError(KMSException):
    """数据库错误"""
    pass


class FileUploadError(KMSException):
    """文件上传错误"""
    pass


# HTTP异常映射
def create_http_exception(
    status_code: int,
    message: str,
    detail: Optional[Dict[str, Any]] = None
) -> HTTPException:
    """创建HTTP异常"""
    return HTTPException(
        status_code=status_code,
        detail={
            "message": message,
            "detail": detail or {}
        }
    )


def validation_error(message: str, detail: Optional[Dict[str, Any]] = None) -> HTTPException:
    """创建验证错误异常"""
    return create_http_exception(status.HTTP_422_UNPROCESSABLE_ENTITY, message, detail)


def authentication_error(message: str = "认证失败") -> HTTPException:
    """创建认证错误异常"""
    return create_http_exception(status.HTTP_401_UNAUTHORIZED, message)


def authorization_error(message: str = "权限不足") -> HTTPException:
    """创建授权错误异常"""
    return create_http_exception(status.HTTP_403_FORBIDDEN, message)


def not_found_error(message: str = "资源未找到") -> HTTPException:
    """创建资源未找到异常"""
    return create_http_exception(status.HTTP_404_NOT_FOUND, message)


def conflict_error(message: str = "资源冲突") -> HTTPException:
    """创建冲突错误异常"""
    return create_http_exception(status.HTTP_409_CONFLICT, message)


def internal_server_error(message: str = "服务器内部错误") -> HTTPException:
    """创建服务器内部错误异常"""
    return create_http_exception(status.HTTP_500_INTERNAL_SERVER_ERROR, message)