from typing import List, Dict, Any, Optional, Union
from sqlalchemy.orm import Session
from sqlalchemy import text, func, or_, and_
import re
from datetime import datetime

from kms.schemas.search import (
    SearchParams, SearchResult, SearchResultItem, SearchType,
    SearchSortBy, SearchOrder, SearchSuggestion
)
from kms.schemas.document import DocumentResponse
from kms.schemas.tag import TagResponse
from kms.schemas.team import TeamResponse
from kms.repositories.document import document_repository
from kms.repositories.tag import tag_repository
from kms.repositories.team import team_repository


class SearchService:
    """搜索服务类"""

    def __init__(self):
        self.search_weights = {
            "title": 3.0,      # 标题权重最高
            "description": 2.0, # 描述权重中等
            "content": 1.0,     # 内容权重基础
            "tags": 2.5,        # 标签权重较高
            "filename": 2.5     # 文件名权重较高
        }

    def search(
        self,
        db: Session,
        search_params: SearchParams,
        user_id: int
    ) -> SearchResult:
        """统一搜索功能"""
        query = search_params.query.strip()

        # 记录搜索历史
        self._record_search_history(db, user_id, search_params)

        # 根据搜索类型分发搜索
        if search_params.search_type == SearchType.ALL:
            return self._search_all(db, search_params, user_id)
        elif search_params.search_type == SearchType.DOCUMENTS:
            return self._search_documents(db, search_params, user_id)
        elif search_params.search_type == SearchType.TAGS:
            return self._search_tags(db, search_params, user_id)
        elif search_params.search_type == SearchType.TEAMS:
            return self._search_teams(db, search_params, user_id)
        else:
            return self._empty_result(search_params)

    def _search_all(
        self,
        db: Session,
        search_params: SearchParams,
        user_id: int
    ) -> SearchResult:
        """搜索所有类型"""
        all_results = []

        # 分别搜索各类型
        doc_params = SearchParams(**search_params.model_dump())
        doc_params.search_type = SearchType.DOCUMENTS
        doc_params.size = min(search_params.size, 50)  # 限制单类型结果数量

        tag_params = SearchParams(**search_params.model_dump())
        tag_params.search_type = SearchType.TAGS
        tag_params.size = min(search_params.size // 2, 20)

        team_params = SearchParams(**search_params.model_dump())
        team_params.search_type = SearchType.TEAMS
        team_params.size = min(search_params.size // 3, 10)

        # 获取各类型结果
        doc_results = self._search_documents(db, doc_params, user_id)
        tag_results = self._search_tags(db, tag_params, user_id)
        team_results = self._search_teams(db, team_params, user_id)

        # 合并结果
        all_results.extend(doc_results.items)
        all_results.extend(tag_results.items)
        all_results.extend(team_results.items)

        # 按相关性排序
        all_results.sort(key=lambda x: x.score, reverse=True)

        # 分页处理
        start = (search_params.page - 1) * search_params.size
        end = start + search_params.size
        page_results = all_results[start:end]

        total = len(all_results)
        pages = (total + search_params.size - 1) // search_params.size

        return SearchResult(
            query=search_params.query,
            search_type=search_params.search_type,
            total=total,
            items=page_results,
            document_count=doc_results.total,
            tag_count=tag_results.total,
            team_count=team_results.total,
            page=search_params.page,
            size=search_params.size,
            pages=pages,
            has_next=search_params.page < pages,
            has_prev=search_params.page > 1,
            suggestions=self._get_search_suggestions(db, search_params.query)
        )

    def _search_documents(
        self,
        db: Session,
        search_params: SearchParams,
        user_id: int
    ) -> SearchResult:
        """搜索文档"""
        # 构建搜索条件
        from kms.schemas.document import DocumentSearchFilter

        filters = DocumentSearchFilter(
            query=search_params.query,
            team_id=search_params.team_id,
            uploader_id=search_params.uploader_id,
            start_date=search_params.start_date,
            end_date=search_params.end_date
        )

        # 获取文档
        offset = (search_params.page - 1) * search_params.size
        documents = document_repository.search_documents(
            db, filters, skip=offset, limit=search_params.size, user_id=user_id
        )

        # 计算相关性评分并创建搜索结果
        results = []
        for doc in documents:
            score = self._calculate_document_score(doc, search_params.query)
            highlight = self._generate_highlight(doc, search_params.query)

            result_item = SearchResultItem(
                id=doc.id,
                type=SearchType.DOCUMENTS,
                title=doc.title,
                description=doc.description,
                content=self._extract_content_snippet(doc.content, search_params.query),
                score=score,
                highlight=highlight,
                created_at=doc.created_at,
                updated_at=doc.updated_at,
                data=self._convert_document_to_response(doc)
            )
            results.append(result_item)

        # 按评分排序
        if search_params.sort_by == SearchSortBy.RELEVANCE:
            results.sort(key=lambda x: x.score, reverse=True)

        # 获取总数
        total = document_repository.count_search_documents(db, filters, user_id)
        pages = (total + search_params.size - 1) // search_params.size

        return SearchResult(
            query=search_params.query,
            search_type=SearchType.DOCUMENTS,
            total=total,
            items=results,
            document_count=total,
            page=search_params.page,
            size=search_params.size,
            pages=pages,
            has_next=search_params.page < pages,
            has_prev=search_params.page > 1
        )

    def _search_tags(
        self,
        db: Session,
        search_params: SearchParams,
        user_id: int
    ) -> SearchResult:
        """搜索标签"""
        tags = tag_repository.search_tags(
            db, search_params.query, team_id=search_params.team_id
        )

        results = []
        for tag in tags:
            score = self._calculate_tag_score(tag, search_params.query)

            result_item = SearchResultItem(
                id=tag.id,
                type=SearchType.TAGS,
                title=tag.name,
                description=tag.description,
                score=score,
                created_at=tag.created_at,
                updated_at=tag.updated_at,
                data=TagResponse.model_validate(tag)
            )
            results.append(result_item)

        # 按评分排序
        results.sort(key=lambda x: x.score, reverse=True)

        # 简单分页
        total = len(results)
        start = (search_params.page - 1) * search_params.size
        end = start + search_params.size
        page_results = results[start:end]

        pages = (total + search_params.size - 1) // search_params.size

        return SearchResult(
            query=search_params.query,
            search_type=SearchType.TAGS,
            total=total,
            items=page_results,
            tag_count=total,
            page=search_params.page,
            size=search_params.size,
            pages=pages,
            has_next=search_params.page < pages,
            has_prev=search_params.page > 1
        )

    def _search_teams(
        self,
        db: Session,
        search_params: SearchParams,
        user_id: int
    ) -> SearchResult:
        """搜索团队"""
        teams = team_repository.search_teams(
            db, search_params.query, user_id=user_id
        )

        results = []
        for team in teams:
            score = self._calculate_team_score(team, search_params.query)

            result_item = SearchResultItem(
                id=team.id,
                type=SearchType.TEAMS,
                title=team.name,
                description=team.description,
                score=score,
                created_at=team.created_at,
                updated_at=team.updated_at,
                data=TeamResponse.model_validate(team)
            )
            results.append(result_item)

        # 按评分排序
        results.sort(key=lambda x: x.score, reverse=True)

        # 简单分页
        total = len(results)
        start = (search_params.page - 1) * search_params.size
        end = start + search_params.size
        page_results = results[start:end]

        pages = (total + search_params.size - 1) // search_params.size

        return SearchResult(
            query=search_params.query,
            search_type=SearchType.TEAMS,
            total=total,
            items=page_results,
            team_count=total,
            page=search_params.page,
            size=search_params.size,
            pages=pages,
            has_next=search_params.page < pages,
            has_prev=search_params.page > 1
        )

    def _calculate_document_score(self, document, query: str) -> float:
        """计算文档相关性评分"""
        score = 0.0
        query_words = query.lower().split()

        for word in query_words:
            # 标题匹配
            title = document.title
            if title and word in title.lower():
                score += self.search_weights["title"]

            # 描述匹配
            description = document.description
            if description and word in description.lower():
                score += self.search_weights["description"]

            # 内容匹配
            content = document.content
            if content and word in content.lower():
                score += self.search_weights["content"]

            # 文件名匹配
            file_name = document.file_name
            if file_name and word in file_name.lower():
                score += self.search_weights["filename"]

        # 考虑完整匹配
        title = document.title
        if query.lower() in (title or "").lower():
            score += 5.0

        return score

    def _calculate_tag_score(self, tag, query: str) -> float:
        """计算标签相关性评分"""
        score = 0.0
        query_lower = query.lower()

        # 名称完全匹配
        if tag.name.lower() == query_lower:
            score += 10.0
        # 名称包含匹配
        elif query_lower in tag.name.lower():
            score += 5.0

        # 描述匹配
        if tag.description and query_lower in tag.description.lower():
            score += 2.0

        return score

    def _calculate_team_score(self, team, query: str) -> float:
        """计算团队相关性评分"""
        score = 0.0
        query_lower = query.lower()

        # 名称完全匹配
        if team.name.lower() == query_lower:
            score += 10.0
        # 名称包含匹配
        elif query_lower in team.name.lower():
            score += 5.0

        # 描述匹配
        if team.description and query_lower in team.description.lower():
            score += 2.0

        return score

    def _generate_highlight(self, document, query: str) -> Optional[str]:
        """生成搜索高亮文本"""
        content = document.content
        if not content:
            return None

        # 简单的高亮实现
        query_words = query.split()

        for word in query_words:
            pattern = re.compile(re.escape(word), re.IGNORECASE)
            content = pattern.sub(f"<mark>{word}</mark>", content)

        # 截取包含高亮的片段
        if "<mark>" in content:
            start = max(0, content.find("<mark>") - 50)
            end = min(len(content), content.find("</mark>") + 100)
            return "..." + content[start:end] + "..."

        return None

    def _extract_content_snippet(self, content: Optional[str], query: str) -> Optional[str]:
        """提取内容片段"""
        if not content:
            return None

        query_lower = query.lower()
        content_lower = content.lower()

        # 查找匹配位置
        pos = content_lower.find(query_lower)
        if pos != -1:
            # 提取周围文本
            start = max(0, pos - 100)
            end = min(len(content), pos + len(query) + 100)
            snippet = content[start:end]

            if start > 0:
                snippet = "..." + snippet
            if end < len(content):
                snippet = snippet + "..."

            return snippet

        # 如果没找到，返回开头部分
        return content[:200] + "..." if len(content) > 200 else content

    def _get_search_suggestions(self, db: Session, query: str) -> List[str]:
        """获取搜索建议"""
        # 基于已有数据生成建议
        suggestions = []

        # 基于文档标题的建议
        from kms.models.document import Document
        docs = db.query(Document).filter(
            Document.title.ilike(f"%{query}%")
        ).limit(5).all()

        for doc in docs:
            if doc.title not in suggestions:
                suggestions.append(doc.title)

        # 基于标签名称的建议
        from kms.models.document import Tag
        tags = db.query(Tag).filter(
            Tag.name.ilike(f"%{query}%")
        ).limit(3).all()

        for tag in tags:
            if tag.name not in suggestions:
                suggestions.append(tag.name)

        return suggestions[:5]  # 最多返回5个建议

    def _record_search_history(
        self,
        db: Session,
        user_id: int,
        search_params: SearchParams
    ):
        """记录搜索历史"""
        # TODO: 实现搜索历史记录
        pass

    def _empty_result(self, search_params: SearchParams) -> SearchResult:
        """返回空搜索结果"""
        return SearchResult(
            query=search_params.query,
            search_type=search_params.search_type,
            total=0,
            items=[],
            page=search_params.page,
            size=search_params.size,
            pages=0,
            has_next=False,
            has_prev=False
        )

    def get_popular_searches(self, db: Session, limit: int = 10) -> List[str]:
        """获取热门搜索"""
        # TODO: 基于搜索历史统计热门搜索
        return [
            "API文档", "用户指南", "技术方案", "项目计划", "会议纪要",
            "设计规范", "测试用例", "部署指南", "故障处理", "代码规范"
        ]

    def get_search_suggestions_by_prefix(
        self,
        db: Session,
        prefix: str,
        limit: int = 10
    ) -> List[SearchSuggestion]:
        """根据前缀获取搜索建议"""
        suggestions = []

        # 文档标题建议
        from kms.models.document import Document
        docs = db.query(Document).filter(
            Document.title.ilike(f"{prefix}%")
        ).limit(limit).all()

        for doc in docs:
            suggestions.append(SearchSuggestion(
                text=doc.title,
                count=1,
                type=SearchType.DOCUMENTS
            ))

        # 标签建议
        from kms.models.document import Tag
        tags = db.query(Tag).filter(
            Tag.name.ilike(f"{prefix}%")
        ).limit(limit).all()

        for tag in tags:
            suggestions.append(SearchSuggestion(
                text=tag.name,
                count=1,
                type=SearchType.TAGS
            ))

        return suggestions[:limit]


# 创建服务实例
search_service = SearchService()