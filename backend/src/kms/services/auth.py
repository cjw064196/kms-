from typing import Optional
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from kms.repositories.user import UserRepository
from kms.schemas.auth import UserCreate, UserLogin, Token, ChangePassword, User as UserSchema
from kms.core.security import authenticate_user, create_tokens_for_user, verify_password, get_password_hash
from kms.models.simple_user import User


class AuthService:
    """认证服务"""

    def __init__(self, db: Session):
        self.db = db
        self.user_repo = UserRepository(db)

    def register(self, user_data: UserCreate) -> UserSchema:
        """用户注册"""
        # 检查用户名是否已存在
        if self.user_repo.exists_username(user_data.username):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="用户名已存在"
            )

        # 检查邮箱是否已存在
        if self.user_repo.exists_email(user_data.email):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="邮箱已被注册"
            )

        # 创建用户
        user = self.user_repo.create(user_data)
        return UserSchema.model_validate(user)

    def login(self, login_data: UserLogin) -> Token:
        """用户登录"""
        # 认证用户
        user = authenticate_user(self.db, login_data.username, login_data.password)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="用户名或密码错误",
                headers={"WWW-Authenticate": "Bearer"},
            )

        # 创建令牌
        tokens = create_tokens_for_user(user)
        return Token(**tokens)

    def refresh_token(self, refresh_token: str) -> Token:
        """刷新令牌"""
        from kms.core.security import verify_token

        # 验证刷新令牌
        token_data = verify_token(refresh_token, token_type="refresh")
        if not token_data:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="无效的刷新令牌",
                headers={"WWW-Authenticate": "Bearer"},
            )

        # 获取用户
        user = self.user_repo.get_by_id(token_data.user_id)
        if not user or not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="用户不存在或已被禁用",
            )

        # 创建新令牌
        tokens = create_tokens_for_user(user)
        return Token(**tokens)

    def change_password(self, user_id: int, password_data: ChangePassword) -> bool:
        """修改密码"""
        user = self.user_repo.get_by_id(user_id)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="用户不存在"
            )

        # 验证当前密码
        if not verify_password(password_data.current_password, user.password_hash):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="当前密码错误"
            )

        # 更新密码
        return self.user_repo.update_password(user_id, password_data.new_password)

    def get_user_profile(self, user_id: int) -> UserSchema:
        """获取用户资料"""
        user = self.user_repo.get_by_id(user_id)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="用户不存在"
            )
        return UserSchema.model_validate(user)

    def update_user_profile(self, user_id: int, user_data: dict) -> UserSchema:
        """更新用户资料"""
        from kms.schemas.auth import UserUpdate

        user = self.user_repo.get_by_id(user_id)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="用户不存在"
            )

        # 验证邮箱唯一性（如果更新邮箱）
        if 'email' in user_data and user_data['email'] != user.email:
            if self.user_repo.exists_email(user_data['email'], exclude_user_id=user_id):
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="邮箱已被其他用户使用"
                )

        update_data = UserUpdate(**user_data)
        updated_user = self.user_repo.update(user_id, update_data)
        if not updated_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="更新失败"
            )

        return UserSchema.model_validate(updated_user)