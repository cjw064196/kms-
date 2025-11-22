from pydantic import BaseModel, Field, EmailStr
from typing import Optional
from enum import Enum
from kms.schemas.common import TimestampMixin


class UserRole(str, Enum):
    """用户角色枚举"""
    ADMIN = "admin"
    MEMBER = "member"


class UserBase(BaseModel):
    """用户基础模型"""
    username: str = Field(..., max_length=50, description="用户名")
    email: EmailStr = Field(..., description="邮箱")
    full_name: Optional[str] = Field(None, max_length=100, description="全名")
    role: UserRole = Field(UserRole.MEMBER, description="角色")
    is_active: bool = Field(True, description="是否激活")
    avatar_url: Optional[str] = Field(None, max_length=255, description="头像URL")


class UserBasic(BaseModel):
    """用户基础信息（用于关联）"""
    id: int
    username: str
    full_name: Optional[str] = None
    avatar_url: Optional[str] = None

    class Config:
        from_attributes = True


class UserCreate(UserBase):
    """创建用户请求模型"""
    password: str = Field(..., min_length=6, description="密码")


class UserUpdate(BaseModel):
    """更新用户请求模型"""
    full_name: Optional[str] = Field(None, max_length=100, description="全名")
    avatar_url: Optional[str] = Field(None, max_length=255, description="头像URL")


class UserResponse(UserBase, TimestampMixin):
    """用户响应模型"""
    id: int

    class Config:
        from_attributes = True