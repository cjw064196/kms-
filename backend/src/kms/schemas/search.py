from pydantic import BaseModel, Field
from typing import Optional, List, Union, Any
from datetime import datetime
from enum import Enum

from kms.schemas.document import DocumentResponse
from kms.schemas.tag import TagResponse
from kms.schemas.team import TeamResponse
from kms.schemas.common import PaginationResponse


class SearchType(str, Enum):
    """搜索类型枚举"""
    ALL = "all"          # 全部
    DOCUMENTS = "documents"  # 文档
    TAGS = "tags"        # 标签
    TEAMS = "teams"      # 团队
    USERS = "users"      # 用户


class SearchSortBy(str, Enum):
    """搜索排序字段"""
    RELEVANCE = "relevance"    # 相关性（默认）
    CREATED_AT = "created_at"  # 创建时间
    UPDATED_AT = "updated_at"  # 更新时间
    TITLE = "title"           # 标题
    POPULARITY = "popularity"  # 热度


class SearchOrder(str, Enum):
    """搜索排序方向"""
    ASC = "asc"   # 升序
    DESC = "desc" # 降序


class SearchParams(BaseModel):
    """搜索参数"""
    query: str = Field(..., min_length=1, max_length=500, description="搜索关键词")
    search_type: SearchType = Field(SearchType.ALL, description="搜索类型")
    sort_by: SearchSortBy = Field(SearchSortBy.RELEVANCE, description="排序字段")
    sort_order: SearchOrder = Field(SearchOrder.DESC, description="排序方向")

    # 过滤条件
    team_id: Optional[int] = Field(None, description="团队ID筛选")
    uploader_id: Optional[int] = Field(None, description="上传者ID筛选")
    tag_ids: Optional[List[int]] = Field(None, description="标签ID列表筛选")
    file_types: Optional[List[str]] = Field(None, description="文件类型筛选")
    start_date: Optional[datetime] = Field(None, description="开始日期筛选")
    end_date: Optional[datetime] = Field(None, description="结束日期筛选")

    # 分页
    page: int = Field(1, ge=1, description="页码")
    size: int = Field(20, ge=1, le=100, description="每页数量")


class SearchResultItem(BaseModel):
    """搜索结果项"""
    id: int
    type: SearchType
    title: str
    description: Optional[str] = None
    content: Optional[str] = None  # 搜索匹配的内容片段
    score: float = 0.0  # 相关性评分
    highlight: Optional[str] = None  # 高亮显示的匹配文本
    created_at: datetime
    updated_at: Optional[datetime] = None

    # 类型特定字段
    data: Union[DocumentResponse, TagResponse, TeamResponse] = Field(..., description="具体数据")

    class Config:
        from_attributes = True


class SearchResult(BaseModel):
    """搜索结果"""
    query: str
    search_type: SearchType
    total: int
    items: List[SearchResultItem]

    # 统计信息
    document_count: int = 0
    tag_count: int = 0
    team_count: int = 0
    user_count: int = 0

    # 搜索建议
    suggestions: List[str] = []

    # 分页信息
    page: int
    size: int
    pages: int
    has_next: bool
    has_prev: bool


class SearchSuggestion(BaseModel):
    """搜索建议"""
    text: str
    count: int = 0  # 匹配数量
    type: SearchType


class SearchHistory(BaseModel):
    """搜索历史"""
    id: int
    user_id: int
    query: str
    search_type: SearchType
    result_count: int
    created_at: datetime

    class Config:
        from_attributes = True


class PopularSearch(BaseModel):
    """热门搜索"""
    query: str
    count: int
    last_searched: datetime