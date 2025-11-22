from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from kms.schemas.common import TimestampMixin, PaginationResponse


class TeamBase(BaseModel):
    """团队基础模型"""
    name: str = Field(..., max_length=100, description="团队名称")
    description: Optional[str] = Field(None, description="团队描述")
    organization_id: int = Field(..., description="所属组织ID")


class TeamCreate(TeamBase):
    """创建团队请求模型"""
    pass


class TeamUpdate(BaseModel):
    """更新团队请求模型"""
    name: Optional[str] = Field(None, max_length=100, description="团队名称")
    description: Optional[str] = Field(None, description="团队描述")


class TeamMemberRole(str):
    """团队成员角色枚举"""
    OWNER = "owner"      # 团队所有者
    ADMIN = "admin"      # 团队管理员
    MEMBER = "member"    # 普通成员


class TeamMemberBase(BaseModel):
    """团队成员基础模型"""
    user_id: int = Field(..., description="用户ID")
    role: str = Field(TeamMemberRole.MEMBER, description="成员角色")


class TeamMemberAdd(TeamMemberBase):
    """添加团队成员请求模型"""
    pass


class TeamMemberUpdate(BaseModel):
    """更新团队成员请求模型"""
    role: str = Field(..., description="成员角色")


class UserInfo(BaseModel):
    """用户信息简要模型"""
    id: int
    username: str
    email: str
    display_name: Optional[str] = None

    class Config:
        from_attributes = True


class TeamMemberResponse(BaseModel):
    """团队成员响应模型"""
    user_id: int
    role: str
    created_at: datetime
    user: UserInfo

    class Config:
        from_attributes = True


class TeamResponse(TeamBase, TimestampMixin):
    """团队响应模型"""
    id: int
    created_by: int
    member_count: int = 0
    creator: Optional[UserInfo] = None

    class Config:
        from_attributes = True


class TeamDetailResponse(TeamResponse):
    """团队详情响应模型"""
    members: List[TeamMemberResponse] = []


class TeamList(PaginationResponse):
    """团队列表响应模型"""
    items: List[TeamResponse]


class TeamMemberList(PaginationResponse):
    """团队成员列表响应模型"""
    items: List[TeamMemberResponse]


class TeamInviteCreate(BaseModel):
    """团队邀请创建模型"""
    email: str = Field(..., description="邀请邮箱")
    role: str = Field(TeamMemberRole.MEMBER, description="邀请角色")
    message: Optional[str] = Field(None, description="邀请消息")


class TeamInviteResponse(BaseModel):
    """团队邀请响应模型"""
    id: int
    team_id: int
    email: str
    role: str
    message: Optional[str] = None
    status: str  # pending, accepted, declined, expired
    invited_by: int
    created_at: datetime
    expires_at: datetime

    class Config:
        from_attributes = True