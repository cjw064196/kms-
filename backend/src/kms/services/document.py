from typing import List, Optional, Dict, Any
from fastapi import HTTPException, UploadFile
from sqlalchemy.orm import Session
import os
import uuid
import mimetypes
from datetime import datetime

from kms.models.document import Document, DocumentVersion, Comment, Favorite, Permission
from kms.repositories.document import (
    document_repository,
    document_version_repository,
    comment_repository,
    favorite_repository,
    permission_repository
)
from kms.schemas.document import (
    DocumentCreate,
    DocumentUpdate,
    DocumentResponse,
    DocumentSearchFilter,
    CommentCreate,
    CommentUpdate,
    PermissionCreate,
    PermissionUpdate,
    DocumentUploadResponse
)
from kms.schemas.common import PaginationParams, PaginationMeta, PaginationResponse
from kms.core.exceptions import KMSException
from kms.config.settings import get_settings


class DocumentService:
    """文档服务类（同步版本）"""

    def __init__(self):
        self.settings = get_settings()
        self.upload_dir = self.settings.upload_dir
        self.max_file_size = self.settings.max_file_size
        self.allowed_file_types = self.settings.get_allowed_file_types()

    def _convert_document_to_response(self, doc) -> DocumentResponse:
        """将文档对象转换为响应模型"""
        doc_dict = {
            'id': doc.id,
            'title': doc.title,
            'description': doc.description,
            'content': doc.content,
            'file_path': doc.file_path,
            'file_name': doc.file_name,
            'file_type': doc.file_type,
            'file_size': doc.file_size,
            'mime_type': doc.mime_type,
            'uploader_id': doc.uploader_id,
            'team_id': doc.team_id,
            'visibility': doc.visibility,
            'status': doc.status,
            'download_count': doc.download_count,
            'view_count': doc.view_count,
            'created_at': doc.created_at,
            'updated_at': doc.updated_at,
            'uploader': doc.uploader,
            'tags': [document_tag.tag for document_tag in doc.document_tags] if hasattr(doc, 'document_tags') else []
        }

        # 处理收藏状态
        if hasattr(doc, 'is_favorited'):
            doc_dict['is_favorited'] = doc.is_favorited

        return DocumentResponse.model_validate(doc_dict)

    def create_document(
        self,
        db: Session,
        document_data: DocumentCreate,
        uploader_id: int
    ) -> DocumentResponse:
        """创建文档"""
        # 创建文档记录
        document = document_repository.create(
            db,
            **document_data.model_dump(),
            uploader_id=uploader_id
        )

        # 获取完整的文档信息
        document_with_relations = document_repository.get_by_id_with_relations(
            db, document.id, ["uploader", "tags"]
        )

        return self._convert_document_to_response(document_with_relations)

    def upload_file(
        self,
        db: Session,
        file: UploadFile,
        document_id: Optional[int] = None,
        uploader_id: Optional[int] = None
    ) -> DocumentUploadResponse:
        """上传文件"""
        # 验证文件类型
        if file.content_type not in self.allowed_file_types:
            raise KMSException(
                message="不支持的文件类型",
                detail=f"允许的类型: {', '.join(self.allowed_file_types)}"
            )

        # 读取文件内容并验证大小
        content = file.file.read()
        if len(content) > self.max_file_size:
            raise KMSException(
                message="文件大小超过限制",
                detail=f"最大允许大小: {self.max_file_size / 1024 / 1024:.1f}MB"
            )

        # 生成唯一文件名
        file_extension = os.path.splitext(file.filename)[1]
        unique_filename = f"{uuid.uuid4()}{file_extension}"

        # 根据文件扩展名确定正确的MIME类型
        mime_type, _ = mimetypes.guess_type(file.filename)
        if not mime_type:
            # 如果无法通过扩展名确定，使用浏览器提供的类型
            mime_type = file.content_type or "application/octet-stream"

        # 创建上传目录
        upload_path = os.path.join(self.upload_dir, "documents")
        os.makedirs(upload_path, exist_ok=True)

        # 保存文件
        file_path = os.path.join(upload_path, unique_filename)
        with open(file_path, "wb") as f:
            f.write(content)

        # 处理文档记录
        document = None
        if document_id:
            # 更新现有文档的文件信息
            document = document_repository.get_by_id(db, document_id)
            if document:
                update_data = {
                    "file_path": file_path,
                    "file_name": file.filename,
                    "file_size": len(content),
                    "mime_type": mime_type
                }
                document = document_repository.update(db, document_id, update_data)
        elif uploader_id:
            # 自动创建文档记录
            document_data = DocumentCreate(
                title=file.filename,
                description=f"自动上传的文件: {file.filename}",
                file_path=file_path,
                file_name=file.filename,
                file_size=len(content),
                mime_type=mime_type,
                visibility="team",
                status="active"
            )
            document = document_repository.create(
                db,
                **document_data.model_dump(),
                uploader_id=uploader_id
            )

        return DocumentUploadResponse(
            message="文件上传成功",
            file_path=file_path,
            file_name=file.filename,
            file_size=len(content),
            mime_type=mime_type,
            document_id=document.id if document else None
        )

    def get_document(
        self,
        db: Session,
        document_id: int,
        user_id: int,
        update_view_count: bool = True
    ) -> DocumentResponse:
        """获取文档详情"""
        document = document_repository.get_by_id_with_relations(
            db, document_id, ["uploader", "tags"]
        )

        if not document:
            raise HTTPException(status_code=404, detail="文档不存在")

        # 检查权限
        if not self._check_read_permission(db, document, user_id):
            raise HTTPException(status_code=403, detail="无权限访问此文档")

        # 更新查看次数
        if update_view_count:
            document_repository.update_view_count(db, document_id)

        return self._convert_document_to_response(document)

    def update_document(
        self,
        db: Session,
        document_id: int,
        document_data: DocumentUpdate,
        user_id: int
    ) -> DocumentResponse:
        """更新文档"""
        document = document_repository.get_by_id(db, document_id)
        if not document:
            raise HTTPException(status_code=404, detail="文档不存在")

        # 检查权限
        if not self._check_write_permission(db, document, user_id):
            raise HTTPException(status_code=403, detail="无权限修改此文档")

        # 更新文档
        update_data = document_data.model_dump(exclude_unset=True)
        updated_document = document_repository.update(
            db, db_obj=document, obj_in=update_data
        )

        # 获取完整信息
        document_with_relations = document_repository.get_by_id_with_relations(
            db, updated_document.id, ["uploader", "tags"]
        )

        return self._convert_document_to_response(document_with_relations)

    def delete_document(
        self,
        db: Session,
        document_id: int,
        user_id: int,
        hard: bool = False
    ) -> bool:
        """删除文档"""
        document = document_repository.get_by_id(db, document_id)
        if not document:
            raise HTTPException(status_code=404, detail="文档不存在")

        # 检查权限（只有上传者和管理员可以删除）
        if document.uploader_id != user_id:
            # TODO: 检查是否为管理员
            raise HTTPException(status_code=403, detail="无权限删除此文档")

        if hard:
            from pathlib import Path
            file_removed = True
            if document.file_path:
                p = Path(document.file_path)
                if not p.is_absolute():
                    p = Path.cwd() / p
                if p.exists():
                    try:
                        p.unlink()
                    except Exception:
                        file_removed = False
            if not document_repository.delete(db, id=document_id):
                raise HTTPException(status_code=500, detail="文档删除失败")
            if document.file_path and not file_removed:
                raise HTTPException(status_code=500, detail="文件删除失败")
            return True
        else:
            document_repository.update(
                db, db_obj=document, obj_in={"status": "deleted"}
            )
            return True

    def search_documents(
        self,
        db: Session,
        filters: DocumentSearchFilter,
        pagination: PaginationParams,
        user_id: int
    ) -> PaginationResponse:
        """搜索文档"""
        # 获取文档列表
        documents = document_repository.search_documents(
            db,
            filters,
            skip=pagination.offset,
            limit=pagination.size,
            user_id=user_id
        )

        # 获取总数
        total = document_repository.count_search_documents(
            db, filters, user_id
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

        # 转换为响应模型，使用统一的转换方法
        items = [self._convert_document_to_response(doc) for doc in documents]

        return PaginationResponse(meta=meta, items=items)

    def get_user_documents(
        self,
        db: Session,
        user_id: int,
        pagination: PaginationParams
    ) -> PaginationResponse:
        """获取用户上传的文档"""
        documents = document_repository.get_user_documents(
            db, user_id, skip=pagination.offset, limit=pagination.size
        )

        # 获取总数
        total = document_repository.count(
            db, filters={"uploader_id": user_id}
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

        items = []
        for doc in documents:
            # 处理字典格式的文档数据
            if isinstance(doc, dict):
                # 从数据库获取完整的文档对象以获取标签
                full_doc = document_repository.get_by_id_with_relations(
                    db, doc['id'], ['uploader', 'tags']
                )
                if full_doc:
                    doc_dict = doc.copy()
                    doc_dict['uploader'] = full_doc.uploader
                    doc_dict['tags'] = [document_tag.tag for document_tag in full_doc.document_tags] if hasattr(full_doc, 'document_tags') else []
                    items.append(DocumentResponse.model_validate(doc_dict))
            else:
                # 处理模型对象
                doc_dict = {
                    'id': doc.id,
                    'title': doc.title,
                    'description': doc.description,
                    'content': doc.content,
                    'file_path': doc.file_path,
                    'file_name': doc.file_name,
                    'file_type': doc.file_type,
                    'file_size': doc.file_size,
                    'mime_type': doc.mime_type,
                    'uploader_id': doc.uploader_id,
                    'team_id': doc.team_id,
                    'visibility': doc.visibility,
                    'status': doc.status,
                    'download_count': doc.download_count,
                    'view_count': doc.view_count,
                    'created_at': doc.created_at,
                    'updated_at': doc.updated_at,
                    'uploader': doc.uploader,
                    'tags': [document_tag.tag for document_tag in doc.document_tags] if hasattr(doc, 'document_tags') else []
                }
                if hasattr(doc, 'is_favorited'):
                    doc_dict['is_favorited'] = doc.is_favorited
                items.append(DocumentResponse.model_validate(doc_dict))

        return PaginationResponse(meta=meta, items=items)

    def download_document(
        self,
        db: Session,
        document_id: int,
        user_id: int
    ) -> str:
        """下载文档"""
        document = document_repository.get_by_id(db, document_id)
        if not document:
            raise HTTPException(status_code=404, detail="文档不存在")

        # 检查权限
        if not self._check_read_permission(db, document, user_id):
            raise HTTPException(status_code=403, detail="无权限下载此文档")

        # 检查文件是否存在
        if not document.file_path or not os.path.exists(document.file_path):
            raise HTTPException(status_code=404, detail="文件不存在")

        # 更新下载次数
        document_repository.update_download_count(db, document_id)

        return document.file_path

    def get_document_content(
        self,
        db: Session,
        document_id: int,
        user_id: int
    ) -> dict:
        """获取文档内容（用于在线预览）"""
        document = document_repository.get_by_id(db, document_id)
        if not document:
            raise HTTPException(status_code=404, detail="文档不存在")

        # 检查权限
        if not self._check_read_permission(db, document, user_id):
            raise HTTPException(status_code=403, detail="无权限查看此文档")

        result = {
            "file_name": document.file_name or document.title,
            "mime_type": document.mime_type or "application/octet-stream",
            "content": None,
            "is_text": False,
            "message": None
        }

        # 如果没有文件路径，返回提示信息
        if not document.file_path:
            result["message"] = "此文档尚未上传文件，无法预览"
            return result

        # 检查文件是否存在
        if not os.path.exists(document.file_path):
            result["message"] = "文档文件已丢失，请联系管理员"
            return result

        # 尝试读取文本文件内容
        if document.mime_type and "text" in document.mime_type:
            result["is_text"] = True
            try:
                with open(document.file_path, 'r', encoding='utf-8') as f:
                    result["content"] = f.read()
            except UnicodeDecodeError:
                # 如果UTF-8失败，尝试其他编码
                try:
                    with open(document.file_path, 'r', encoding='gbk') as f:
                        result["content"] = f.read()
                except UnicodeDecodeError:
                    result["content"] = "无法解码文件内容"
            except Exception as e:
                result["content"] = f"读取文件失败: {str(e)}"

        return result

    def _check_read_permission(
        self,
        db: Session,
        document: Document,
        user_id: int
    ) -> bool:
        """检查读取权限"""
        # 公开文档
        if document.visibility == "public":
            return True

        # 文档上传者
        if document.uploader_id == user_id:
            return True

        # 团队文档（需要检查用户是否在团队中）
        if document.visibility == "team" and document.team_id:
            # TODO: 检查用户是否在团队中
            pass

        # 检查特定权限
        permission = permission_repository.check_user_permission(
            db, user_id, document.id
        )
        if permission and permission.permission_type in ["read", "write", "admin"]:
            return True

        return False

    def _check_write_permission(
        self,
        db: Session,
        document: Document,
        user_id: int
    ) -> bool:
        """检查写入权限"""
        # 文档上传者
        if document.uploader_id == user_id:
            return True

        # 检查特定权限
        permission = permission_repository.check_user_permission(
            db, user_id, document.id
        )
        if permission and permission.permission_type in ["write", "admin"]:
            return True

        return False

    def update_document_tags(
        self,
        db: Session,
        document_id: int,
        tag_ids: List[int],
        user_id: int
    ) -> DocumentResponse:
        """更新文档标签"""
        # 检查文档是否存在和权限
        document = document_repository.get_by_id(db, document_id)
        if not document:
            raise HTTPException(status_code=404, detail="文档不存在")

        # 检查用户是否有权限修改标签
        if not self._check_write_permission(db, document, user_id):
            raise HTTPException(status_code=403, detail="无权限修改文档标签")

        # 删除现有标签关联
        document_repository.remove_all_document_tags(db, document_id)

        # 添加新的标签关联
        for tag_id in tag_ids:
            document_repository.add_document_tag(db, document_id, tag_id)

        # 获取更新后的文档（包含标签）
        updated_document = document_repository.get_by_id_with_relations(
            db, document_id, ["uploader", "tags"]
        )

        return self._convert_document_to_response(updated_document)


class CommentService:
    """评论服务类（同步版本）"""

    def create_comment(
        self,
        db: Session,
        comment_data: CommentCreate,
        user_id: int
    ) -> Comment:
        """创建评论"""
        # 检查文档是否存在
        document = document_repository.get_by_id(db, comment_data.document_id)
        if not document:
            raise HTTPException(status_code=404, detail="文档不存在")

        # 创建评论
        comment = comment_repository.create(
            db,
            **comment_data.model_dump(),
            user_id=user_id
        )

        return comment

    def get_document_comments(
        self,
        db: Session,
        document_id: int,
        user_id: int
    ) -> List[Comment]:
        """获取文档评论"""
        # 检查文档权限
        document = document_repository.get_by_id(db, document_id)
        if not document:
            raise HTTPException(status_code=404, detail="文档不存在")

        # TODO: 检查读取权限

        return comment_repository.get_document_comments(db, document_id)

    def update_comment(
        self,
        db: Session,
        comment_id: int,
        comment_data: CommentUpdate,
        user_id: int
    ) -> Comment:
        """更新评论"""
        comment = comment_repository.get_by_id(db, comment_id)
        if not comment:
            raise HTTPException(status_code=404, detail="评论不存在")

        # 只有评论作者可以修改
        if comment.user_id != user_id:
            raise HTTPException(status_code=403, detail="无权限修改此评论")

        update_data = comment_data.model_dump(exclude_unset=True)
        return comment_repository.update(db, db_obj=comment, obj_in=update_data)

    def delete_comment(
        self,
        db: Session,
        comment_id: int,
        user_id: int
    ) -> bool:
        """删除评论"""
        comment = comment_repository.get_by_id(db, comment_id)
        if not comment:
            raise HTTPException(status_code=404, detail="评论不存在")

        # 只有评论作者可以删除
        if comment.user_id != user_id:
            raise HTTPException(status_code=403, detail="无权限删除此评论")

        # 软删除
        comment_repository.update(
            db, db_obj=comment, obj_in={"is_deleted": True}
        )

        return True


class FavoriteService:
    """收藏服务类（同步版本）"""

    def toggle_favorite(
        self,
        db: Session,
        document_id: int,
        user_id: int
    ) -> bool:
        """切换收藏状态"""
        # 检查文档是否存在
        document = document_repository.get_by_id(db, document_id)
        if not document:
            raise HTTPException(status_code=404, detail="文档不存在")

        return favorite_repository.toggle_favorite(db, user_id, document_id)

    def get_user_favorites(
        self,
        db: Session,
        user_id: int,
        pagination: PaginationParams
    ) -> PaginationResponse:
        """获取用户收藏列表"""
        favorites = favorite_repository.get_user_favorites(
            db, user_id, skip=pagination.offset, limit=pagination.size
        )

        # 获取总数
        total = favorite_repository.count(
            db, filters={"user_id": user_id}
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

        return PaginationResponse(meta=meta, items=favorites)


# 创建服务实例
document_service = DocumentService()
comment_service = CommentService()
favorite_service = FavoriteService()