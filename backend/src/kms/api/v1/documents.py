from typing import List, Optional
import os
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Query
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from kms.config.database import get_async_db
from kms.core.security import get_current_user, get_current_user_from_query_token
from kms.models.simple_user import User
from kms.schemas.document import (
    DocumentCreate,
    DocumentUpdate,
    DocumentResponse,
    DocumentSearchFilter,
    DocumentUploadResponse,
    CommentCreate,
    CommentUpdate,
    CommentResponse,
    FavoriteResponse,
    DocumentTagsUpdate
)
from kms.schemas.common import PaginationParams, DataResponse, ListResponse
from kms.services.document import document_service, comment_service, favorite_service

router = APIRouter()


@router.post("/", response_model=DataResponse[DocumentResponse])
async def create_document(
    document_data: DocumentCreate,
    db: Session = Depends(get_async_db),
    current_user: User = Depends(get_current_user)
):
    """创建文档"""
    document = document_service.create_document(
        db, document_data, current_user.id
    )
    return DataResponse(data=document, message="文档创建成功")


@router.post("/upload", response_model=DataResponse[DocumentUploadResponse])
async def upload_file(
    file: UploadFile = File(...),
    document_id: Optional[int] = Query(None),
    db: Session = Depends(get_async_db),
    current_user: User = Depends(get_current_user)
):
    """上传文件"""
    upload_result = document_service.upload_file(db, file, document_id, current_user.id)
    return DataResponse(data=upload_result, message="文件上传成功")


@router.get("/", response_model=ListResponse)
async def search_documents(
    q: Optional[str] = Query(None, description="搜索关键词"),
    uploader_id: Optional[int] = Query(None, description="上传者ID"),
    team_id: Optional[int] = Query(None, description="团队ID"),
    visibility: Optional[str] = Query(None, description="可见性"),
    status: Optional[str] = Query(None, description="状态"),
    file_type: Optional[str] = Query(None, description="文件类型"),
    tag_ids: Optional[List[int]] = Query(None, description="标签ID列表"),
    page: int = Query(1, ge=1, description="页码"),
    size: int = Query(20, ge=1, le=100, description="每页大小"),
    db: Session = Depends(get_async_db),
    current_user: User = Depends(get_current_user)
):
    """搜索文档"""
    # 构建搜索过滤条件
    filters = DocumentSearchFilter(
        query=q,
        uploader_id=uploader_id,
        team_id=team_id,
        visibility=visibility,
        status=status,
        file_type=file_type,
        tag_ids=tag_ids
    )

    # 构建分页参数
    pagination = PaginationParams(page=page, size=size)

    # 执行搜索
    result = document_service.search_documents(
        db, filters, pagination, current_user.id
    )

    return ListResponse(
        data=result.items,
        total=result.meta.total,
        page=result.meta.page,
        size=result.meta.size,
        message="搜索完成"
    )


@router.get("/my", response_model=ListResponse)
async def get_my_documents(
    page: int = Query(1, ge=1, description="页码"),
    size: int = Query(20, ge=1, le=100, description="每页大小"),
    db: Session = Depends(get_async_db),
    current_user: User = Depends(get_current_user)
):
    """获取我的文档"""
    pagination = PaginationParams(page=page, size=size)
    result = document_service.get_user_documents(
        db, current_user.id, pagination
    )

    return ListResponse(
        data=result.items,
        total=result.meta.total,
        page=result.meta.page,
        size=result.meta.size,
        message="获取成功"
    )


@router.get("/{document_id}", response_model=DataResponse[DocumentResponse])
async def get_document(
    document_id: int,
    db: Session = Depends(get_async_db),
    current_user: User = Depends(get_current_user)
):
    """获取文档详情"""
    document = document_service.get_document(
        db, document_id, current_user.id
    )
    return DataResponse(data=document, message="获取成功")


@router.put("/{document_id}", response_model=DataResponse[DocumentResponse])
async def update_document(
    document_id: int,
    document_data: DocumentUpdate,
    db: Session = Depends(get_async_db),
    current_user: User = Depends(get_current_user)
):
    """更新文档"""
    document = document_service.update_document(
        db, document_id, document_data, current_user.id
    )
    return DataResponse(data=document, message="更新成功")


@router.delete("/{document_id}", response_model=DataResponse[bool])
async def delete_document(
    document_id: int,
    hard: bool = Query(False, description="是否进行硬删除"),
    db: Session = Depends(get_async_db),
    current_user: User = Depends(get_current_user)
):
    """删除文档"""
    result = document_service.delete_document(
        db, document_id, current_user.id, hard
    )
    return DataResponse(data=result, message="删除成功")


@router.get("/{document_id}/content")
async def get_document_content(
    document_id: int,
    db: Session = Depends(get_async_db),
    current_user: User = Depends(get_current_user)
):
    """获取文档内容（在线预览）"""
    content = document_service.get_document_content(
        db, document_id, current_user.id
    )

    # 根据文件类型返回不同的响应
    mime_type = content["mime_type"] or ""

    if "text" in mime_type:
        return {
            "content": content["content"],
            "mime_type": content["mime_type"],
            "file_name": content["file_name"],
            "is_text": True,
            "preview_type": "text"
        }
    elif mime_type.startswith("image/"):
        return {
            "message": "图片文件，使用直接预览",
            "mime_type": content["mime_type"],
            "file_name": content["file_name"],
            "is_text": False,
            "preview_type": "image"
        }
    elif mime_type == "application/pdf":
        return {
            "message": "PDF文件，使用内嵌预览",
            "mime_type": content["mime_type"],
            "file_name": content["file_name"],
            "is_text": False,
            "preview_type": "pdf"
        }
    else:
        return {
            "message": "此文件类型不支持在线预览，请下载查看",
            "mime_type": content["mime_type"],
            "file_name": content["file_name"],
            "is_text": False,
            "preview_type": "unsupported"
        }


@router.get("/{document_id}/preview")
async def preview_document_file(
    document_id: int,
    db: Session = Depends(get_async_db),
    current_user: User = Depends(get_current_user_from_query_token)
):
    """直接返回文档文件用于预览（图片、PDF等）"""
    # 获取文档信息
    document = document_service.get_document(
        db, document_id, current_user.id, update_view_count=False
    )

    # 检查是否有文件路径
    if not document.file_path:
        raise HTTPException(status_code=404, detail="此文档尚未上传文件")

    # 检查文件是否存在
    if not os.path.exists(document.file_path):
        raise HTTPException(status_code=404, detail="文档文件已丢失")

    # 根据文件类型设置媒体类型
    media_type = document.mime_type or 'application/octet-stream'

    # 对于PDF等需要内联显示的文件，使用特殊的响应头
    headers = {
        "X-Content-Type-Options": "nosniff",
        "Cache-Control": "no-cache"
    }

    # 设置适当的Content-Disposition
    if media_type == "application/pdf":
        headers["Content-Disposition"] = "inline"
    else:
        headers["Content-Disposition"] = f"inline; filename=\"{document.file_name}\""

    return FileResponse(
        path=document.file_path,
        media_type=media_type,
        headers=headers
    )

@router.get("/{document_id}/download")
async def download_document(
    document_id: int,
    db: Session = Depends(get_async_db),
    current_user: User = Depends(get_current_user)
):
    """下载文档"""
    file_path = document_service.download_document(
        db, document_id, current_user.id
    )

    # 获取文档信息用于设置文件名
    document = document_service.get_document(
        db, document_id, current_user.id, update_view_count=False
    )

    return FileResponse(
        path=file_path,
        filename=document.file_name,
        media_type='application/octet-stream'
    )


@router.post("/{document_id}/view", response_model=DataResponse[bool])
async def view_document(
    document_id: int,
    db: Session = Depends(get_async_db),
    current_user: User = Depends(get_current_user)
):
    """记录文档查看"""
    # 这个接口用于记录查看但不返回文档内容
    document = document_service.get_document(
        db, document_id, current_user.id, update_view_count=True
    )
    return DataResponse(data=True, message="查看记录成功")


# 评论相关接口
@router.get("/{document_id}/comments", response_model=DataResponse[List[CommentResponse]])
async def get_document_comments(
    document_id: int,
    db: Session = Depends(get_async_db),
    current_user: User = Depends(get_current_user)
):
    """获取文档评论"""
    comments = comment_service.get_document_comments(
        db, document_id, current_user.id
    )
    comment_responses = [CommentResponse.model_validate(comment) for comment in comments]
    return DataResponse(data=comment_responses, message="获取成功")


@router.post("/{document_id}/comments", response_model=DataResponse[CommentResponse])
async def create_comment(
    document_id: int,
    comment_data: CommentCreate,
    db: Session = Depends(get_async_db),
    current_user: User = Depends(get_current_user)
):
    """创建评论"""
    # 确保评论属于指定文档
    comment_data.document_id = document_id
    comment = comment_service.create_comment(
        db, comment_data, current_user.id
    )
    return DataResponse(
        data=CommentResponse.model_validate(comment),
        message="评论创建成功"
    )


@router.put("/comments/{comment_id}", response_model=DataResponse[CommentResponse])
async def update_comment(
    comment_id: int,
    comment_data: CommentUpdate,
    db: Session = Depends(get_async_db),
    current_user: User = Depends(get_current_user)
):
    """更新评论"""
    comment = comment_service.update_comment(
        db, comment_id, comment_data, current_user.id
    )
    return DataResponse(
        data=CommentResponse.model_validate(comment),
        message="评论更新成功"
    )


@router.delete("/comments/{comment_id}", response_model=DataResponse[bool])
async def delete_comment(
    comment_id: int,
    db: Session = Depends(get_async_db),
    current_user: User = Depends(get_current_user)
):
    """删除评论"""
    result = comment_service.delete_comment(
        db, comment_id, current_user.id
    )
    return DataResponse(data=result, message="评论删除成功")


# 权限管理相关接口
@router.get("/{document_id}/permissions", response_model=DataResponse[List])
async def get_document_permissions(
    document_id: int,
    db: Session = Depends(get_async_db),
    current_user: User = Depends(get_current_user)
):
    """获取文档权限列表"""
    # 检查是否有权限管理此文档
    document = document_service.get_document(
        db, document_id, current_user.id, update_view_count=False
    )

    # 只有文档所有者或管理员可以查看权限列表
    if document.uploader_id != current_user.id:
        # TODO: 检查是否为管理员
        raise HTTPException(status_code=403, detail="无权限管理此文档")

    from kms.repositories.document import permission_repository
    permissions = permission_repository.get_document_permissions(db, document_id)

    return DataResponse(data=permissions, message="获取成功")


@router.post("/{document_id}/permissions", response_model=DataResponse)
async def grant_document_permission(
    document_id: int,
    request: dict,
    db: Session = Depends(get_async_db),
    current_user: User = Depends(get_current_user)
):
    """授予文档权限"""
    # 检查是否有权限管理此文档
    document = document_service.get_document(
        db, document_id, current_user.id, update_view_count=False
    )

    # 只有文档所有者或管理员可以授权
    if document.uploader_id != current_user.id:
        # TODO: 检查是否为管理员
        raise HTTPException(status_code=403, detail="无权限管理此文档")

    user_id = request.get("user_id")
    permission_type = request.get("permission_type")

    if not user_id or not permission_type:
        raise HTTPException(status_code=400, detail="缺少用户ID或权限类型")

    # 检查权限类型是否有效
    if permission_type not in ["read", "write", "admin"]:
        raise HTTPException(status_code=400, detail="无效的权限类型")

    from kms.repositories.document import permission_repository
    permission = permission_repository.grant_permission(
        db, user_id, document_id, permission_type, current_user.id
    )

    return DataResponse(data=permission, message="授权成功")


@router.delete("/{document_id}/permissions/{user_id}", response_model=DataResponse[bool])
async def revoke_document_permission(
    document_id: int,
    user_id: int,
    db: Session = Depends(get_async_db),
    current_user: User = Depends(get_current_user)
):
    """撤销文档权限"""
    # 检查是否有权限管理此文档
    document = document_service.get_document(
        db, document_id, current_user.id, update_view_count=False
    )

    # 只有文档所有者或管理员可以撤销权限
    if document.uploader_id != current_user.id:
        # TODO: 检查是否为管理员
        raise HTTPException(status_code=403, detail="无权限管理此文档")

    from kms.repositories.document import permission_repository
    result = permission_repository.revoke_permission(db, user_id, document_id)

    return DataResponse(data=result, message="撤销成功")
@router.post("/{document_id}/favorite", response_model=DataResponse[bool])
async def toggle_favorite(
    document_id: int,
    db: Session = Depends(get_async_db),
    current_user: User = Depends(get_current_user)
):
    """切换收藏状态"""
    is_favorited = favorite_service.toggle_favorite(
        db, document_id, current_user.id
    )
    message = "收藏成功" if is_favorited else "取消收藏成功"
    return DataResponse(data=is_favorited, message=message)


@router.get("/favorites/my", response_model=ListResponse)
async def get_my_favorites(
    page: int = Query(1, ge=1, description="页码"),
    size: int = Query(20, ge=1, le=100, description="每页大小"),
    db: Session = Depends(get_async_db),
    current_user: User = Depends(get_current_user)
):
    """获取我的收藏"""
    pagination = PaginationParams(page=page, size=size)
    result = favorite_service.get_user_favorites(
        db, current_user.id, pagination
    )

    return ListResponse(
        data=result.items,
        total=result.meta.total,
        page=result.meta.page,
        size=result.meta.size,
        message="获取成功"
    )


@router.put("/{document_id}/tags", response_model=DataResponse[DocumentResponse])
async def update_document_tags(
    document_id: int,
    tags_data: DocumentTagsUpdate,
    db: Session = Depends(get_async_db),
    current_user: User = Depends(get_current_user)
):
    """更新文档标签"""
    document = document_service.update_document_tags(
        db, document_id, tags_data.tag_ids, current_user.id
    )
    return DataResponse(data=document, message="标签更新成功")