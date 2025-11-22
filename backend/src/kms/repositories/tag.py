from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import and_, func, desc

from kms.models.document import Tag, DocumentTag
from kms.repositories.base import BaseRepository


class TagRepository(BaseRepository[Tag]):
    """标签仓储类"""

    def __init__(self):
        super().__init__(Tag)

    def get_by_name(
        self,
        db: Session,
        name: str,
        team_id: Optional[int] = None
    ) -> Optional[Tag]:
        """根据名称获取标签"""
        query = db.query(Tag).filter(Tag.name == name)
        if team_id:
            query = query.filter(Tag.team_id == team_id)
        return query.first()

    def get_team_tags(
        self,
        db: Session,
        team_id: Optional[int] = None,
        skip: int = 0,
        limit: int = 100
    ) -> List[Tag]:
        """获取团队标签"""
        query = db.query(Tag)
        if team_id:
            query = query.filter(Tag.team_id == team_id)
        else:
            query = query.filter(Tag.team_id.is_(None))

        return query.order_by(Tag.created_at.desc()).offset(skip).limit(limit).all()

    def get_popular_tags(
        self,
        db: Session,
        team_id: Optional[int] = None,
        limit: int = 20
    ) -> List[Dict[str, Any]]:
        """获取热门标签（按使用次数排序）"""
        query = db.query(
            Tag.id,
            Tag.name,
            Tag.color,
            func.count(DocumentTag.document_id).label('usage_count')
        ).outerjoin(
            DocumentTag, Tag.id == DocumentTag.tag_id
        ).group_by(Tag.id)

        if team_id:
            query = query.filter(Tag.team_id == team_id)
        else:
            query = query.filter(Tag.team_id.is_(None))

        results = query.order_by(desc('usage_count')).limit(limit).all()

        # 将 SQLAlchemy Row 对象转换为字典
        return [
            {
                "id": row.id,
                "name": row.name,
                "color": row.color,
                "usage_count": row.usage_count
            }
            for row in results
        ]

    def get_tags_with_count(
        self,
        db: Session,
        team_id: Optional[int] = None,
        skip: int = 0,
        limit: int = 100
    ) -> List[Dict[str, Any]]:
        """获取标签及其使用次数"""
        query = db.query(
            Tag,
            func.count(DocumentTag.document_id).label('document_count')
        ).outerjoin(
            DocumentTag, Tag.id == DocumentTag.tag_id
        ).group_by(Tag.id)

        if team_id:
            query = query.filter(Tag.team_id == team_id)
        else:
            query = query.filter(Tag.team_id.is_(None))

        return query.order_by(Tag.created_at.desc()).offset(skip).limit(limit).all()

    def search_tags(
        self,
        db: Session,
        keyword: str,
        team_id: Optional[int] = None,
        limit: int = 20
    ) -> List[Tag]:
        """搜索标签"""
        query = db.query(Tag).filter(
            Tag.name.ilike(f"%{keyword}%")
        )

        if team_id:
            query = query.filter(Tag.team_id == team_id)
        else:
            query = query.filter(Tag.team_id.is_(None))

        return query.limit(limit).all()

    def check_tag_exists(
        self,
        db: Session,
        name: str,
        team_id: Optional[int] = None,
        exclude_id: Optional[int] = None
    ) -> bool:
        """检查标签是否已存在"""
        query = db.query(Tag).filter(Tag.name == name)

        if team_id:
            query = query.filter(Tag.team_id == team_id)
        else:
            query = query.filter(Tag.team_id.is_(None))

        if exclude_id:
            query = query.filter(Tag.id != exclude_id)

        return query.first() is not None

    def get_user_created_tags(
        self,
        db: Session,
        user_id: int,
        skip: int = 0,
        limit: int = 100
    ) -> List[Tag]:
        """获取用户创建的标签"""
        return db.query(Tag).filter(
            Tag.created_by == user_id
        ).order_by(Tag.created_at.desc()).offset(skip).limit(limit).all()

    def count_team_tags(
        self,
        db: Session,
        team_id: Optional[int] = None
    ) -> int:
        """统计团队标签数量"""
        query = db.query(func.count(Tag.id))
        if team_id:
            query = query.filter(Tag.team_id == team_id)
        else:
            query = query.filter(Tag.team_id.is_(None))
        return query.scalar()


# 创建仓储实例
tag_repository = TagRepository()