from fastapi import Depends
from sqlalchemy.orm import Session
from typing import Generator, Optional
from kms.config.database import get_db
from kms.core.security import get_current_user_id


def get_current_user(
    db: Session = Depends(get_db),
    current_user_id: int = Depends(get_current_user_id)
):
    """获取当前用户（后续实现用户模型后完善）"""
    # TODO: 实现用户查询逻辑
    return {"id": current_user_id}


def get_current_active_user(
    current_user: dict = Depends(get_current_user),
):
    """获取当前活跃用户"""
    # TODO: 检查用户是否活跃
    return current_user


def get_current_admin_user(
    current_user: dict = Depends(get_current_user),
):
    """获取当前管理员用户"""
    # TODO: 检查用户是否为管理员
    return current_user