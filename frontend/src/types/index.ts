// 用户相关类型
export interface User {
  id: number;
  username: string;
  email: string;
  full_name?: string;
  role: 'admin' | 'member';
  is_active: boolean;
  avatar_url?: string;
  created_at: string;
  updated_at: string;
}

// 团队相关类型
export interface Team {
  id: number;
  name: string;
  description?: string;
  organization_id: number;
  created_by: number;
  created_at: string;
  updated_at: string;
}

export interface Organization {
  id: number;
  name: string;
  description?: string;
  created_by: number;
  created_at: string;
  updated_at: string;
}

// 文档相关类型
export interface Document {
  id: number;
  title: string;
  description?: string;
  content?: string;
  file_path?: string;
  file_name?: string;
  file_type?: string;
  file_size?: number;
  mime_type?: string;
  uploader_id: number;
  team_id?: number;
  visibility: 'public' | 'team' | 'private';
  status: 'active' | 'archived' | 'deleted';
  download_count: number;
  view_count: number;
  created_at: string;
  updated_at: string;
  uploader?: User;
  team?: Team;
  tags?: Tag[];
  is_favorited?: boolean; // 当前用户是否收藏
  favorite_created_at?: string; // 收藏时间（仅在收藏列表中存在）
}

export interface Tag {
  id: number;
  name: string;
  description?: string;
  color: string;
  created_by: number;
  team_id?: number;
  created_at: string;
  updated_at: string;
}

// API响应类型
export interface ApiResponse<T = any> {
  success: boolean;
  message: string;
  code: number;
  timestamp: string;
  data?: T;
}

export interface ListResponse<T = any> extends ApiResponse<T[]> {
  total: number;
  page: number;
  size: number;
}

// 分页参数
export interface PaginationParams {
  page: number;
  size: number;
}

// 搜索参数
export interface SearchParams {
  q?: string;
  tags?: string[];
  start_date?: string;
  end_date?: string;
  sort_by?: string;
  sort_order?: 'asc' | 'desc';
}

// 认证相关类型
export interface LoginRequest {
  username: string;
  password: string;
}

export interface LoginResponse {
  access_token: string;
  refresh_token: string;
  token_type: string;
  expires_in?: number;
  user?: User; // 有些登录接口可能会返回用户信息
}

export interface RegisterRequest {
  username: string;
  email: string;
  password: string;
  full_name?: string;
}

// 上传相关类型
export interface UploadProgress {
  file: File;
  progress: number;
  status: 'uploading' | 'success' | 'error';
  error?: string;
}

// 表单相关类型
export interface DocumentForm {
  title: string;
  description?: string;
  tags?: number[];
  visibility: 'public' | 'team' | 'private';
  team_id?: number;
}