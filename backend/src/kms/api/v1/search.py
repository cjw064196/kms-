from typing import List, Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from kms.config.database import get_db
from kms.core.security import get_current_user
from kms.models.simple_user import User
from kms.services.search import search_service
from kms.schemas.search import (
    SearchParams, SearchResult, SearchType, SearchSortBy, SearchOrder,
    SearchSuggestion
)
from kms.schemas.common import DataResponse
from datetime import datetime

router = APIRouter()


@router.get("/", response_model=DataResponse[SearchResult])
async def search(
    q: str = Query(..., min_length=1, description="搜索关键词"),
    search_type: SearchType = Query(SearchType.ALL, description="搜索类型"),
    sort_by: SearchSortBy = Query(SearchSortBy.RELEVANCE, description="排序字段"),
    sort_order: SearchOrder = Query(SearchOrder.DESC, description="排序方向"),

    # 过滤参数
    team_id: Optional[int] = Query(None, description="团队ID筛选"),
    uploader_id: Optional[int] = Query(None, description="上传者ID筛选"),
    tag_ids: Optional[str] = Query(None, description="标签ID列表（逗号分隔）"),
    file_types: Optional[str] = Query(None, description="文件类型列表（逗号分隔）"),
    start_date: Optional[datetime] = Query(None, description="开始日期"),
    end_date: Optional[datetime] = Query(None, description="结束日期"),

    # 分页参数
    page: int = Query(1, ge=1, description="页码"),
    size: int = Query(20, ge=1, le=100, description="每页数量"),

    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """统一搜索接口"""

    # 处理标签ID列表
    tag_id_list = None
    if tag_ids:
        try:
            tag_id_list = [int(tid.strip()) for tid in tag_ids.split(",") if tid.strip()]
        except ValueError:
            tag_id_list = None

    # 处理文件类型列表
    file_type_list = None
    if file_types:
        file_type_list = [ft.strip() for ft in file_types.split(",") if ft.strip()]

    # 构建搜索参数
    search_params = SearchParams(
        query=q,
        search_type=search_type,
        sort_by=sort_by,
        sort_order=sort_order,
        team_id=team_id,
        uploader_id=uploader_id,
        tag_ids=tag_id_list,
        file_types=file_type_list,
        start_date=start_date,
        end_date=end_date,
        page=page,
        size=size
    )

    # 执行搜索
    result = search_service.search(db, search_params, current_user.id)

    return DataResponse(
        data=result,
        message=f"搜索完成，找到 {result.total} 个结果"
    )


@router.get("/suggestions", response_model=DataResponse[List[SearchSuggestion]])
async def get_search_suggestions(
    prefix: str = Query(..., min_length=1, max_length=50, description="搜索前缀"),
    limit: int = Query(10, ge=1, le=20, description="建议数量"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取搜索建议"""
    suggestions = search_service.get_search_suggestions_by_prefix(
        db, prefix, limit
    )

    return DataResponse(
        data=suggestions,
        message="搜索建议获取成功"
    )


@router.get("/popular", response_model=DataResponse[List[str]])
async def get_popular_searches(
    limit: int = Query(10, ge=1, le=20, description="热门搜索数量"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取热门搜索"""
    popular_searches = search_service.get_popular_searches(db, limit)

    return DataResponse(
        data=popular_searches,
        message="热门搜索获取成功"
    )


@router.get("/documents", response_model=DataResponse[SearchResult])
async def search_documents(
    q: str = Query(..., min_length=1, description="搜索关键词"),
    team_id: Optional[int] = Query(None, description="团队ID筛选"),
    uploader_id: Optional[int] = Query(None, description="上传者ID筛选"),
    file_types: Optional[str] = Query(None, description="文件类型列表（逗号分隔）"),
    start_date: Optional[datetime] = Query(None, description="开始日期"),
    end_date: Optional[datetime] = Query(None, description="结束日期"),
    page: int = Query(1, ge=1, description="页码"),
    size: int = Query(20, ge=1, le=100, description="每页数量"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """搜索文档"""
    file_type_list = None
    if file_types:
        file_type_list = [ft.strip() for ft in file_types.split(",") if ft.strip()]

    search_params = SearchParams(
        query=q,
        search_type=SearchType.DOCUMENTS,
        team_id=team_id,
        uploader_id=uploader_id,
        file_types=file_type_list,
        start_date=start_date,
        end_date=end_date,
        page=page,
        size=size
    )

    result = search_service.search(db, search_params, current_user.id)

    return DataResponse(
        data=result,
        message=f"文档搜索完成，找到 {result.document_count} 个文档"
    )


@router.get("/tags", response_model=DataResponse[SearchResult])
async def search_tags(
    q: str = Query(..., min_length=1, description="搜索关键词"),
    team_id: Optional[int] = Query(None, description="团队ID筛选"),
    page: int = Query(1, ge=1, description="页码"),
    size: int = Query(20, ge=1, le=100, description="每页数量"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """搜索标签"""
    search_params = SearchParams(
        query=q,
        search_type=SearchType.TAGS,
        team_id=team_id,
        page=page,
        size=size
    )

    result = search_service.search(db, search_params, current_user.id)

    return DataResponse(
        data=result,
        message=f"标签搜索完成，找到 {result.tag_count} 个标签"
    )


@router.get("/teams", response_model=DataResponse[SearchResult])
async def search_teams(
    q: str = Query(..., min_length=1, description="搜索关键词"),
    page: int = Query(1, ge=1, description="页码"),
    size: int = Query(20, ge=1, le=100, description="每页数量"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """搜索团队"""
    search_params = SearchParams(
        query=q,
        search_type=SearchType.TEAMS,
        page=page,
        size=size
    )

    result = search_service.search(db, search_params, current_user.id)

    return DataResponse(
        data=result,
        message=f"团队搜索完成，找到 {result.team_count} 个团队"
    )