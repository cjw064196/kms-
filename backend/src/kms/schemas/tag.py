from pydantic import BaseModel, Field
from typing import Optional, List
from kms.schemas.common import TimestampMixin, PaginationResponse


class TagBase(BaseModel):
    """标签基础模型"""
    name: str = Field(..., max_length=50, description="标签名称")
    description: Optional[str] = Field(None, description="标签描述")
    color: str = Field("#1890ff", pattern="^#[0-9A-Fa-f]{6}$", description="标签颜色(hex格式)")
    team_id: Optional[int] = Field(None, description="所属团队ID")


class TagCreate(TagBase):
    """创建标签请求模型"""
    pass


class TagUpdate(BaseModel):
    """更新标签请求模型"""
    name: Optional[str] = Field(None, max_length=50, description="标签名称")
    description: Optional[str] = Field(None, description="标签描述")
    color: Optional[str] = Field(None, pattern="^#[0-9A-Fa-f]{6}$", description="标签颜色")


class TagResponse(TagBase, TimestampMixin):
    """标签响应模型"""
    id: int
    created_by: int
    document_count: int = 0  # 关联的文档数量

    class Config:
        from_attributes = True


class TagList(PaginationResponse):
    """标签列表响应模型"""
    items: List[TagResponse]