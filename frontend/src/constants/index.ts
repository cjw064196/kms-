// API基础配置
export const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000/api/v1';

// 路由路径
export const ROUTES = {
  HOME: '/',
  LOGIN: '/login',
  REGISTER: '/register',
  DASHBOARD: '/dashboard',
  DOCUMENTS: '/documents',
  DOCUMENT_DETAIL: '/documents/:id',
  DOCUMENT_EDIT: '/documents/:id/edit',
  UPLOAD: '/upload',
  SEARCH: '/search',
  TEAMS: '/teams',
  TEAM_DETAIL: '/teams/:id',
  TAGS: '/tags',
  FAVORITES: '/favorites',
  PROFILE: '/profile',
  ADMIN: '/admin',
  ADMIN_USERS: '/admin/users',
  ADMIN_TEAMS: '/admin/teams',
  ADMIN_STATS: '/admin/stats',
} as const;

// 本地存储键名
export const STORAGE_KEYS = {
  ACCESS_TOKEN: 'kms_access_token',
  REFRESH_TOKEN: 'kms_refresh_token',
  USER_INFO: 'kms_user_info',
  THEME: 'kms_theme',
  LANGUAGE: 'kms_language',
} as const;

// 文件相关常量
export const FILE_CONFIG = {
  MAX_SIZE: 100 * 1024 * 1024, // 100MB
  ALLOWED_TYPES: [
    'application/pdf',
    'application/msword',
    'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
    'text/plain',
    'image/jpeg',
    'image/png',
  ],
  CHUNK_SIZE: 1024 * 1024, // 1MB chunks for upload
} as const;

// 分页配置
export const PAGINATION = {
  DEFAULT_PAGE: 1,
  DEFAULT_SIZE: 20,
  SIZE_OPTIONS: [10, 20, 50, 100],
} as const;

// 主题配置
export const THEMES = {
  LIGHT: 'light',
  DARK: 'dark',
} as const;

// 消息类型
export const MESSAGE_TYPES = {
  SUCCESS: 'success',
  ERROR: 'error',
  WARNING: 'warning',
  INFO: 'info',
} as const;

// 权限相关
export const ROLES = {
  ADMIN: 'admin',
  MEMBER: 'member',
} as const;

export const PERMISSIONS = {
  READ: 'read',
  WRITE: 'write',
  ADMIN: 'admin',
} as const;

// 文档可见性
export const VISIBILITY = {
  PUBLIC: 'public',
  TEAM: 'team',
  PRIVATE: 'private',
} as const;

// 文档状态
export const DOCUMENT_STATUS = {
  ACTIVE: 'active',
  ARCHIVED: 'archived',
  DELETED: 'deleted',
} as const;