from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from kms.config.database import get_db
from kms.services.auth import AuthService
from kms.schemas.auth import (
    UserCreate, UserLogin, Token, ChangePassword,
    User as UserSchema, UserUpdate
)
from kms.schemas.common import DataResponse
from kms.core.security import get_current_user
from kms.models.simple_user import User

router = APIRouter()


@router.post("/register", response_model=UserSchema, status_code=status.HTTP_201_CREATED)
async def register(
    user_data: UserCreate,
    db: Session = Depends(get_db)
):
    """用户注册"""
    auth_service = AuthService(db)
    return auth_service.register(user_data)


@router.post("/login", response_model=Token)
async def login(
    login_data: UserLogin,
    db: Session = Depends(get_db)
):
    """用户登录"""
    auth_service = AuthService(db)
    return auth_service.login(login_data)


@router.post("/refresh", response_model=Token)
async def refresh_token(
    refresh_token: str,
    db: Session = Depends(get_db)
):
    """刷新访问令牌"""
    auth_service = AuthService(db)
    return auth_service.refresh_token(refresh_token)


@router.get("/me", response_model=DataResponse[UserSchema])
async def get_current_user_profile(
    current_user: User = Depends(get_current_user)
):
    """获取当前用户信息"""
    return DataResponse(data=UserSchema.model_validate(current_user), message="获取用户信息成功")


@router.put("/me", response_model=UserSchema)
async def update_current_user_profile(
    user_data: UserUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """更新当前用户信息"""
    auth_service = AuthService(db)
    return auth_service.update_user_profile(
        current_user.id,
        user_data.model_dump(exclude_unset=True)
    )


@router.post("/change-password")
async def change_password(
    password_data: ChangePassword,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """修改密码"""
    auth_service = AuthService(db)
    success = auth_service.change_password(current_user.id, password_data)

    if success:
        return {"message": "密码修改成功"}
    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="密码修改失败"
        )


@router.post("/logout")
async def logout(
    current_user: User = Depends(get_current_user)
):
    """用户登出（客户端需要删除令牌）"""
    return {"message": "登出成功"}