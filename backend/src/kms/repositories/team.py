from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import and_, or_, func, desc

from kms.models.simple_user import Team, UserTeam, User, Organization
from kms.repositories.base import BaseRepository


class TeamRepository(BaseRepository[Team]):
    """团队仓储类"""

    def __init__(self):
        super().__init__(Team)

    def get_by_id_with_relations(
        self,
        db: Session,
        team_id: int,
        include_relations: List[str] = None
    ) -> Optional[Team]:
        """获取团队详情，包含关联数据"""
        query = db.query(Team).filter(Team.id == team_id)

        if include_relations:
            if "creator" in include_relations:
                query = query.options(joinedload(Team.creator))
            if "organization" in include_relations:
                query = query.options(joinedload(Team.organization))
            if "members" in include_relations:
                query = query.options(joinedload(Team.members))

        return query.first()

    def get_organization_teams(
        self,
        db: Session,
        organization_id: int,
        skip: int = 0,
        limit: int = 100
    ) -> List[Team]:
        """获取组织下的团队列表"""
        return db.query(Team).filter(
            Team.organization_id == organization_id
        ).order_by(Team.created_at.desc()).offset(skip).limit(limit).all()

    def get_user_teams(
        self,
        db: Session,
        user_id: int,
        skip: int = 0,
        limit: int = 100
    ) -> List[Team]:
        """获取用户所属的团队列表"""
        return db.query(Team).join(
            UserTeam, Team.id == UserTeam.team_id
        ).filter(
            UserTeam.user_id == user_id
        ).order_by(Team.created_at.desc()).offset(skip).limit(limit).all()

    def get_user_created_teams(
        self,
        db: Session,
        user_id: int,
        skip: int = 0,
        limit: int = 100
    ) -> List[Team]:
        """获取用户创建的团队列表"""
        return db.query(Team).filter(
            Team.created_by == user_id
        ).order_by(Team.created_at.desc()).offset(skip).limit(limit).all()

    def search_teams(
        self,
        db: Session,
        keyword: str,
        organization_id: Optional[int] = None,
        user_id: Optional[int] = None,
        limit: int = 20
    ) -> List[Team]:
        """搜索团队"""
        query = db.query(Team).filter(
            or_(
                Team.name.ilike(f"%{keyword}%"),
                Team.description.ilike(f"%{keyword}%")
            )
        )

        if organization_id:
            query = query.filter(Team.organization_id == organization_id)

        if user_id:
            # 只搜索用户有权限访问的团队
            query = query.join(
                UserTeam, Team.id == UserTeam.team_id
            ).filter(UserTeam.user_id == user_id)

        return query.limit(limit).all()

    def check_team_exists(
        self,
        db: Session,
        name: str,
        organization_id: int,
        exclude_id: Optional[int] = None
    ) -> bool:
        """检查团队名称是否已存在"""
        query = db.query(Team).filter(
            and_(
                Team.name == name,
                Team.organization_id == organization_id
            )
        )

        if exclude_id:
            query = query.filter(Team.id != exclude_id)

        return query.first() is not None

    def get_team_member_count(
        self,
        db: Session,
        team_id: int
    ) -> int:
        """获取团队成员数量"""
        return db.query(func.count(UserTeam.user_id)).filter(
            UserTeam.team_id == team_id
        ).scalar()

    def count_organization_teams(
        self,
        db: Session,
        organization_id: int
    ) -> int:
        """统计组织下的团队数量"""
        return db.query(func.count(Team.id)).filter(
            Team.organization_id == organization_id
        ).scalar()

    def count_user_teams(
        self,
        db: Session,
        user_id: int
    ) -> int:
        """统计用户所属的团队数量"""
        return db.query(func.count(Team.id)).join(
            UserTeam, Team.id == UserTeam.team_id
        ).filter(UserTeam.user_id == user_id).scalar()


class UserTeamRepository(BaseRepository[UserTeam]):
    """用户团队关联仓储类"""

    def __init__(self):
        super().__init__(UserTeam)

    def get_team_members(
        self,
        db: Session,
        team_id: int,
        skip: int = 0,
        limit: int = 100
    ) -> List[UserTeam]:
        """获取团队成员列表"""
        return db.query(UserTeam).options(
            joinedload(UserTeam.user)
        ).filter(
            UserTeam.team_id == team_id
        ).order_by(UserTeam.created_at.desc()).offset(skip).limit(limit).all()

    def get_user_team_relation(
        self,
        db: Session,
        user_id: int,
        team_id: int
    ) -> Optional[UserTeam]:
        """获取用户在团队中的关系"""
        return db.query(UserTeam).filter(
            and_(
                UserTeam.user_id == user_id,
                UserTeam.team_id == team_id
            )
        ).first()

    def check_user_in_team(
        self,
        db: Session,
        user_id: int,
        team_id: int
    ) -> bool:
        """检查用户是否在团队中"""
        return self.get_user_team_relation(db, user_id, team_id) is not None

    def get_user_role_in_team(
        self,
        db: Session,
        user_id: int,
        team_id: int
    ) -> Optional[str]:
        """获取用户在团队中的角色"""
        relation = self.get_user_team_relation(db, user_id, team_id)
        return relation.role if relation else None

    def add_team_member(
        self,
        db: Session,
        user_id: int,
        team_id: int,
        role: str = "member"
    ) -> UserTeam:
        """添加团队成员"""
        member = UserTeam(
            user_id=user_id,
            team_id=team_id,
            role=role
        )
        db.add(member)
        db.commit()
        db.refresh(member)
        return member

    def remove_team_member(
        self,
        db: Session,
        user_id: int,
        team_id: int
    ) -> bool:
        """移除团队成员"""
        relation = self.get_user_team_relation(db, user_id, team_id)
        if relation:
            db.delete(relation)
            db.commit()
            return True
        return False

    def update_member_role(
        self,
        db: Session,
        user_id: int,
        team_id: int,
        new_role: str
    ) -> Optional[UserTeam]:
        """更新团队成员角色"""
        relation = self.get_user_team_relation(db, user_id, team_id)
        if relation:
            relation.role = new_role
            db.commit()
            db.refresh(relation)
            return relation
        return None

    def count_team_members(
        self,
        db: Session,
        team_id: int
    ) -> int:
        """统计团队成员数量"""
        return db.query(func.count(UserTeam.user_id)).filter(
            UserTeam.team_id == team_id
        ).scalar()

    def get_team_admins(
        self,
        db: Session,
        team_id: int
    ) -> List[UserTeam]:
        """获取团队管理员列表"""
        return db.query(UserTeam).filter(
            and_(
                UserTeam.team_id == team_id,
                UserTeam.role.in_(["owner", "admin"])
            )
        ).all()


# 创建仓储实例
team_repository = TeamRepository()
user_team_repository = UserTeamRepository()