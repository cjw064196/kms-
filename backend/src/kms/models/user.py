from sqlalchemy import Column, Integer, String, Boolean, Text, ForeignKey
from sqlalchemy.orm import relationship
from kms.models.base import BaseModel


class User(BaseModel):
    """用户模型"""
    __tablename__ = "users"

    username = Column(String(50), unique=True, nullable=False, index=True)
    email = Column(String(100), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    full_name = Column(String(100))
    role = Column(String(20), default="member", nullable=False)  # admin, member
    is_active = Column(Boolean, default=True, nullable=False)
    avatar_url = Column(String(255))

    # 基础关联关系（避免循环依赖）
    team_memberships = relationship("UserTeam", back_populates="user")

    def __repr__(self) -> str:
        return f"<User(id={self.id}, username='{self.username}', email='{self.email}')>"


class Organization(BaseModel):
    """组织模型"""
    __tablename__ = "organizations"

    name = Column(String(100), nullable=False)
    description = Column(Text)
    created_by = Column(Integer, ForeignKey("users.id"), nullable=False)

    # 关联关系
    creator = relationship("User", foreign_keys=[created_by])
    teams = relationship("Team", back_populates="organization")

    def __repr__(self) -> str:
        return f"<Organization(id={self.id}, name='{self.name}')>"


class Team(BaseModel):
    """团队模型"""
    __tablename__ = "teams"

    name = Column(String(100), nullable=False)
    description = Column(Text)
    organization_id = Column(Integer, ForeignKey("organizations.id"), nullable=False)
    created_by = Column(Integer, ForeignKey("users.id"), nullable=False)

    # 关联关系
    organization = relationship("Organization", back_populates="teams")
    creator = relationship("User", foreign_keys=[created_by])
    members = relationship("UserTeam", back_populates="team")

    def __repr__(self) -> str:
        return f"<Team(id={self.id}, name='{self.name}')>"


class UserTeam(BaseModel):
    """用户团队关联模型"""
    __tablename__ = "user_teams"

    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    team_id = Column(Integer, ForeignKey("teams.id"), nullable=False)
    role = Column(String(20), default="member", nullable=False)  # admin, member

    # 关联关系
    user = relationship("User")
    team = relationship("Team", back_populates="members")

    def __repr__(self) -> str:
        return f"<UserTeam(user_id={self.user_id}, team_id={self.team_id}, role='{self.role}')>"