from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, Any, Dict, List, TypeVar, Generic
from enum import Enum

T = TypeVar('T')


class ResponseStatus(str, Enum):
    """响应状态枚举"""
    SUCCESS = "success"
    ERROR = "error"


class BaseResponse(BaseModel):
    """基础响应模型"""
    success: bool = True
    message: str = "操作成功"
    code: int = 200
    timestamp: datetime = Field(default_factory=datetime.now)


class DataResponse(BaseResponse, Generic[T]):
    """数据响应模型"""
    data: Optional[T] = None


class ListResponse(BaseResponse):
    """列表响应模型"""
    data: List[Any] = []
    total: int = 0
    page: int = 1
    size: int = 20


class ErrorResponse(BaseResponse):
    """错误响应模型"""
    success: bool = False
    message: str = "操作失败"
    detail: Optional[Dict[str, Any]] = None


class PaginationParams(BaseModel):
    """分页参数"""
    page: int = Field(default=1, ge=1, description="页码")
    size: int = Field(default=20, ge=1, le=100, description="每页数量")

    @property
    def offset(self) -> int:
        """计算偏移量"""
        return (self.page - 1) * self.size


class SortParams(BaseModel):
    """排序参数"""
    sort_by: Optional[str] = Field(default=None, description="排序字段")
    sort_order: Optional[str] = Field(default="desc", pattern="^(asc|desc)$", description="排序方向")


class SearchParams(BaseModel):
    """搜索参数"""
    q: Optional[str] = Field(default=None, description="搜索关键词")
    tags: Optional[List[str]] = Field(default=None, description="标签筛选")
    start_date: Optional[datetime] = Field(default=None, description="开始日期")
    end_date: Optional[datetime] = Field(default=None, description="结束日期")


class TimestampMixin(BaseModel):
    """时间戳混入类"""
    created_at: datetime
    updated_at: datetime


class PaginationMeta(BaseModel):
    """分页元信息"""
    page: int
    size: int
    total: int
    pages: int
    has_next: bool
    has_prev: bool


class PaginationResponse(BaseModel):
    """分页响应基类"""
    meta: PaginationMeta
    items: List[Any] = []