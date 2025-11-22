from sqlalchemy import Column, Integer, String, Boolean, Text, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.ext.associationproxy import association_proxy
from kms.models.base import BaseModel


class Document(BaseModel):
    """文档模型"""
    __tablename__ = "documents"

    title = Column(String(255), nullable=False)
    description = Column(Text)
    content = Column(Text)  # 文档内容或摘要
    file_path = Column(String(500))
    file_name = Column(String(255))
    file_type = Column(String(50))
    file_size = Column(Integer)
    mime_type = Column(String(100))
    uploader_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    team_id = Column(Integer, ForeignKey("teams.id"))
    visibility = Column(String(20), default="team", nullable=False)  # public, team, private
    status = Column(String(20), default="active", nullable=False)  # active, archived, deleted
    download_count = Column(Integer, default=0)
    view_count = Column(Integer, default=0)

    # 关联关系（简化版本）
    uploader = relationship("User", foreign_keys=[uploader_id])
    team = relationship("Team")
    document_tags = relationship("DocumentTag", back_populates="document")
    tags = association_proxy("document_tags", "tag")
    versions = relationship("DocumentVersion", back_populates="document")
    permissions = relationship("Permission", back_populates="document")
    comments = relationship("Comment", back_populates="document")
    favorites = relationship("Favorite", back_populates="document")

    def __repr__(self) -> str:
        return f"<Document(id={self.id}, title='{self.title}')>"


class DocumentVersion(BaseModel):
    """文档版本模型"""
    __tablename__ = "document_versions"

    document_id = Column(Integer, ForeignKey("documents.id"), nullable=False)
    version_number = Column(String(20), nullable=False)
    title = Column(String(255), nullable=False)
    content = Column(Text)
    file_path = Column(String(500))
    file_size = Column(Integer)
    changelog = Column(Text)
    created_by = Column(Integer, ForeignKey("users.id"), nullable=False)

    # 关联关系
    document = relationship("Document", back_populates="versions")
    creator = relationship("User", foreign_keys=[created_by])

    def __repr__(self) -> str:
        return f"<DocumentVersion(id={self.id}, document_id={self.document_id}, version='{self.version_number}')>"


class Tag(BaseModel):
    """标签模型"""
    __tablename__ = "tags"

    name = Column(String(50), nullable=False)
    description = Column(Text)
    color = Column(String(7), default="#1890ff")  # hex color
    created_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    team_id = Column(Integer, ForeignKey("teams.id"))

    # 关联关系（简化版本）
    creator = relationship("User", foreign_keys=[created_by])
    team = relationship("Team")
    documents = relationship("DocumentTag", back_populates="tag")

    def __repr__(self) -> str:
        return f"<Tag(id={self.id}, name='{self.name}')>"


class DocumentTag(BaseModel):
    """文档标签关联模型"""
    __tablename__ = "document_tags"

    document_id = Column(Integer, ForeignKey("documents.id"), nullable=False)
    tag_id = Column(Integer, ForeignKey("tags.id"), nullable=False)

    # 关联关系
    document = relationship("Document", back_populates="document_tags")
    tag = relationship("Tag", back_populates="documents")

    def __repr__(self) -> str:
        return f"<DocumentTag(document_id={self.document_id}, tag_id={self.tag_id})>"


class Permission(BaseModel):
    """权限模型"""
    __tablename__ = "permissions"

    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    document_id = Column(Integer, ForeignKey("documents.id"), nullable=False)
    permission_type = Column(String(20), nullable=False)  # read, write, admin
    granted_by = Column(Integer, ForeignKey("users.id"), nullable=False)

    # 关联关系（简化版本）
    user = relationship("User", foreign_keys=[user_id])
    document = relationship("Document", back_populates="permissions")
    granter = relationship("User", foreign_keys=[granted_by])

    def __repr__(self) -> str:
        return f"<Permission(user_id={self.user_id}, document_id={self.document_id}, type='{self.permission_type}')>"


class Comment(BaseModel):
    """评论模型"""
    __tablename__ = "comments"

    document_id = Column(Integer, ForeignKey("documents.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    parent_id = Column(Integer, ForeignKey("comments.id"))  # 支持回复评论
    content = Column(Text, nullable=False)
    is_deleted = Column(Boolean, default=False)

    # 关联关系（简化版本）
    document = relationship("Document", back_populates="comments")
    user = relationship("User")
    parent = relationship("Comment", remote_side="Comment.id")
    replies = relationship("Comment", back_populates="parent")

    def __repr__(self) -> str:
        return f"<Comment(id={self.id}, document_id={self.document_id}, user_id={self.user_id})>"


class Favorite(BaseModel):
    """收藏模型"""
    __tablename__ = "favorites"

    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    document_id = Column(Integer, ForeignKey("documents.id"), nullable=False)

    # 关联关系（简化版本）
    user = relationship("User")
    document = relationship("Document", back_populates="favorites")

    def __repr__(self) -> str:
        return f"<Favorite(user_id={self.user_id}, document_id={self.document_id})>"


class AuditLog(BaseModel):
    """审计日志模型"""
    __tablename__ = "audit_logs"

    user_id = Column(Integer, ForeignKey("users.id"))
    action = Column(String(50), nullable=False)  # login, upload, download, delete, etc.
    resource_type = Column(String(50))  # document, user, team, etc.
    resource_id = Column(Integer)
    details = Column(Text)  # JSON格式的详细信息
    ip_address = Column(String(45))
    user_agent = Column(Text)

    # 关联关系（简化版本）
    user = relationship("User")

    def __repr__(self) -> str:
        return f"<AuditLog(id={self.id}, action='{self.action}', user_id={self.user_id})>"