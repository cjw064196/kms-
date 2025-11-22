import api from './api';
import type { Document, Tag, Team } from '@/types';

export enum SearchType {
  ALL = 'all',
  DOCUMENTS = 'documents',
  TAGS = 'tags',
  TEAMS = 'teams',
  USERS = 'users'
}

export enum SearchSortBy {
  RELEVANCE = 'relevance',
  CREATED_AT = 'created_at',
  UPDATED_AT = 'updated_at',
  TITLE = 'title',
  POPULARITY = 'popularity'
}

export enum SearchOrder {
  ASC = 'asc',
  DESC = 'desc'
}

export interface SearchParams {
  q: string;
  search_type?: SearchType;
  sort_by?: SearchSortBy;
  sort_order?: SearchOrder;
  team_id?: number;
  uploader_id?: number;
  tag_ids?: string;
  file_types?: string;
  start_date?: string;
  end_date?: string;
  page?: number;
  size?: number;
}

export interface SearchResultItem {
  id: number;
  type: SearchType;
  title: string;
  description?: string;
  content?: string;
  score: number;
  highlight?: string;
  created_at: string;
  updated_at?: string;
  data: Document | Tag | Team;
}

export interface SearchResult {
  query: string;
  search_type: SearchType;
  total: number;
  items: SearchResultItem[];
  document_count: number;
  tag_count: number;
  team_count: number;
  user_count: number;
  suggestions: string[];
  page: number;
  size: number;
  pages: number;
  has_next: boolean;
  has_prev: boolean;
}

export interface SearchSuggestion {
  text: string;
  count: number;
  type: SearchType;
}

export const searchService = {
  // 统一搜索
  search: async (params: SearchParams) => {
    const response = await api.get<{ data: SearchResult }>('/search', { params });
    return response.data.data;
  },

  // 搜索文档
  searchDocuments: async (params: Omit<SearchParams, 'search_type'>) => {
    const response = await api.get<{ data: SearchResult }>('/search/documents', { params });
    return response.data.data;
  },

  // 搜索标签
  searchTags: async (params: Omit<SearchParams, 'search_type' | 'uploader_id' | 'file_types' | 'start_date' | 'end_date'>) => {
    const response = await api.get<{ data: SearchResult }>('/search/tags', { params });
    return response.data.data;
  },

  // 搜索团队
  searchTeams: async (params: Omit<SearchParams, 'search_type' | 'team_id' | 'uploader_id' | 'tag_ids' | 'file_types' | 'start_date' | 'end_date'>) => {
    const response = await api.get<{ data: SearchResult }>('/search/teams', { params });
    return response.data.data;
  },

  // 获取搜索建议
  getSearchSuggestions: async (prefix: string, limit: number = 10) => {
    const response = await api.get<{ data: SearchSuggestion[] }>('/search/suggestions', {
      params: { prefix, limit }
    });
    return response.data.data;
  },

  // 获取热门搜索
  getPopularSearches: async (limit: number = 10) => {
    const response = await api.get<{ data: string[] }>('/search/popular', {
      params: { limit }
    });
    return response.data.data;
  }
};