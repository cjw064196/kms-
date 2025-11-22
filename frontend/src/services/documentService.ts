import api from './api';
import type {
  Document,
  DocumentForm,
  ListResponse,
  PaginationParams,
} from '@/types';

export interface DocumentSearchParams extends PaginationParams {
  q?: string;
  uploader_id?: number;
  team_id?: number;
  visibility?: string;
  status?: string;
  file_type?: string;
  tag_ids?: number[];
}

export interface UploadResponse {
  message: string;
  file_path: string;
  file_name: string;
  file_size: number;
  mime_type: string;
  document_id?: number;
}

export const documentService = {
  // 搜索文档
  searchDocuments: async (params: DocumentSearchParams) => {
    return api.get<ListResponse<Document>>('/documents', { params });
  },

  // 获取我的文档
  getMyDocuments: async (params: PaginationParams) => {
    return api.get<ListResponse<Document>>('/documents/my', { params });
  },

  // 获取我的收藏
  getMyFavorites: async (params: PaginationParams) => {
    return api.get<ListResponse<Document>>('/documents/favorites/my', { params });
  },

  // 获取文档详情
  getDocument: async (documentId: number): Promise<Document> => {
    const response = await api.get<{ data: Document }>(`/documents/${documentId}`);
    return response.data.data;
  },

  // 创建文档
  createDocument: async (documentData: DocumentForm): Promise<Document> => {
    const response = await api.post<{ data: Document }>('/documents', documentData);
    return response.data.data;
  },

  // 更新文档
  updateDocument: async (documentId: number, documentData: Partial<DocumentForm>): Promise<Document> => {
    const response = await api.put<{ data: Document }>(`/documents/${documentId}`, documentData);
    return response.data.data;
  },

  // 删除文档
  deleteDocument: async (documentId: number): Promise<boolean> => {
    const response = await api.delete<{ data: boolean }>(`/documents/${documentId}`);
    return response.data.data;
  },

  // 上传文件
  uploadFile: (file: File, documentId?: number, onProgress?: (progress: number) => void) =>
    api.post<{ data: UploadResponse }>('/documents/upload',
      (() => {
        const formData = new FormData();
        formData.append('file', file);
        if (documentId) {
          formData.append('document_id', String(documentId));
        }
        return formData;
      })(),
      {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
        onUploadProgress: (progressEvent) => {
          if (onProgress && progressEvent.total) {
            const progress = Math.round((progressEvent.loaded * 100) / progressEvent.total);
            onProgress(progress);
          }
        },
      }
    ),

  // 下载文档
  downloadDocument: (documentId: number) =>
    api.get(`/documents/${documentId}/download`, {
      responseType: 'blob',
    }),

  // 记录文档查看
  viewDocument: async (documentId: number): Promise<boolean> => {
    const response = await api.post<{ data: boolean }>(`/documents/${documentId}/view`);
    return response.data.data;
  },

  // 获取文档内容（在线预览）
  getDocumentContent: async (documentId: number): Promise<{
    content?: string;
    mime_type: string;
    file_name: string;
    is_text: boolean;
    message?: string;
    preview_type?: string;
  }> => {
    const response = await api.get(`/documents/${documentId}/content`);
    return response.data;
  },

  // 切换收藏
  toggleFavorite: async (documentId: number): Promise<boolean> => {
    const response = await api.post<{ data: boolean }>(`/documents/${documentId}/favorite`);
    return response.data.data;
  },

  // 获取文档评论
  getDocumentComments: async (documentId: number): Promise<any[]> => {
    const response = await api.get<{ data: any[] }>(`/documents/${documentId}/comments`);
    return response.data.data;
  },

  // 创建评论
  createComment: async (documentId: number, commentData: any): Promise<any> => {
    const response = await api.post<{ data: any }>(`/documents/${documentId}/comments`, commentData);
    return response.data.data;
  },

  // 更新评论
  updateComment: async (commentId: number, commentData: any): Promise<any> => {
    const response = await api.put<{ data: any }>(`/documents/comments/${commentId}`, commentData);
    return response.data.data;
  },

  // 删除评论
  deleteComment: async (commentId: number): Promise<boolean> => {
    const response = await api.delete<{ data: boolean }>(`/documents/comments/${commentId}`);
    return response.data.data;
  },

  // 更新文档标签
  updateDocumentTags: async (documentId: number, tagIds: number[]): Promise<Document> => {
    const response = await api.put<{ data: Document }>(`/documents/${documentId}/tags`, {
      tag_ids: tagIds
    });
    return response.data.data;
  },
};
