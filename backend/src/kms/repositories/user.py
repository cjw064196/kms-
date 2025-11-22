from typing import Optional, List
from sqlalchemy.orm import Session
from sqlalchemy import or_
from kms.models.simple_user import User, Organization, Team, UserTeam
from kms.schemas.auth import UserCreate, UserUpdate
from kms.core.security import get_password_hash


class UserRepository:
    """用户仓储层"""

    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, user_id: int) -> Optional[User]:
        """根据ID获取用户"""
        return self.db.query(User).filter(User.id == user_id).first()

    def get_by_username(self, username: str) -> Optional[User]:
        """根据用户名获取用户"""
        return self.db.query(User).filter(User.username == username).first()

    def get_by_email(self, email: str) -> Optional[User]:
        """根据邮箱获取用户"""
        return self.db.query(User).filter(User.email == email).first()

    def get_by_username_or_email(self, identifier: str) -> Optional[User]:
        """根据用户名或邮箱获取用户"""
        return self.db.query(User).filter(
            or_(User.username == identifier, User.email == identifier)
        ).first()

    def create(self, user_data: UserCreate) -> User:
        """创建用户"""
        user = User(
            username=user_data.username,
            email=user_data.email,
            password_hash=get_password_hash(user_data.password),
            full_name=user_data.full_name,
            role="member",
            is_active=True
        )
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        return user

    def update(self, user_id: int, user_data: UserUpdate) -> Optional[User]:
        """更新用户信息"""
        user = self.get_by_id(user_id)
        if not user:
            return None

        for field, value in user_data.model_dump(exclude_unset=True).items():
            setattr(user, field, value)

        self.db.commit()
        self.db.refresh(user)
        return user

    def update_password(self, user_id: int, new_password: str) -> bool:
        """更新用户密码"""
        user = self.get_by_id(user_id)
        if not user:
            return False

        user.password_hash = get_password_hash(new_password)
        self.db.commit()
        return True

    def activate(self, user_id: int) -> bool:
        """激活用户"""
        user = self.get_by_id(user_id)
        if not user:
            return False

        user.is_active = True
        self.db.commit()
        return True

    def deactivate(self, user_id: int) -> bool:
        """停用用户"""
        user = self.get_by_id(user_id)
        if not user:
            return False

        user.is_active = False
        self.db.commit()
        return True

    def delete(self, user_id: int) -> bool:
        """删除用户"""
        user = self.get_by_id(user_id)
        if not user:
            return False

        self.db.delete(user)
        self.db.commit()
        return True

    def list_users(self, skip: int = 0, limit: int = 100, is_active: Optional[bool] = None) -> List[User]:
        """获取用户列表"""
        query = self.db.query(User)

        if is_active is not None:
            query = query.filter(User.is_active == is_active)

        return query.offset(skip).limit(limit).all()

    def count_users(self, is_active: Optional[bool] = None) -> int:
        """统计用户数量"""
        query = self.db.query(User)

        if is_active is not None:
            query = query.filter(User.is_active == is_active)

        return query.count()

    def exists_username(self, username: str, exclude_user_id: Optional[int] = None) -> bool:
        """检查用户名是否存在"""
        query = self.db.query(User).filter(User.username == username)

        if exclude_user_id:
            query = query.filter(User.id != exclude_user_id)

        return query.first() is not None

    def exists_email(self, email: str, exclude_user_id: Optional[int] = None) -> bool:
        """检查邮箱是否存在"""
        query = self.db.query(User).filter(User.email == email)

        if exclude_user_id:
            query = query.filter(User.id != exclude_user_id)

        return query.first() is not None