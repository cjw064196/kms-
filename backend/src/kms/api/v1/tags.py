from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from kms.config.database import get_async_db
from kms.core.security import get_current_user
from kms.models.simple_user import User
from kms.services.tag import tag_service
from kms.schemas.tag import TagCreate, TagUpdate, TagResponse, TagList
from kms.schemas.common import (
    DataResponse,
    BaseResponse,
    PaginationParams,
    PaginationResponse
)

router = APIRouter()


@router.post("/", response_model=DataResponse[TagResponse])
async def create_tag(
    tag_data: TagCreate,
    db: Session = Depends(get_async_db),
    current_user: User = Depends(get_current_user)
):
    """创建标签"""
    tag = tag_service.create_tag(db, tag_data, current_user.id)
    return DataResponse(data=tag, message="标签创建成功")


@router.get("/", response_model=PaginationResponse)
async def get_tags(
    team_id: Optional[int] = Query(None, description="团队ID"),
    page: int = Query(1, ge=1, description="页码"),
    size: int = Query(20, ge=1, le=100, description="每页数量"),
    db: Session = Depends(get_async_db),
    current_user: User = Depends(get_current_user)
):
    """获取标签列表"""
    pagination = PaginationParams(page=page, size=size)
    result = tag_service.get_team_tags(db, team_id, pagination, current_user.id)
    return result


@router.get("/search", response_model=DataResponse[List[TagResponse]])
async def search_tags(
    q: str = Query(..., min_length=1, description="搜索关键词"),
    team_id: Optional[int] = Query(None, description="团队ID"),
    db: Session = Depends(get_async_db),
    current_user: User = Depends(get_current_user)
):
    """搜索标签"""
    tags = tag_service.search_tags(db, q, team_id, current_user.id)
    return DataResponse(data=tags, message="搜索完成")


@router.get("/popular", response_model=DataResponse[List[dict]])
async def get_popular_tags(
    team_id: Optional[int] = Query(None, description="团队ID"),
    limit: int = Query(20, ge=1, le=50, description="返回数量"),
    db: Session = Depends(get_async_db),
    current_user: User = Depends(get_current_user)
):
    """获取热门标签"""
    tags = tag_service.get_popular_tags(db, team_id, limit)
    return DataResponse(data=tags, message="获取热门标签成功")


@router.get("/my", response_model=PaginationResponse)
async def get_my_tags(
    page: int = Query(1, ge=1, description="页码"),
    size: int = Query(20, ge=1, le=100, description="每页数量"),
    db: Session = Depends(get_async_db),
    current_user: User = Depends(get_current_user)
):
    """获取我创建的标签"""
    pagination = PaginationParams(page=page, size=size)
    result = tag_service.get_user_tags(db, current_user.id, pagination)
    return result


@router.get("/{tag_id}", response_model=DataResponse[TagResponse])
async def get_tag(
    tag_id: int,
    db: Session = Depends(get_async_db),
    current_user: User = Depends(get_current_user)
):
    """获取标签详情"""
    tag = tag_service.get_tag(db, tag_id, current_user.id)
    return DataResponse(data=tag, message="获取标签成功")


@router.put("/{tag_id}", response_model=DataResponse[TagResponse])
async def update_tag(
    tag_id: int,
    tag_data: TagUpdate,
    db: Session = Depends(get_async_db),
    current_user: User = Depends(get_current_user)
):
    """更新标签"""
    tag = tag_service.update_tag(db, tag_id, tag_data, current_user.id)
    return DataResponse(data=tag, message="标签更新成功")


@router.delete("/{tag_id}", response_model=BaseResponse)
async def delete_tag(
    tag_id: int,
    db: Session = Depends(get_async_db),
    current_user: User = Depends(get_current_user)
):
    """删除标签"""
    success = tag_service.delete_tag(db, tag_id, current_user.id)
    if success:
        return BaseResponse(message="标签删除成功")
    else:
        raise HTTPException(status_code=500, detail="删除失败")


@router.get("/name/{tag_name}", response_model=DataResponse[TagResponse])
async def get_tag_by_name(
    tag_name: str,
    team_id: Optional[int] = Query(None, description="团队ID"),
    db: Session = Depends(get_async_db),
    current_user: User = Depends(get_current_user)
):
    """根据名称获取标签"""
    tag = tag_service.get_tag_by_name(db, tag_name, team_id)
    if not tag:
        raise HTTPException(status_code=404, detail="标签不存在")
    return DataResponse(data=tag, message="获取标签成功")