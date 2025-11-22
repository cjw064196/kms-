from typing import List, Optional, Dict, Any
from fastapi import HTTPException
from sqlalchemy.orm import Session

from kms.models.simple_user import Team, UserTeam, User
from kms.repositories.team import team_repository, user_team_repository
from kms.schemas.team import (
    TeamCreate, TeamUpdate, TeamResponse, TeamDetailResponse,
    TeamMemberAdd, TeamMemberUpdate, TeamMemberResponse,
    UserInfo
)
from kms.schemas.common import PaginationParams, PaginationMeta, PaginationResponse
from kms.core.exceptions import KMSException


class TeamService:
    """团队服务类"""

    def create_team(
        self,
        db: Session,
        team_data: TeamCreate,
        user_id: int
    ) -> TeamResponse:
        """创建团队"""
        # 检查团队名称是否已存在
        if team_repository.check_team_exists(
            db, team_data.name, team_data.organization_id
        ):
            raise KMSException(
                message="团队名称已存在",
                detail=f"团队 '{team_data.name}' 在该组织中已存在"
            )

        # TODO: 检查用户是否有权限在该组织中创建团队

        # 创建团队
        team = team_repository.create(
            db,
            **team_data.model_dump(),
            created_by=user_id
        )

        # 自动将创建者加入团队作为所有者
        user_team_repository.add_team_member(
            db, user_id, team.id, role="owner"
        )

        # 获取团队详情
        team_with_relations = team_repository.get_by_id_with_relations(
            db, team.id, ["creator"]
        )

        response = TeamResponse.model_validate(team_with_relations)
        response.member_count = 1
        return response

    def get_team(
        self,
        db: Session,
        team_id: int,
        user_id: int
    ) -> TeamDetailResponse:
        """获取团队详情"""
        team = team_repository.get_by_id_with_relations(
            db, team_id, ["creator"]
        )
        if not team:
            raise HTTPException(status_code=404, detail="团队不存在")

        # 检查权限（用户必须是团队成员）
        if not user_team_repository.check_user_in_team(db, user_id, team_id):
            raise HTTPException(status_code=403, detail="无权限访问此团队")

        # 获取团队成员
        members = user_team_repository.get_team_members(db, team_id)
        member_responses = []
        for member in members:
            user_info = UserInfo.model_validate(member.user)
            member_response = TeamMemberResponse(
                user_id=member.user_id,
                role=member.role,
                created_at=member.created_at,
                user=user_info
            )
            member_responses.append(member_response)

        response = TeamDetailResponse.model_validate(team)
        response.member_count = len(member_responses)
        response.members = member_responses
        return response

    def update_team(
        self,
        db: Session,
        team_id: int,
        team_data: TeamUpdate,
        user_id: int
    ) -> TeamResponse:
        """更新团队信息"""
        team = team_repository.get_by_id(db, team_id)
        if not team:
            raise HTTPException(status_code=404, detail="团队不存在")

        # 检查权限（只有团队所有者和管理员可以修改）
        user_role = user_team_repository.get_user_role_in_team(db, user_id, team_id)
        if user_role not in ["owner", "admin"]:
            raise HTTPException(status_code=403, detail="无权限修改团队信息")

        # 检查名称是否冲突
        if team_data.name and team_data.name != team.name:
            if team_repository.check_team_exists(
                db, team_data.name, team.organization_id, exclude_id=team_id
            ):
                raise KMSException(
                    message="团队名称已存在",
                    detail=f"团队 '{team_data.name}' 在该组织中已存在"
                )

        # 更新团队
        update_data = team_data.model_dump(exclude_unset=True)
        updated_team = team_repository.update(db, db_obj=team, obj_in=update_data)

        # 获取完整信息
        team_with_relations = team_repository.get_by_id_with_relations(
            db, updated_team.id, ["creator"]
        )

        response = TeamResponse.model_validate(team_with_relations)
        response.member_count = team_repository.get_team_member_count(db, team_id)
        return response

    def delete_team(
        self,
        db: Session,
        team_id: int,
        user_id: int
    ) -> bool:
        """删除团队"""
        team = team_repository.get_by_id(db, team_id)
        if not team:
            raise HTTPException(status_code=404, detail="团队不存在")

        # 检查权限（只有团队所有者可以删除）
        user_role = user_team_repository.get_user_role_in_team(db, user_id, team_id)
        if user_role != "owner":
            raise HTTPException(status_code=403, detail="只有团队所有者可以删除团队")

        # TODO: 检查团队是否有关联的文档等资源，需要先处理

        # 删除团队（会级联删除团队成员关系）
        return team_repository.delete(db, id=team_id)

    def get_organization_teams(
        self,
        db: Session,
        organization_id: int,
        pagination: PaginationParams,
        user_id: int
    ) -> PaginationResponse:
        """获取组织下的团队列表"""
        # TODO: 检查用户是否属于该组织

        teams = team_repository.get_organization_teams(
            db,
            organization_id,
            skip=pagination.offset,
            limit=pagination.size
        )

        total = team_repository.count_organization_teams(db, organization_id)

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
        for team in teams:
            response = TeamResponse.model_validate(team)
            response.member_count = team_repository.get_team_member_count(db, team.id)
            items.append(response)

        return PaginationResponse(meta=meta, items=items)

    def get_user_teams(
        self,
        db: Session,
        user_id: int,
        pagination: PaginationParams
    ) -> PaginationResponse:
        """获取用户所属的团队列表"""
        teams = team_repository.get_user_teams(
            db, user_id, skip=pagination.offset, limit=pagination.size
        )

        total = team_repository.count_user_teams(db, user_id)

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

        items = []
        for team in teams:
            response = TeamResponse.model_validate(team)
            response.member_count = team_repository.get_team_member_count(db, team.id)
            items.append(response)

        return PaginationResponse(meta=meta, items=items)

    def search_teams(
        self,
        db: Session,
        keyword: str,
        organization_id: Optional[int] = None,
        user_id: Optional[int] = None
    ) -> List[TeamResponse]:
        """搜索团队"""
        teams = team_repository.search_teams(
            db, keyword, organization_id, user_id, limit=20
        )

        items = []
        for team in teams:
            response = TeamResponse.model_validate(team)
            response.member_count = team_repository.get_team_member_count(db, team.id)
            items.append(response)

        return items

    def add_team_member(
        self,
        db: Session,
        team_id: int,
        member_data: TeamMemberAdd,
        user_id: int
    ) -> TeamMemberResponse:
        """添加团队成员"""
        team = team_repository.get_by_id(db, team_id)
        if not team:
            raise HTTPException(status_code=404, detail="团队不存在")

        # 检查权限（只有团队所有者和管理员可以添加成员）
        user_role = user_team_repository.get_user_role_in_team(db, user_id, team_id)
        if user_role not in ["owner", "admin"]:
            raise HTTPException(status_code=403, detail="无权限添加团队成员")

        # 检查用户是否已在团队中
        if user_team_repository.check_user_in_team(db, member_data.user_id, team_id):
            raise KMSException(
                message="用户已在团队中",
                detail="该用户已经是团队成员"
            )

        # TODO: 检查目标用户是否存在

        # 添加成员
        member = user_team_repository.add_team_member(
            db, member_data.user_id, team_id, member_data.role
        )

        # 获取用户信息
        user = db.query(User).filter(User.id == member_data.user_id).first()
        user_info = UserInfo.model_validate(user)

        return TeamMemberResponse(
            user_id=member.user_id,
            role=member.role,
            created_at=member.created_at,
            user=user_info
        )

    def remove_team_member(
        self,
        db: Session,
        team_id: int,
        member_user_id: int,
        user_id: int
    ) -> bool:
        """移除团队成员"""
        team = team_repository.get_by_id(db, team_id)
        if not team:
            raise HTTPException(status_code=404, detail="团队不存在")

        # 检查权限
        user_role = user_team_repository.get_user_role_in_team(db, user_id, team_id)
        member_role = user_team_repository.get_user_role_in_team(db, member_user_id, team_id)

        # 只有团队所有者和管理员可以移除成员，且不能移除所有者
        if user_role not in ["owner", "admin"]:
            raise HTTPException(status_code=403, detail="无权限移除团队成员")

        if member_role == "owner":
            raise HTTPException(status_code=400, detail="不能移除团队所有者")

        # 管理员不能移除其他管理员
        if user_role == "admin" and member_role == "admin":
            raise HTTPException(status_code=403, detail="管理员不能移除其他管理员")

        return user_team_repository.remove_team_member(db, member_user_id, team_id)

    def update_member_role(
        self,
        db: Session,
        team_id: int,
        member_user_id: int,
        role_data: TeamMemberUpdate,
        user_id: int
    ) -> TeamMemberResponse:
        """更新团队成员角色"""
        team = team_repository.get_by_id(db, team_id)
        if not team:
            raise HTTPException(status_code=404, detail="团队不存在")

        # 检查权限（只有团队所有者可以修改角色）
        user_role = user_team_repository.get_user_role_in_team(db, user_id, team_id)
        if user_role != "owner":
            raise HTTPException(status_code=403, detail="只有团队所有者可以修改成员角色")

        # 不能修改自己的角色
        if member_user_id == user_id:
            raise HTTPException(status_code=400, detail="不能修改自己的角色")

        # 更新角色
        member = user_team_repository.update_member_role(
            db, member_user_id, team_id, role_data.role
        )

        if not member:
            raise HTTPException(status_code=404, detail="团队成员不存在")

        # 获取用户信息
        user = db.query(User).filter(User.id == member_user_id).first()
        user_info = UserInfo.model_validate(user)

        return TeamMemberResponse(
            user_id=member.user_id,
            role=member.role,
            created_at=member.created_at,
            user=user_info
        )

    def get_team_members(
        self,
        db: Session,
        team_id: int,
        pagination: PaginationParams,
        user_id: int
    ) -> PaginationResponse:
        """获取团队成员列表"""
        team = team_repository.get_by_id(db, team_id)
        if not team:
            raise HTTPException(status_code=404, detail="团队不存在")

        # 检查权限（用户必须是团队成员）
        if not user_team_repository.check_user_in_team(db, user_id, team_id):
            raise HTTPException(status_code=403, detail="无权限查看团队成员")

        members = user_team_repository.get_team_members(
            db, team_id, skip=pagination.offset, limit=pagination.size
        )

        total = user_team_repository.count_team_members(db, team_id)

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

        items = []
        for member in members:
            user_info = UserInfo.model_validate(member.user)
            member_response = TeamMemberResponse(
                user_id=member.user_id,
                role=member.role,
                created_at=member.created_at,
                user=user_info
            )
            items.append(member_response)

        return PaginationResponse(meta=meta, items=items)


# 创建服务实例
team_service = TeamService()