from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from enum import Enum

from kms.schemas.common import TimestampMixin, PaginationResponse
from kms.schemas.user import UserBasic
from kms.schemas.tag import TagResponse


class DocumentVisibility(str, Enum):
    """文档可见性枚举"""
    PUBLIC = "public"
    TEAM = "team"
    PRIVATE = "private"


class DocumentStatus(str, Enum):
    """文档状态枚举"""
    ACTIVE = "active"
    ARCHIVED = "archived"
    DELETED = "deleted"


class DocumentBase(BaseModel):
    """文档基础模型"""
    title: str = Field(..., max_length=255, description="文档标题")
    description: Optional[str] = Field(None, description="文档描述")
    content: Optional[str] = Field(None, description="文档内容或摘要")
    team_id: Optional[int] = Field(None, description="所属团队ID")
    visibility: DocumentVisibility = Field(DocumentVisibility.TEAM, description="可见性")
    status: DocumentStatus = Field(DocumentStatus.ACTIVE, description="状态")


class DocumentCreate(DocumentBase):
    """创建文档请求模型"""
    file_path: Optional[str] = Field(None, description="文件路径")
    file_name: Optional[str] = Field(None, description="文件名")
    file_size: Optional[int] = Field(None, description="文件大小")
    mime_type: Optional[str] = Field(None, description="MIME类型")


class DocumentUpdate(BaseModel):
    """更新文档请求模型"""
    title: Optional[str] = Field(None, max_length=255, description="文档标题")
    description: Optional[str] = Field(None, description="文档描述")
    content: Optional[str] = Field(None, description="文档内容或摘要")
    team_id: Optional[int] = Field(None, description="所属团队ID")
    visibility: Optional[DocumentVisibility] = Field(None, description="可见性")
    status: Optional[DocumentStatus] = Field(None, description="状态")


class DocumentResponse(DocumentBase, TimestampMixin):
    """文档响应模型"""
    id: int
    file_path: Optional[str] = None
    file_name: Optional[str] = None
    file_type: Optional[str] = None
    file_size: Optional[int] = None
    mime_type: Optional[str] = None
    uploader_id: int
    download_count: int = 0
    view_count: int = 0

    # 关联数据
    uploader: Optional[UserBasic] = None
    tags: List[TagResponse] = []

    class Config:
        from_attributes = True


class DocumentList(PaginationResponse):
    """文档列表响应模型"""
    items: List[DocumentResponse]


class DocumentUploadResponse(BaseModel):
    """文件上传响应模型"""
    message: str
    file_path: str
    file_name: str
    file_size: int
    mime_type: str
    document_id: Optional[int] = None


class DocumentVersionBase(BaseModel):
    """文档版本基础模型"""
    document_id: int
    version_number: str = Field(..., max_length=20, description="版本号")
    title: str = Field(..., max_length=255, description="版本标题")
    content: Optional[str] = Field(None, description="版本内容")
    changelog: Optional[str] = Field(None, description="变更日志")


class DocumentVersionCreate(DocumentVersionBase):
    """创建文档版本请求模型"""
    pass


class DocumentVersionResponse(DocumentVersionBase, TimestampMixin):
    """文档版本响应模型"""
    id: int
    file_path: Optional[str] = None
    file_size: Optional[int] = None
    created_by: int

    # 关联数据
    creator: Optional[UserBasic] = None

    class Config:
        from_attributes = True


class DocumentSearchFilter(BaseModel):
    """文档搜索过滤条件"""
    query: Optional[str] = Field(None, description="搜索关键词")
    uploader_id: Optional[int] = Field(None, description="上传者ID")
    team_id: Optional[int] = Field(None, description="团队ID")
    visibility: Optional[DocumentVisibility] = Field(None, description="可见性")
    status: Optional[DocumentStatus] = Field(None, description="状态")
    file_type: Optional[str] = Field(None, description="文件类型")
    tag_ids: Optional[List[int]] = Field(None, description="标签ID列表")
    start_date: Optional[datetime] = Field(None, description="开始日期")
    end_date: Optional[datetime] = Field(None, description="结束日期")


class CommentBase(BaseModel):
    """评论基础模型"""
    content: str = Field(..., description="评论内容")
    parent_id: Optional[int] = Field(None, description="父评论ID")


class CommentCreate(CommentBase):
    """创建评论请求模型"""
    document_id: int = Field(..., description="文档ID")


class CommentUpdate(BaseModel):
    """更新评论请求模型"""
    content: str = Field(..., description="评论内容")


class CommentResponse(CommentBase, TimestampMixin):
    """评论响应模型"""
    id: int
    document_id: int
    user_id: int
    is_deleted: bool = False

    # 关联数据
    user: Optional[UserBasic] = None
    replies: List["CommentResponse"] = []

    class Config:
        from_attributes = True


class FavoriteResponse(TimestampMixin):
    """收藏响应模型"""
    id: int
    user_id: int
    document_id: int
    document: Optional[DocumentResponse] = None

    class Config:
        from_attributes = True


class PermissionType(str, Enum):
    """权限类型枚举"""
    READ = "read"
    WRITE = "write"
    ADMIN = "admin"


class PermissionBase(BaseModel):
    """权限基础模型"""
    user_id: int = Field(..., description="用户ID")
    document_id: int = Field(..., description="文档ID")
    permission_type: PermissionType = Field(..., description="权限类型")


class PermissionCreate(PermissionBase):
    """创建权限请求模型"""
    pass


class PermissionUpdate(BaseModel):
    """更新权限请求模型"""
    permission_type: PermissionType = Field(..., description="权限类型")


class PermissionResponse(PermissionBase, TimestampMixin):
    """权限响应模型"""
    id: int
    granted_by: int

    # 关联数据
    user: Optional[UserBasic] = None
    granter: Optional[UserBasic] = None

    class Config:
        from_attributes = True


class DocumentTagsUpdate(BaseModel):
    """文档标签更新请求模型"""
    tag_ids: List[int] = Field(..., description="标签ID列表")


# 解决循环引用
CommentResponse.model_rebuild()