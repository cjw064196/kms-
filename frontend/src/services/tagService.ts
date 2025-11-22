import api from './api';
import type { PaginationParams, ListResponse } from '@/types';

export interface Tag {
  id: number;
  name: string;
  description?: string;
  color: string;
  team_id?: number;
  created_by: number;
  document_count: number;
  created_at: string;
  updated_at?: string;
}

export interface TagForm {
  name: string;
  description?: string;
  color?: string;
  team_id?: number;
}

export interface TagUpdateForm {
  name?: string;
  description?: string;
  color?: string;
}

export interface PopularTag {
  id: number;
  name: string;
  color: string;
  count: number;
}

export const tagService = {
  // 创建标签
  createTag: async (tagData: TagForm): Promise<Tag> => {
    const response = await api.post<{ data: Tag }>('/tags', tagData);
    return response.data.data;
  },

  // 获取标签列表
  getTags: async (params: PaginationParams & { team_id?: number }) => {
    return api.get('/tags', { params });
  },

  // 获取我创建的标签
  getMyTags: async (params: PaginationParams) => {
    return api.get('/tags/my', { params });
  },

  // 搜索标签
  searchTags: async (q: string, team_id?: number): Promise<Tag[]> => {
    const response = await api.get<{ data: Tag[] }>('/tags/search', {
      params: { q, team_id }
    });
    return response.data.data;
  },

  // 获取热门标签
  getPopularTags: async (team_id?: number, limit: number = 20): Promise<PopularTag[]> => {
    const response = await api.get<{ data: PopularTag[] }>('/tags/popular', {
      params: { team_id, limit }
    });
    return response.data.data;
  },

  // 获取标签详情
  getTag: async (tagId: number): Promise<Tag> => {
    const response = await api.get<{ data: Tag }>(`/tags/${tagId}`);
    return response.data.data;
  },

  // 根据名称获取标签
  getTagByName: async (name: string, team_id?: number): Promise<Tag> => {
    const response = await api.get<{ data: Tag }>(`/tags/name/${name}`, {
      params: { team_id }
    });
    return response.data.data;
  },

  // 更新标签
  updateTag: async (tagId: number, tagData: TagUpdateForm): Promise<Tag> => {
    const response = await api.put<{ data: Tag }>(`/tags/${tagId}`, tagData);
    return response.data.data;
  },

  // 删除标签
  deleteTag: async (tagId: number): Promise<boolean> => {
    await api.delete(`/tags/${tagId}`);
    return true;
  }
};