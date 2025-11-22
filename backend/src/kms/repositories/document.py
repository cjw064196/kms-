from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import and_, or_, func, case

from kms.models.document import Document, DocumentVersion, Tag, DocumentTag, Comment, Favorite, Permission
from kms.models.simple_user import User
from kms.repositories.base import BaseRepository
from kms.schemas.document import DocumentSearchFilter


class DocumentRepository(BaseRepository[Document]):
    """文档仓储类（同步版本）"""

    def __init__(self):
        super().__init__(Document)

    def get_by_id_with_relations(
        self,
        db: Session,
        document_id: int,
        include_relations: List[str] = None
    ) -> Optional[Document]:
        """获取文档详情，包含关联数据"""
        query = db.query(Document).filter(Document.id == document_id)

        # 预加载关联数据
        if include_relations:
            if "uploader" in include_relations:
                query = query.options(joinedload(Document.uploader))
            if "tags" in include_relations:
                query = query.options(joinedload(Document.document_tags).joinedload(DocumentTag.tag))

        return query.first()

    def search_documents(
        self,
        db: Session,
        filters: DocumentSearchFilter,
        skip: int = 0,
        limit: int = 20,
        user_id: Optional[int] = None
    ) -> List[Document]:
        """搜索文档"""
        # 基础查询，包含uploader和标签关联
        query = db.query(Document).options(
            joinedload(Document.uploader),
            joinedload(Document.document_tags).joinedload(DocumentTag.tag)
        )

        if user_id:
            # 包含收藏状态的查询 - 使用LEFT JOIN来获取收藏状态
            favorite_subquery = db.query(
                Favorite.document_id
            ).filter(
                Favorite.user_id == user_id
            ).subquery()

            query = db.query(
                Document,
                case(
                    (favorite_subquery.c.document_id.isnot(None), True),
                    else_=False
                ).label('is_favorited')
            ).options(
                joinedload(Document.uploader),
                joinedload(Document.document_tags).joinedload(DocumentTag.tag)
            ).outerjoin(
                favorite_subquery,
                Document.id == favorite_subquery.c.document_id
            )

        # 构建查询条件
        conditions = []

        # 基础过滤条件
        if filters.uploader_id:
            conditions.append(Document.uploader_id == filters.uploader_id)
        if filters.team_id:
            conditions.append(Document.team_id == filters.team_id)
        if filters.visibility:
            conditions.append(Document.visibility == filters.visibility)
        if filters.status:
            conditions.append(Document.status == filters.status)
        else:
            conditions.append(Document.status != 'deleted')
        if filters.file_type:
            conditions.append(Document.file_type == filters.file_type)
        if filters.start_date:
            conditions.append(Document.created_at >= filters.start_date)
        if filters.end_date:
            conditions.append(Document.created_at <= filters.end_date)

        # 权限过滤（确保用户只能看到有权限的文档）
        if user_id:
            permission_conditions = or_(
                Document.visibility == "public",
                Document.uploader_id == user_id,
            )
            conditions.append(permission_conditions)

        # 关键词搜索
        if filters.query:
            search_conditions = or_(
                Document.title.ilike(f"%{filters.query}%"),
                Document.description.ilike(f"%{filters.query}%"),
                Document.content.ilike(f"%{filters.query}%"),
                Document.file_name.ilike(f"%{filters.query}%")
            )
            conditions.append(search_conditions)

        # 应用所有条件
        if conditions:
            query = query.filter(and_(*conditions))

        # 排序和分页
        query = query.order_by(Document.created_at.desc())
        results = query.offset(skip).limit(limit).all()

        # 处理结果，返回Document对象并设置收藏状态
        documents = []
        for result in results:
            if user_id:
                # 当有用户ID时，结果是(Document, is_favorited)元组
                document, is_favorited = result
                # 将收藏状态设置到document对象上
                document.is_favorited = is_favorited
                documents.append(document)
            else:
                # 如果没有用户ID，result是Document对象
                documents.append(result)

        return documents

    def count_search_documents(
        self,
        db: Session,
        filters: DocumentSearchFilter,
        user_id: Optional[int] = None
    ) -> int:
        """统计搜索结果数量"""
        query = db.query(func.count(Document.id))

        # 构建查询条件（与搜索方法相同）
        conditions = []
        if filters.uploader_id:
            conditions.append(Document.uploader_id == filters.uploader_id)
        if filters.team_id:
            conditions.append(Document.team_id == filters.team_id)
        if filters.visibility:
            conditions.append(Document.visibility == filters.visibility)
        if filters.status:
            conditions.append(Document.status == filters.status)
        else:
            conditions.append(Document.status != 'deleted')
        if filters.file_type:
            conditions.append(Document.file_type == filters.file_type)
        if filters.start_date:
            conditions.append(Document.created_at >= filters.start_date)
        if filters.end_date:
            conditions.append(Document.created_at <= filters.end_date)

        if user_id:
            permission_conditions = or_(
                Document.visibility == "public",
                Document.uploader_id == user_id,
            )
            conditions.append(permission_conditions)

        if filters.query:
            search_conditions = or_(
                Document.title.ilike(f"%{filters.query}%"),
                Document.description.ilike(f"%{filters.query}%"),
                Document.content.ilike(f"%{filters.query}%"),
                Document.file_name.ilike(f"%{filters.query}%")
            )
            conditions.append(search_conditions)

        if conditions:
            query = query.filter(and_(*conditions))

        return query.scalar()

    def update_view_count(self, db: Session, document_id: int) -> bool:
        """更新文档查看次数"""
        document = self.get_by_id(db, document_id)
        if document:
            document.view_count = (document.view_count or 0) + 1
            db.commit()
            return True
        return False

    def update_download_count(self, db: Session, document_id: int) -> bool:
        """更新文档下载次数"""
        document = self.get_by_id(db, document_id)
        if document:
            document.download_count = (document.download_count or 0) + 1
            db.commit()
            return True
        return False

    def get_user_documents(
        self,
        db: Session,
        user_id: int,
        skip: int = 0,
        limit: int = 20
    ) -> List[Dict]:
        """获取用户上传的文档"""
        # 查询用户文档并包含收藏状态
        favorite_subquery = db.query(Favorite.document_id).filter(
            Favorite.user_id == user_id
        ).subquery()

        results = db.query(
            Document,
            case(
                (favorite_subquery.c.document_id.isnot(None), True),
                else_=False
            ).label('is_favorited')
        ).outerjoin(
            favorite_subquery, Document.id == favorite_subquery.c.document_id
        ).filter(
            Document.uploader_id == user_id
        ).order_by(Document.created_at.desc()).offset(skip).limit(limit).all()

        # 处理结果，返回字典列表
        documents = []
        for document, is_favorited in results:
            doc_dict = {
                "id": document.id,
                "title": document.title,
                "description": document.description,
                "content": document.content,
                "file_path": document.file_path,
                "file_name": document.file_name,
                "file_type": document.file_type,
                "file_size": document.file_size,
                "mime_type": document.mime_type,
                "uploader_id": document.uploader_id,
                "team_id": document.team_id,
                "visibility": document.visibility,
                "status": document.status,
                "download_count": document.download_count,
                "view_count": document.view_count,
                "created_at": document.created_at,
                "updated_at": document.updated_at,
                "is_favorited": is_favorited
            }
            documents.append(doc_dict)

        return documents

    def add_document_tag(self, db: Session, document_id: int, tag_id: int) -> bool:
        """为文档添加标签"""
        from kms.models.document import DocumentTag

        # 检查是否已存在该关联
        existing = db.query(DocumentTag).filter(
            DocumentTag.document_id == document_id,
            DocumentTag.tag_id == tag_id
        ).first()

        if existing:
            return True

        # 创建新的关联
        document_tag = DocumentTag(document_id=document_id, tag_id=tag_id)
        db.add(document_tag)
        db.commit()
        return True

    def remove_all_document_tags(self, db: Session, document_id: int) -> bool:
        """删除文档的所有标签"""
        from kms.models.document import DocumentTag

        db.query(DocumentTag).filter(
            DocumentTag.document_id == document_id
        ).delete()
        db.commit()
        return True

    def remove_document_tag(self, db: Session, document_id: int, tag_id: int) -> bool:
        """删除文档的特定标签"""
        from kms.models.document import DocumentTag

        db.query(DocumentTag).filter(
            DocumentTag.document_id == document_id,
            DocumentTag.tag_id == tag_id
        ).delete()
        db.commit()
        return True


class DocumentVersionRepository(BaseRepository[DocumentVersion]):
    """文档版本仓储类"""

    def __init__(self):
        super().__init__(DocumentVersion)

    def get_document_versions(
        self,
        db: Session,
        document_id: int
    ) -> List[DocumentVersion]:
        """获取文档的所有版本"""
        return db.query(DocumentVersion).filter(
            DocumentVersion.document_id == document_id
        ).order_by(DocumentVersion.created_at.desc()).all()

    def get_latest_version(
        self,
        db: Session,
        document_id: int
    ) -> Optional[DocumentVersion]:
        """获取文档的最新版本"""
        return db.query(DocumentVersion).filter(
            DocumentVersion.document_id == document_id
        ).order_by(DocumentVersion.created_at.desc()).first()


class CommentRepository(BaseRepository[Comment]):
    """评论仓储类"""

    def __init__(self):
        super().__init__(Comment)

    def get_document_comments(
        self,
        db: Session,
        document_id: int,
        include_deleted: bool = False
    ) -> List[Comment]:
        """获取文档的所有评论"""
        query = db.query(Comment).filter(Comment.document_id == document_id)

        if not include_deleted:
            query = query.filter(Comment.is_deleted == False)

        return query.order_by(Comment.created_at.asc()).all()


class FavoriteRepository(BaseRepository[Favorite]):
    """收藏仓储类"""

    def __init__(self):
        super().__init__(Favorite)

    def get_user_favorites(
        self,
        db: Session,
        user_id: int,
        skip: int = 0,
        limit: int = 20
    ) -> List[Dict]:
        """获取用户收藏的文档"""
        # 查询收藏的文档，并添加收藏时间字段
        favorites = db.query(
            Document,
            Favorite.created_at.label('favorite_created_at')
        ).join(
            Favorite, Document.id == Favorite.document_id
        ).filter(
            Favorite.user_id == user_id
        ).order_by(Favorite.created_at.desc()).offset(skip).limit(limit).all()

        # 处理结果，返回字典列表
        documents = []
        for document, favorite_created_at in favorites:
            doc_dict = {
                "id": document.id,
                "title": document.title,
                "description": document.description,
                "content": document.content,
                "file_path": document.file_path,
                "file_name": document.file_name,
                "file_type": document.file_type,
                "file_size": document.file_size,
                "mime_type": document.mime_type,
                "uploader_id": document.uploader_id,
                "team_id": document.team_id,
                "visibility": document.visibility,
                "status": document.status,
                "download_count": document.download_count,
                "view_count": document.view_count,
                "created_at": document.created_at,
                "updated_at": document.updated_at,
                "favorite_created_at": favorite_created_at,
                "is_favorited": True  # 收藏列表中的文档肯定是已收藏的
            }
            documents.append(doc_dict)

        return documents

    def check_favorite(
        self,
        db: Session,
        user_id: int,
        document_id: int
    ) -> Optional[Favorite]:
        """检查用户是否收藏了指定文档"""
        return db.query(Favorite).filter(
            and_(
                Favorite.user_id == user_id,
                Favorite.document_id == document_id
            )
        ).first()

    def toggle_favorite(
        self,
        db: Session,
        user_id: int,
        document_id: int
    ) -> bool:
        """切换收藏状态"""
        existing = self.check_favorite(db, user_id, document_id)

        if existing:
            # 取消收藏
            db.delete(existing)
            db.commit()
            return False
        else:
            # 添加收藏
            favorite = Favorite(user_id=user_id, document_id=document_id)
            db.add(favorite)
            db.commit()
            return True


class PermissionRepository(BaseRepository[Permission]):
    """权限仓储类"""

    def __init__(self):
        super().__init__(Permission)

    def get_document_permissions(
        self,
        db: Session,
        document_id: int
    ) -> List[Permission]:
        """获取文档的权限列表"""
        return db.query(Permission).filter(
            Permission.document_id == document_id
        ).all()

    def check_user_permission(
        self,
        db: Session,
        user_id: int,
        document_id: int
    ) -> Optional[Permission]:
        """检查用户对文档的权限"""
        return db.query(Permission).filter(
            and_(
                Permission.user_id == user_id,
                Permission.document_id == document_id
            )
        ).first()


# 创建仓储实例
document_repository = DocumentRepository()
document_version_repository = DocumentVersionRepository()
comment_repository = CommentRepository()
favorite_repository = FavoriteRepository()
permission_repository = PermissionRepository()