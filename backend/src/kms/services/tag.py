from typing import List, Optional, Dict, Any
from fastapi import HTTPException
from sqlalchemy.orm import Session

from kms.models.document import Tag
from kms.repositories.tag import tag_repository
from kms.schemas.tag import TagCreate, TagUpdate, TagResponse
from kms.schemas.common import PaginationParams, PaginationMeta, PaginationResponse
from kms.core.exceptions import KMSException


class TagService:
    """标签服务类"""

    def create_tag(
        self,
        db: Session,
        tag_data: TagCreate,
        user_id: int
    ) -> TagResponse:
        """创建标签"""
        # 检查标签是否已存在
        existing_tag = tag_repository.check_tag_exists(
            db, tag_data.name, tag_data.team_id
        )
        if existing_tag:
            raise KMSException(
                message="标签已存在",
                detail=f"标签 '{tag_data.name}' 已存在"
            )

        # 创建标签
        tag = tag_repository.create(
            db,
            **tag_data.model_dump(),
            created_by=user_id
        )

        return TagResponse.model_validate(tag)

    def get_tag(
        self,
        db: Session,
        tag_id: int,
        user_id: int
    ) -> TagResponse:
        """获取标签详情"""
        tag = tag_repository.get_by_id(db, tag_id)
        if not tag:
            raise HTTPException(status_code=404, detail="标签不存在")

        # TODO: 检查权限（团队标签需要验证团队成员身份）

        return TagResponse.model_validate(tag)

    def update_tag(
        self,
        db: Session,
        tag_id: int,
        tag_data: TagUpdate,
        user_id: int
    ) -> TagResponse:
        """更新标签"""
        tag = tag_repository.get_by_id(db, tag_id)
        if not tag:
            raise HTTPException(status_code=404, detail="标签不存在")

        # 检查权限（只有创建者可以修改）
        if tag.created_by != user_id:
            raise HTTPException(status_code=403, detail="无权限修改此标签")

        # 检查名称是否冲突
        if tag_data.name and tag_data.name != tag.name:
            if tag_repository.check_tag_exists(
                db, tag_data.name, tag.team_id, exclude_id=tag_id
            ):
                raise KMSException(
                    message="标签名称已存在",
                    detail=f"标签 '{tag_data.name}' 已存在"
                )

        # 更新标签
        update_data = tag_data.model_dump(exclude_unset=True)
        updated_tag = tag_repository.update(db, db_obj=tag, obj_in=update_data)

        return TagResponse.model_validate(updated_tag)

    def delete_tag(
        self,
        db: Session,
        tag_id: int,
        user_id: int
    ) -> bool:
        """删除标签"""
        tag = tag_repository.get_by_id(db, tag_id)
        if not tag:
            raise HTTPException(status_code=404, detail="标签不存在")

        # 检查权限（只有创建者可以删除）
        if tag.created_by != user_id:
            raise HTTPException(status_code=403, detail="无权限删除此标签")

        # TODO: 检查是否有文档在使用此标签，如果有则需要先取消关联

        # 删除标签
        return tag_repository.delete(db, id=tag_id)

    def get_team_tags(
        self,
        db: Session,
        team_id: Optional[int],
        pagination: PaginationParams,
        user_id: int
    ) -> PaginationResponse:
        """获取团队标签列表"""
        # TODO: 验证用户是否属于该团队

        # 获取标签列表（包含使用次数）
        tags_with_count = tag_repository.get_tags_with_count(
            db,
            team_id=team_id,
            skip=pagination.offset,
            limit=pagination.size
        )

        # 获取总数
        total = tag_repository.count_team_tags(db, team_id)

        # 构建分页信息
        pages = (total + pagination.size - 1) // pagination.size
        meta = PaginationMeta(
            page=pagination.page,
            size=pagination.size,
            total=total,
            pages=pages,
            has_next=pagination.page < pages,
            has_prev=pagination.page > 1
        )

        # 转换为响应模型
        items = []
        for tag, document_count in tags_with_count:
            tag_response = TagResponse.model_validate(tag)
            tag_response.document_count = document_count or 0
            items.append(tag_response)

        return PaginationResponse(meta=meta, items=items)

    def search_tags(
        self,
        db: Session,
        keyword: str,
        team_id: Optional[int] = None,
        user_id: Optional[int] = None
    ) -> List[TagResponse]:
        """搜索标签"""
        tags = tag_repository.search_tags(
            db, keyword, team_id=team_id, limit=20
        )

        return [TagResponse.model_validate(tag) for tag in tags]

    def get_popular_tags(
        self,
        db: Session,
        team_id: Optional[int] = None,
        limit: int = 20
    ) -> List[Dict[str, Any]]:
        """获取热门标签"""
        return tag_repository.get_popular_tags(
            db, team_id=team_id, limit=limit
        )

    def get_user_tags(
        self,
        db: Session,
        user_id: int,
        pagination: PaginationParams
    ) -> PaginationResponse:
        """获取用户创建的标签"""
        tags = tag_repository.get_user_created_tags(
            db, user_id, skip=pagination.offset, limit=pagination.size
        )

        # 获取总数
        total = tag_repository.count(
            db, filters={"created_by": user_id}
        )

        # 构建分页信息
        pages = (total + pagination.size - 1) // pagination.size
        meta = PaginationMeta(
            page=pagination.page,
            size=pagination.size,
            total=total,
            pages=pages,
            has_next=pagination.page < pages,
            has_prev=pagination.page > 1
        )

        items = [TagResponse.model_validate(tag) for tag in tags]

        return PaginationResponse(meta=meta, items=items)

    def get_tag_by_name(
        self,
        db: Session,
        name: str,
        team_id: Optional[int] = None
    ) -> Optional[TagResponse]:
        """根据名称获取标签"""
        tag = tag_repository.get_by_name(db, name, team_id)
        if tag:
            return TagResponse.model_validate(tag)
        return None


# 创建服务实例
tag_service = TagService()