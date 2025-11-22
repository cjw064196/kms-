from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from kms.config.database import get_async_db
from kms.core.security import get_current_user
from kms.models.simple_user import User
from kms.services.team import team_service
from kms.schemas.team import (
    TeamCreate, TeamUpdate, TeamResponse, TeamDetailResponse,
    TeamMemberAdd, TeamMemberUpdate, TeamMemberResponse
)
from kms.schemas.common import (
    DataResponse,
    BaseResponse,
    PaginationParams,
    PaginationResponse
)

router = APIRouter()


@router.post("/", response_model=DataResponse[TeamResponse])
async def create_team(
    team_data: TeamCreate,
    db: Session = Depends(get_async_db),
    current_user: User = Depends(get_current_user)
):
    """创建团队"""
    team = team_service.create_team(db, team_data, current_user.id)
    return DataResponse(data=team, message="团队创建成功")


@router.get("/", response_model=PaginationResponse)
async def get_teams(
    organization_id: Optional[int] = Query(None, description="组织ID"),
    page: int = Query(1, ge=1, description="页码"),
    size: int = Query(20, ge=1, le=100, description="每页数量"),
    db: Session = Depends(get_async_db),
    current_user: User = Depends(get_current_user)
):
    """获取团队列表"""
    pagination = PaginationParams(page=page, size=size)
    if organization_id:
        result = team_service.get_organization_teams(
            db, organization_id, pagination, current_user.id
        )
    else:
        result = team_service.get_user_teams(db, current_user.id, pagination)
    return result


@router.get("/my", response_model=PaginationResponse)
async def get_my_teams(
    page: int = Query(1, ge=1, description="页码"),
    size: int = Query(20, ge=1, le=100, description="每页数量"),
    db: Session = Depends(get_async_db),
    current_user: User = Depends(get_current_user)
):
    """获取我的团队"""
    pagination = PaginationParams(page=page, size=size)
    result = team_service.get_user_teams(db, current_user.id, pagination)
    return result


@router.get("/search", response_model=DataResponse[List[TeamResponse]])
async def search_teams(
    q: str = Query(..., min_length=1, description="搜索关键词"),
    organization_id: Optional[int] = Query(None, description="组织ID"),
    db: Session = Depends(get_async_db),
    current_user: User = Depends(get_current_user)
):
    """搜索团队"""
    teams = team_service.search_teams(db, q, organization_id, current_user.id)
    return DataResponse(data=teams, message="搜索完成")


@router.get("/{team_id}", response_model=DataResponse[TeamDetailResponse])
async def get_team(
    team_id: int,
    db: Session = Depends(get_async_db),
    current_user: User = Depends(get_current_user)
):
    """获取团队详情"""
    team = team_service.get_team(db, team_id, current_user.id)
    return DataResponse(data=team, message="获取团队详情成功")


@router.put("/{team_id}", response_model=DataResponse[TeamResponse])
async def update_team(
    team_id: int,
    team_data: TeamUpdate,
    db: Session = Depends(get_async_db),
    current_user: User = Depends(get_current_user)
):
    """更新团队信息"""
    team = team_service.update_team(db, team_id, team_data, current_user.id)
    return DataResponse(data=team, message="团队信息更新成功")


@router.delete("/{team_id}", response_model=BaseResponse)
async def delete_team(
    team_id: int,
    db: Session = Depends(get_async_db),
    current_user: User = Depends(get_current_user)
):
    """删除团队"""
    success = team_service.delete_team(db, team_id, current_user.id)
    if success:
        return BaseResponse(message="团队删除成功")
    else:
        raise HTTPException(status_code=500, detail="删除失败")


@router.get("/{team_id}/members", response_model=PaginationResponse)
async def get_team_members(
    team_id: int,
    page: int = Query(1, ge=1, description="页码"),
    size: int = Query(20, ge=1, le=100, description="每页数量"),
    db: Session = Depends(get_async_db),
    current_user: User = Depends(get_current_user)
):
    """获取团队成员列表"""
    pagination = PaginationParams(page=page, size=size)
    result = team_service.get_team_members(db, team_id, pagination, current_user.id)
    return result


@router.post("/{team_id}/members", response_model=DataResponse[TeamMemberResponse])
async def add_team_member(
    team_id: int,
    member_data: TeamMemberAdd,
    db: Session = Depends(get_async_db),
    current_user: User = Depends(get_current_user)
):
    """添加团队成员"""
    member = team_service.add_team_member(db, team_id, member_data, current_user.id)
    return DataResponse(data=member, message="团队成员添加成功")


@router.put("/{team_id}/members/{member_id}", response_model=DataResponse[TeamMemberResponse])
async def update_team_member(
    team_id: int,
    member_id: int,
    role_data: TeamMemberUpdate,
    db: Session = Depends(get_async_db),
    current_user: User = Depends(get_current_user)
):
    """更新团队成员角色"""
    member = team_service.update_member_role(
        db, team_id, member_id, role_data, current_user.id
    )
    return DataResponse(data=member, message="成员角色更新成功")


@router.delete("/{team_id}/members/{member_id}", response_model=BaseResponse)
async def remove_team_member(
    team_id: int,
    member_id: int,
    db: Session = Depends(get_async_db),
    current_user: User = Depends(get_current_user)
):
    """移除团队成员"""
    success = team_service.remove_team_member(db, team_id, member_id, current_user.id)
    if success:
        return BaseResponse(message="团队成员移除成功")
    else:
        raise HTTPException(status_code=500, detail="移除失败")