# KMS 团队知识库管理系统 - 详细设计文档

## 1. 项目概述

### 1.1 项目背景
开发一个简单的 Web 应用，支持文档上传、搜索和标签化功能，提供团队共享文档和知识的平台。系统需要支持用户管理和浏览权限分配。

### 1.2 项目目标
- 构建三层架构的知识管理系统（WebApp + WebService + DB）
- 支持文档上传、搜索、标签化功能
- 实现用户管理和权限控制
- 提供团队协作和知识共享平台

### 1.3 技术要求
- 后端语言：Python
- 数据库：SQLite（开发环境）/ PostgreSQL（生产环境）
- 架构模式：三层架构
- 部署方式：容器化部署

## 2. 系统架构设计

### 2.1 整体架构
```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Frontend      │    │   Backend       │    │   Database      │
│   (React)       │◄──►│   (FastAPI)     │◄──►│   (SQLite/PG)   │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│  UI Components  │    │  Business Logic │    │  Data Models    │
│  State Management│    │  API Endpoints  │    │  Relationships  │
│  Routing        │    │  Authentication │    │  Constraints    │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

### 2.2 技术栈选择

#### 2.2.1 后端技术栈
- **Web框架**: FastAPI
  - 现代Python异步框架
  - 自动生成OpenAPI文档
  - 高性能、类型提示支持
- **ORM**: SQLAlchemy 2.0 + Alembic
  - 数据库迁移管理
  - 异步支持
- **认证**: python-jose[cryptography]
  - JWT token认证
- **文件处理**: python-multipart
  - 文件上传支持
- **搜索**: SQLite FTS5 / Whoosh
  - 轻量级全文搜索
- **任务队列**: Celery + Redis
  - 异步任务处理

#### 2.2.2 前端技术栈
- **框架**: React 18 + TypeScript
- **UI库**: Ant Design / Material-UI
- **路由**: React Router v6
- **状态管理**: Zustand / Redux Toolkit
- **HTTP客户端**: Axios
- **数据获取**: React Query/SWR

#### 2.2.3 数据库
- **开发环境**: SQLite 3
- **生产环境**: PostgreSQL 15+
- **缓存**: Redis 7+

#### 2.2.4 部署和DevOps
- **容器化**: Docker + Docker Compose
- **包管理**: Poetry (Python) + npm/yarn (JavaScript)
- **代码质量**: Black, Ruff, mypy, ESLint, Prettier
- **CI/CD**: GitHub Actions
- **文档**: 自动生成API文档

### 2.3 系统分层架构

```
┌──────────────────────────────────────────────────────────┐
│                    Presentation Layer                     │
│                    (Frontend - React)                     │
├──────────────────────────────────────────────────────────┤
│                    API Gateway Layer                      │
│                    (FastAPI Routes)                       │
├──────────────────────────────────────────────────────────┤
│                    Business Logic Layer                   │
│                    (Services)                             │
├──────────────────────────────────────────────────────────┤
│                    Data Access Layer                      │
│                    (Repositories)                         │
├──────────────────────────────────────────────────────────┤
│                    Data Persistence Layer                 │
│                    (SQLAlchemy Models)                    │
└──────────────────────────────────────────────────────────┘
```

## 3. 数据库设计

### 3.1 数据库架构

#### 3.1.1 核心表设计

**用户表 (users)**
```sql
CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username VARCHAR(50) UNIQUE NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    full_name VARCHAR(100),
    role VARCHAR(20) DEFAULT 'member', -- admin, member
    is_active BOOLEAN DEFAULT TRUE,
    avatar_url VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

**组织表 (organizations)**
```sql
CREATE TABLE organizations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(100) NOT NULL,
    description TEXT,
    created_by INTEGER NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (created_by) REFERENCES users(id)
);
```

**团队表 (teams)**
```sql
CREATE TABLE teams (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(100) NOT NULL,
    description TEXT,
    organization_id INTEGER NOT NULL,
    created_by INTEGER NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (organization_id) REFERENCES organizations(id),
    FOREIGN KEY (created_by) REFERENCES users(id)
);
```

**用户团队关联表 (user_teams)**
```sql
CREATE TABLE user_teams (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    team_id INTEGER NOT NULL,
    role VARCHAR(20) DEFAULT 'member', -- admin, member
    joined_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id),
    FOREIGN KEY (team_id) REFERENCES teams(id),
    UNIQUE(user_id, team_id)
);
```

**文档表 (documents)**
```sql
CREATE TABLE documents (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title VARCHAR(255) NOT NULL,
    description TEXT,
    content TEXT, -- 文档内容或摘要
    file_path VARCHAR(500),
    file_name VARCHAR(255),
    file_type VARCHAR(50),
    file_size INTEGER,
    mime_type VARCHAR(100),
    uploader_id INTEGER NOT NULL,
    team_id INTEGER,
    visibility VARCHAR(20) DEFAULT 'team', -- public, team, private
    status VARCHAR(20) DEFAULT 'active', -- active, archived, deleted
    download_count INTEGER DEFAULT 0,
    view_count INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (uploader_id) REFERENCES users(id),
    FOREIGN KEY (team_id) REFERENCES teams(id)
);
```

**文档版本表 (document_versions)**
```sql
CREATE TABLE document_versions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    document_id INTEGER NOT NULL,
    version_number VARCHAR(20) NOT NULL,
    title VARCHAR(255) NOT NULL,
    content TEXT,
    file_path VARCHAR(500),
    file_size INTEGER,
    changelog TEXT,
    created_by INTEGER NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (document_id) REFERENCES documents(id),
    FOREIGN KEY (created_by) REFERENCES users(id),
    UNIQUE(document_id, version_number)
);
```

**标签表 (tags)**
```sql
CREATE TABLE tags (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(50) NOT NULL,
    description TEXT,
    color VARCHAR(7) DEFAULT '#1890ff', -- hex color
    created_by INTEGER NOT NULL,
    team_id INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (created_by) REFERENCES users(id),
    FOREIGN KEY (team_id) REFERENCES teams(id),
    UNIQUE(name, team_id)
);
```

**文档标签关联表 (document_tags)**
```sql
CREATE TABLE document_tags (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    document_id INTEGER NOT NULL,
    tag_id INTEGER NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (document_id) REFERENCES documents(id),
    FOREIGN KEY (tag_id) REFERENCES tags(id),
    UNIQUE(document_id, tag_id)
);
```

**权限表 (permissions)**
```sql
CREATE TABLE permissions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    document_id INTEGER NOT NULL,
    permission_type VARCHAR(20) NOT NULL, -- read, write, admin
    granted_by INTEGER NOT NULL,
    granted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id),
    FOREIGN KEY (document_id) REFERENCES documents(id),
    FOREIGN KEY (granted_by) REFERENCES users(id),
    UNIQUE(user_id, document_id)
);
```

**评论表 (comments)**
```sql
CREATE TABLE comments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    document_id INTEGER NOT NULL,
    user_id INTEGER NOT NULL,
    parent_id INTEGER, -- 支持回复评论
    content TEXT NOT NULL,
    is_deleted BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (document_id) REFERENCES documents(id),
    FOREIGN KEY (user_id) REFERENCES users(id),
    FOREIGN KEY (parent_id) REFERENCES comments(id)
);
```

**收藏表 (favorites)**
```sql
CREATE TABLE favorites (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    document_id INTEGER NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id),
    FOREIGN KEY (document_id) REFERENCES documents(id),
    UNIQUE(user_id, document_id)
);
```

**操作审计表 (audit_logs)**
```sql
CREATE TABLE audit_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    action VARCHAR(50) NOT NULL, -- login, upload, download, delete, etc.
    resource_type VARCHAR(50), -- document, user, team, etc.
    resource_id INTEGER,
    details TEXT, -- JSON格式的详细信息
    ip_address VARCHAR(45),
    user_agent TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id)
);
```

### 3.2 全文搜索设计

**SQLite FTS5 虚拟表**
```sql
CREATE VIRTUAL TABLE document_fts USING fts5(
    title,
    content,
    tags,
    document_id UNINDEXED
);
```

### 3.3 数据库索引策略

```sql
-- 常用查询索引
CREATE INDEX idx_documents_uploader ON documents(uploader_id);
CREATE INDEX idx_documents_team ON documents(team_id);
CREATE INDEX idx_documents_visibility ON documents(visibility);
CREATE INDEX idx_documents_status ON documents(status);
CREATE INDEX idx_documents_created ON documents(created_at);

-- 复合索引
CREATE INDEX idx_documents_team_status ON documents(team_id, status);
CREATE INDEX idx_documents_visibility_status ON documents(visibility, status);

-- 外键索引
CREATE INDEX idx_document_tags_document ON document_tags(document_id);
CREATE INDEX idx_document_tags_tag ON document_tags(tag_id);
CREATE INDEX idx_permissions_user ON permissions(user_id);
CREATE INDEX idx_permissions_document ON permissions(document_id);
CREATE INDEX idx_comments_document ON comments(document_id);
CREATE INDEX idx_audit_logs_user ON audit_logs(user_id);
CREATE INDEX idx_audit_logs_created ON audit_logs(created_at);
```

## 4. API设计

### 4.1 API架构设计

#### 4.1.1 RESTful API规范
- 使用标准HTTP方法（GET, POST, PUT, DELETE）
- 统一的响应格式
- 版本控制（/api/v1/）
- 错误处理和状态码

#### 4.1.2 API响应格式
```json
{
  "success": true,
  "data": {},
  "message": "操作成功",
  "code": 200,
  "timestamp": "2024-01-01T00:00:00Z"
}
```

### 4.2 API端点设计

#### 4.2.1 认证相关API
```
POST   /api/v1/auth/register        # 用户注册
POST   /api/v1/auth/login           # 用户登录
POST   /api/v1/auth/logout          # 用户登出
POST   /api/v1/auth/refresh         # 刷新token
GET    /api/v1/auth/me              # 获取当前用户信息
PUT    /api/v1/auth/me              # 更新当前用户信息
POST   /api/v1/auth/change-password # 修改密码
POST   /api/v1/auth/forgot-password # 忘记密码
POST   /api/v1/auth/reset-password  # 重置密码
```

#### 4.2.2 用户管理API
```
GET    /api/v1/users               # 获取用户列表
GET    /api/v1/users/{id}          # 获取用户详情
PUT    /api/v1/users/{id}          # 更新用户信息
DELETE /api/v1/users/{id}          # 删除用户
POST   /api/v1/users/{id}/activate # 激活用户
POST   /api/v1/users/{id}/deactivate # 停用用户
```

#### 4.2.3 组织和团队管理API
```
# 组织管理
GET    /api/v1/organizations       # 获取组织列表
POST   /api/v1/organizations       # 创建组织
GET    /api/v1/organizations/{id}  # 获取组织详情
PUT    /api/v1/organizations/{id}  # 更新组织信息
DELETE /api/v1/organizations/{id}  # 删除组织

# 团队管理
GET    /api/v1/teams               # 获取团队列表
POST   /api/v1/teams               # 创建团队
GET    /api/v1/teams/{id}          # 获取团队详情
PUT    /api/v1/teams/{id}          # 更新团队信息
DELETE /api/v1/teams/{id}          # 删除团队

# 团队成员管理
GET    /api/v1/teams/{id}/members  # 获取团队成员
POST   /api/v1/teams/{id}/members  # 添加团队成员
PUT    /api/v1/teams/{id}/members/{user_id} # 更新成员角色
DELETE /api/v1/teams/{id}/members/{user_id} # 移除团队成员
```

#### 4.2.4 文档管理API
```
GET    /api/v1/documents           # 获取文档列表
POST   /api/v1/documents           # 上传文档
GET    /api/v1/documents/{id}      # 获取文档详情
PUT    /api/v1/documents/{id}      # 更新文档信息
DELETE /api/v1/documents/{id}      # 删除文档
GET    /api/v1/documents/{id}/download # 下载文档
POST   /api/v1/documents/{id}/view # 记录文档查看

# 文档版本管理
GET    /api/v1/documents/{id}/versions # 获取版本历史
POST   /api/v1/documents/{id}/versions # 创建新版本
GET    /api/v1/documents/{id}/versions/{version} # 获取特定版本
POST   /api/v1/documents/{id}/revert/{version} # 回滚到指定版本

# 文档协作
GET    /api/v1/documents/{id}/comments # 获取评论
POST   /api/v1/documents/{id}/comments # 添加评论
PUT    /api/v1/comments/{id}           # 更新评论
DELETE /api/v1/comments/{id}           # 删除评论
POST   /api/v1/documents/{id}/favorite # 收藏/取消收藏
GET    /api/v1/users/me/favorites      # 获取收藏列表
```

#### 4.2.5 搜索API
```
GET    /api/v1/search              # 全局搜索
GET    /api/v1/search/documents    # 文档搜索
GET    /api/v1/search/suggestions  # 搜索建议
GET    /api/v1/search/history      # 搜索历史
```

#### 4.2.6 标签管理API
```
GET    /api/v1/tags                # 获取标签列表
POST   /api/v1/tags                # 创建标签
GET    /api/v1/tags/{id}           # 获取标签详情
PUT    /api/v1/tags/{id}           # 更新标签
DELETE /api/v1/tags/{id}           # 删除标签
GET    /api/v1/tags/{id}/documents # 获取标签下的文档
```

#### 4.2.7 权限管理API
```
GET    /api/v1/permissions/documents/{id} # 获取文档权限
POST   /api/v1/permissions               # 设置权限
PUT    /api/v1/permissions/{id}          # 更新权限
DELETE /api/v1/permissions/{id}          # 删除权限
```

#### 4.2.8 系统管理API
```
GET    /api/v1/admin/stats         # 系统统计信息
GET    /api/v1/admin/logs          # 审计日志
GET    /api/v1/health              # 健康检查
GET    /api/v1/version             # 版本信息
```

### 4.3 API安全设计

#### 4.3.1 认证机制
- JWT Token认证
- Refresh Token机制
- Token过期时间控制

#### 4.3.2 授权机制
- 基于角色的访问控制（RBAC）
- 资源级权限控制
- 团队级权限隔离

#### 4.3.3 安全措施
- API限流
- 请求参数验证
- 文件类型白名单
- 文件大小限制
- CORS配置

## 5. 前端架构设计

### 5.1 前端技术架构

#### 5.1.1 组件架构
```
src/
├── components/
│   ├── common/           # 通用组件
│   │   ├── Layout/
│   │   ├── Header/
│   │   ├── Sidebar/
│   │   ├── Loading/
│   │   └── ErrorBoundary/
│   ├── auth/            # 认证相关组件
│   │   ├── LoginForm/
│   │   ├── RegisterForm/
│   │   └── ProtectedRoute/
│   ├── document/        # 文档相关组件
│   │   ├── DocumentList/
│   │   ├── DocumentCard/
│   │   ├── DocumentViewer/
│   │   ├── DocumentUpload/
│   │   └── DocumentEditor/
│   ├── search/          # 搜索相关组件
│   │   ├── SearchBar/
│   │   ├── SearchResults/
│   │   ├── SearchFilters/
│   │   └── SearchHistory/
│   ├── team/            # 团队管理组件
│   │   ├── TeamList/
│   │   ├── TeamCard/
│   │   ├── TeamMembers/
│   │   └── TeamSettings/
│   └── admin/           # 管理功能组件
│       ├── UserManagement/
│       ├── SystemStats/
│       └── AuditLogs/
```

#### 5.1.2 页面路由设计
```
/                        # 首页/仪表盘
/login                   # 登录页
/register                # 注册页
/dashboard               # 仪表盘
/documents               # 文档列表
/documents/:id           # 文档详情
/documents/:id/edit      # 文档编辑
/upload                  # 文档上传
/search                  # 搜索页面
/search/results          # 搜索结果
/teams                   # 团队列表
/teams/:id               # 团队详情
/teams/:id/members       # 团队成员
/tags                    # 标签管理
/favorites               # 我的收藏
/profile                 # 个人设置
/admin/users             # 用户管理 (管理员)
/admin/teams             # 团队管理 (管理员)
/admin/stats             # 系统统计 (管理员)
/admin/logs              # 审计日志 (管理员)
```

### 5.2 状态管理设计

#### 5.2.1 全局状态
```typescript
interface GlobalState {
  auth: {
    user: User | null;
    token: string | null;
    isAuthenticated: boolean;
    permissions: Permission[];
  };
  ui: {
    theme: 'light' | 'dark';
    language: string;
    loading: boolean;
    sidebar: {
      collapsed: boolean;
    };
  };
  documents: {
    list: Document[];
    current: Document | null;
    filters: DocumentFilters;
    pagination: Pagination;
  };
  teams: {
    list: Team[];
    current: Team | null;
    members: TeamMember[];
  };
  search: {
    query: string;
    results: SearchResult[];
    history: string[];
    suggestions: string[];
  };
}
```

#### 5.2.2 数据获取策略
- 使用React Query进行服务端状态管理
- 实现乐观更新提升用户体验
- 缓存策略和失效机制
- 离线支持

### 5.3 用户体验优化

#### 5.3.1 性能优化
- 代码分割和懒加载
- 虚拟滚动处理大列表
- 图片懒加载和压缩
- 服务工作线程缓存

#### 5.3.2 交互优化
- 拖拽上传文件
- 实时搜索建议
- 快捷键支持
- 响应式设计
- 无障碍访问支持

#### 5.3.3 视觉设计
- 一致的设计系统
- 暗色主题支持
- 动画和过渡效果
- 加载状态指示

## 6. 项目结构和配置

### 6.1 优化后的项目结构

```
KMS/
├── .github/
│   └── workflows/              # GitHub Actions CI/CD
│       ├── ci.yml
│       ├── deploy.yml
│       └── security.yml
├── backend/
│   ├── src/
│   │   └── kms/               # 主包名
│   │       ├── __init__.py
│   │       ├── main.py        # FastAPI应用入口
│   │       ├── config/        # 配置管理
│   │       │   ├── __init__.py
│   │       │   ├── settings.py
│   │       │   ├── database.py
│   │       │   └── logging.py
│   │       ├── models/        # 数据模型层
│   │       │   ├── __init__.py
│   │       │   ├── base.py
│   │       │   ├── user.py
│   │       │   ├── team.py
│   │       │   ├── document.py
│   │       │   ├── tag.py
│   │       │   ├── comment.py
│   │       │   └── audit.py
│   │       ├── schemas/       # Pydantic模型
│   │       │   ├── __init__.py
│   │       │   ├── user.py
│   │       │   ├── team.py
│   │       │   ├── document.py
│   │       │   ├── tag.py
│   │       │   ├── auth.py
│   │       │   └── common.py
│   │       ├── repositories/   # 数据访问层
│   │       │   ├── __init__.py
│   │       │   ├── base.py
│   │       │   ├── user.py
│   │       │   ├── team.py
│   │       │   ├── document.py
│   │       │   ├── tag.py
│   │       │   └── search.py
│   │       ├── services/      # 业务逻辑层
│   │       │   ├── __init__.py
│   │       │   ├── auth.py
│   │       │   ├── user.py
│   │       │   ├── team.py
│   │       │   ├── document.py
│   │       │   ├── search.py
│   │       │   ├── file.py
│   │       │   └── notification.py
│   │       ├── api/           # API路由层
│   │       │   ├── __init__.py
│   │       │   ├── deps.py    # 依赖注入
│   │       │   ├── v1/
│   │       │   │   ├── __init__.py
│   │       │   │   ├── auth.py
│   │       │   │   ├── users.py
│   │       │   │   ├── teams.py
│   │       │   │   ├── documents.py
│   │       │   │   ├── tags.py
│   │       │   │   ├── search.py
│   │       │   │   ├── comments.py
│   │       │   │   └── admin.py
│   │       ├── core/          # 核心功能
│   │       │   ├── __init__.py
│   │       │   ├── security.py
│   │       │   ├── permissions.py
│   │       │   ├── exceptions.py
│   │       │   └── middleware.py
│   │       ├── utils/         # 工具函数
│   │       │   ├── __init__.py
│   │       │   ├── file_handler.py
│   │       │   ├── validators.py
│   │       │   ├── email.py
│   │       │   └── helpers.py
│   │       └── tasks/         # 异步任务
│   │           ├── __init__.py
│   │           ├── celery_app.py
│   │           ├── document_tasks.py
│   │           └── notification_tasks.py
│   ├── tests/                 # 测试代码
│   │   ├── __init__.py
│   │   ├── conftest.py
│   │   ├── unit/
│   │   │   ├── test_models.py
│   │   │   ├── test_services.py
│   │   │   └── test_utils.py
│   │   ├── integration/
│   │   │   ├── test_api.py
│   │   │   └── test_database.py
│   │   └── e2e/
│   │       └── test_workflows.py
│   ├── migrations/            # Alembic迁移
│   │   ├── env.py
│   │   ├── script.py.mako
│   │   └── versions/
│   ├── scripts/               # 部署和维护脚本
│   │   ├── init_db.py
│   │   ├── seed_data.py
│   │   └── backup.py
│   ├── requirements/          # 分环境依赖
│   │   ├── base.txt
│   │   ├── dev.txt
│   │   ├── test.txt
│   │   └── prod.txt
│   ├── pyproject.toml         # 项目配置
│   ├── pytest.ini
│   ├── .env.example
│   ├── Dockerfile
│   └── docker-compose.yml
├── frontend/
│   ├── public/
│   │   ├── index.html
│   │   ├── favicon.ico
│   │   └── manifest.json
│   ├── src/
│   │   ├── components/        # 组件目录
│   │   ├── pages/            # 页面组件
│   │   ├── hooks/            # 自定义Hooks
│   │   ├── store/            # 状态管理
│   │   ├── services/         # API服务
│   │   ├── utils/            # 工具函数
│   │   ├── types/            # TypeScript类型定义
│   │   ├── constants/        # 常量定义
│   │   ├── styles/           # 样式文件
│   │   ├── assets/           # 静态资源
│   │   ├── App.tsx
│   │   └── index.tsx
│   ├── package.json
│   ├── tsconfig.json
│   ├── tailwind.config.js
│   ├── vite.config.ts
│   ├── Dockerfile
│   └── nginx.conf
├── docs/
│   ├── api/                   # API文档
│   │   ├── openapi.json
│   │   └── postman_collection.json
│   ├── deployment/            # 部署文档
│   │   ├── docker.md
│   │   ├── kubernetes.md
│   │   └── production.md
│   ├── development/           # 开发文档
│   │   ├── setup.md
│   │   ├── testing.md
│   │   └── contributing.md
│   ├── architecture/          # 架构文档
│   │   ├── overview.md
│   │   ├── database.md
│   │   └── security.md
│   └── user_guide/           # 用户手册
│       ├── getting_started.md
│       ├── features.md
│       └── faq.md
├── storage/                   # 文件存储目录
│   ├── uploads/
│   │   ├── documents/
│   │   ├── avatars/
│   │   └── temp/
│   └── backups/
├── scripts/                   # 项目级脚本
│   ├── setup.sh
│   ├── deploy.sh
│   └── backup.sh
├── .env.example              # 环境变量模板
├── .gitignore
├── .pre-commit-config.yaml   # 代码质量检查
├── docker-compose.yml        # 开发环境
├── docker-compose.prod.yml   # 生产环境
├── Makefile                  # 常用命令
├── LICENSE
└── README.md
```

### 6.2 配置文件设计

#### 6.2.1 Poetry配置 (pyproject.toml)
```toml
[tool.poetry]
name = "kms"
version = "0.1.0"
description = "Knowledge Management System"
authors = ["Your Name <your.email@example.com>"]
readme = "README.md"
packages = [{include = "kms", from = "src"}]

[tool.poetry.dependencies]
python = "^3.11"
fastapi = "^0.104.1"
uvicorn = {extras = ["standard"], version = "^0.24.0"}
sqlalchemy = "^2.0.23"
alembic = "^1.13.0"
pydantic = {extras = ["email"], version = "^2.5.0"}
pydantic-settings = "^2.1.0"
python-jose = {extras = ["cryptography"], version = "^3.3.0"}
passlib = {extras = ["bcrypt"], version = "^1.7.4"}
python-multipart = "^0.0.6"
aiofiles = "^23.2.1"
redis = "^5.0.1"
celery = "^5.3.4"
python-dotenv = "^1.0.0"
httpx = "^0.25.2"

[tool.poetry.group.dev.dependencies]
pytest = "^7.4.3"
pytest-asyncio = "^0.21.1"
pytest-cov = "^4.1.0"
black = "^23.11.0"
ruff = "^0.1.6"
mypy = "^1.7.1"
pre-commit = "^3.5.0"
httpx = "^0.25.2"

[tool.poetry.group.test.dependencies]
pytest-mock = "^3.12.0"
factory-boy = "^3.3.0"
faker = "^20.1.0"

[build-system]
requires = ["poetry-core"]
build-backend = "poetry.core.masonry.api"

[tool.black]
line-length = 88
target-version = ['py311']
include = '\.pyi?$'
exclude = '''
/(
    \.eggs
  | \.git
  | \.hg
  | \.mypy_cache
  | \.tox
  | \.venv
  | _build
  | buck-out
  | build
  | dist
  | migrations
)/
'''

[tool.ruff]
target-version = "py311"
line-length = 88
select = [
    "E",  # pycodestyle errors
    "W",  # pycodestyle warnings
    "F",  # pyflakes
    "I",  # isort
    "B",  # flake8-bugbear
    "C4", # flake8-comprehensions
    "UP", # pyupgrade
]
ignore = [
    "E501",  # line too long, handled by black
    "B008",  # do not perform function calls in argument defaults
    "C901",  # too complex
]

[tool.ruff.per-file-ignores]
"__init__.py" = ["F401"]

[tool.mypy]
python_version = "3.11"
check_untyped_defs = true
disallow_any_generics = true
disallow_untyped_calls = true
disallow_untyped_decorators = true
ignore_missing_imports = true
no_implicit_optional = true
show_error_codes = true
strict_equality = true
warn_redundant_casts = true
warn_return_any = true
warn_unreachable = true
warn_unused_configs = true
no_implicit_reexport = true

[tool.pytest.ini_options]
minversion = "6.0"
addopts = "-ra -q --strict-markers --strict-config"
testpaths = ["tests"]
python_files = ["test_*.py"]
python_classes = ["Test*"]
python_functions = ["test_*"]
markers = [
    "slow: marks tests as slow (deselect with '-m \"not slow\"')",
    "unit: marks tests as unit tests",
    "integration: marks tests as integration tests",
    "e2e: marks tests as end-to-end tests",
]

[tool.coverage.run]
source = ["src"]
omit = [
    "*/tests/*",
    "*/migrations/*",
    "*/__init__.py",
]

[tool.coverage.report]
exclude_lines = [
    "pragma: no cover",
    "def __repr__",
    "if self.debug:",
    "if settings.DEBUG",
    "raise AssertionError",
    "raise NotImplementedError",
    "if 0:",
    "if __name__ == .__main__.:",
    "class .*\bProtocol\):",
    "@(abc\.)?abstractmethod",
]
```

#### 6.2.2 环境配置设计
```python
# config/settings.py
from pydantic_settings import BaseSettings
from functools import lru_cache
from typing import Optional
import os

class Settings(BaseSettings):
    # 应用配置
    app_name: str = "KMS"
    app_version: str = "0.1.0"
    debug: bool = False
    environment: str = "development"

    # 安全配置
    secret_key: str
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    refresh_token_expire_days: int = 7

    # 数据库配置
    database_url: str
    database_echo: bool = False

    # Redis配置
    redis_url: str = "redis://localhost:6379/0"

    # 文件上传配置
    upload_dir: str = "storage/uploads"
    max_file_size: int = 100 * 1024 * 1024  # 100MB
    allowed_file_types: list[str] = [
        "application/pdf",
        "application/msword",
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        "text/plain",
        "image/jpeg",
        "image/png",
    ]

    # CORS配置
    cors_origins: list[str] = ["http://localhost:3000"]

    # 邮件配置
    smtp_server: Optional[str] = None
    smtp_port: int = 587
    smtp_username: Optional[str] = None
    smtp_password: Optional[str] = None

    # 日志配置
    log_level: str = "INFO"
    log_format: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"

    # Celery配置
    celery_broker_url: str = "redis://localhost:6379/1"
    celery_result_backend: str = "redis://localhost:6379/2"

    class Config:
        env_file = ".env"
        case_sensitive = False

@lru_cache()
def get_settings() -> Settings:
    return Settings()

# 数据库配置
class DatabaseSettings:
    def __init__(self, settings: Settings):
        self.url = settings.database_url
        self.echo = settings.database_echo

    def get_engine_kwargs(self):
        kwargs = {
            "echo": self.echo,
            "pool_pre_ping": True,
        }

        if self.url.startswith("sqlite"):
            kwargs.update({
                "connect_args": {"check_same_thread": False}
            })
        else:
            kwargs.update({
                "pool_size": 10,
                "max_overflow": 20,
                "pool_recycle": 3600,
            })

        return kwargs
```

#### 6.2.3 Docker配置

**后端Dockerfile**
```dockerfile
# Multi-stage build for production
FROM python:3.11-slim as builder

# 设置工作目录
WORKDIR /app

# 安装Poetry
RUN pip install poetry

# 复制依赖文件
COPY pyproject.toml poetry.lock ./

# 配置Poetry
RUN poetry config virtualenvs.create false

# 安装依赖
RUN poetry install --only=main --no-root

# 生产阶段
FROM python:3.11-slim

# 创建非root用户
RUN groupadd -r kms && useradd -r -g kms kms

# 设置工作目录
WORKDIR /app

# 从builder阶段复制已安装的包
COPY --from=builder /usr/local/lib/python3.11/site-packages /usr/local/lib/python3.11/site-packages
COPY --from=builder /usr/local/bin /usr/local/bin

# 复制应用代码
COPY src/ ./src/
COPY migrations/ ./migrations/
COPY scripts/ ./scripts/

# 创建必要的目录
RUN mkdir -p /app/storage/uploads /app/storage/temp /app/logs

# 设置权限
RUN chown -R kms:kms /app

# 切换到非root用户
USER kms

# 暴露端口
EXPOSE 8000

# 健康检查
HEALTHCHECK --interval=30s --timeout=30s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8000/api/v1/health || exit 1

# 启动命令
CMD ["uvicorn", "src.kms.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

**Docker Compose配置**
```yaml
# docker-compose.yml
version: '3.8'

services:
  backend:
    build:
      context: ./backend
      dockerfile: Dockerfile
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=sqlite:///./storage/kms.db
      - REDIS_URL=redis://redis:6379/0
      - SECRET_KEY=your-secret-key-here
    volumes:
      - ./storage:/app/storage
      - ./logs:/app/logs
    depends_on:
      - redis
    restart: unless-stopped

  frontend:
    build:
      context: ./frontend
      dockerfile: Dockerfile
    ports:
      - "3000:80"
    environment:
      - REACT_APP_API_URL=http://localhost:8000/api/v1
    restart: unless-stopped

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data
    restart: unless-stopped

  celery:
    build:
      context: ./backend
      dockerfile: Dockerfile
    command: celery -A src.kms.tasks.celery_app worker --loglevel=info
    environment:
      - DATABASE_URL=sqlite:///./storage/kms.db
      - REDIS_URL=redis://redis:6379/0
      - CELERY_BROKER_URL=redis://redis:6379/1
      - CELERY_RESULT_BACKEND=redis://redis:6379/2
    volumes:
      - ./storage:/app/storage
      - ./logs:/app/logs
    depends_on:
      - redis
    restart: unless-stopped

volumes:
  redis_data:
```

#### 6.2.4 Makefile命令
```makefile
.PHONY: help install dev test lint format clean docker-build docker-up docker-down

# 默认目标
help:
	@echo "Available commands:"
	@echo "  install     - Install dependencies"
	@echo "  dev         - Run development server"
	@echo "  test        - Run tests"
	@echo "  lint        - Run linting"
	@echo "  format      - Format code"
	@echo "  clean       - Clean cache and temporary files"
	@echo "  docker-*    - Docker commands"

# 安装依赖
install:
	cd backend && poetry install
	cd frontend && npm install

# 开发服务器
dev:
	cd backend && poetry run uvicorn src.kms.main:app --reload --host 0.0.0.0 --port 8000

# 前端开发服务器
dev-frontend:
	cd frontend && npm start

# 运行测试
test:
	cd backend && poetry run pytest tests/ -v --cov=src/kms --cov-report=html

# 代码检查
lint:
	cd backend && poetry run ruff check src/ tests/
	cd backend && poetry run black --check src/ tests/
	cd backend && poetry run mypy src/
	cd frontend && npm run lint

# 代码格式化
format:
	cd backend && poetry run black src/ tests/
	cd backend && poetry run ruff check --fix src/ tests/
	cd frontend && npm run format

# 数据库迁移
migrate:
	cd backend && poetry run alembic upgrade head

# 创建迁移
makemigrations:
	cd backend && poetry run alembic revision --autogenerate -m "$(message)"

# 清理缓存
clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	find . -type d -name ".pytest_cache" -exec rm -rf {} +
	find . -type d -name ".coverage" -exec rm -rf {} +
	cd frontend && rm -rf node_modules/.cache

# Docker命令
docker-build:
	docker-compose build

docker-up:
	docker-compose up -d

docker-down:
	docker-compose down

docker-logs:
	docker-compose logs -f

docker-restart:
	docker-compose restart

# 生产部署
deploy-prod:
	docker-compose -f docker-compose.prod.yml up -d --build

# 数据库备份
backup:
	cd backend && poetry run python scripts/backup.py

# 初始化数据库
init-db:
	cd backend && poetry run python scripts/init_db.py

# 种子数据
seed-data:
	cd backend && poetry run python scripts/seed_data.py
```

## 7. 实施计划

### 7.1 项目开发阶段

#### 7.1.1 阶段1 - 基础架构搭建 (第1-2周)

**目标**: 搭建项目基础框架和开发环境

**任务清单**:
1. **项目初始化**
   - 创建项目目录结构
   - 配置Poetry和依赖管理
   - 设置Git仓库和.gitignore
   - 配置IDE和开发工具

2. **后端基础框架**
   - 初始化FastAPI应用
   - 配置数据库连接(SQLite)
   - 设置SQLAlchemy模型基类
   - 配置Alembic数据库迁移
   - 实现基础配置管理

3. **数据库设计实现**
   - 创建用户、团队、文档等核心表
   - 编写数据库迁移脚本
   - 设置索引和约束
   - 创建种子数据脚本

4. **前端基础框架**
   - 初始化React + TypeScript项目
   - 配置路由和布局组件
   - 设置状态管理(Zustand)
   - 配置HTTP客户端(Axios)

5. **开发环境配置**
   - Docker开发环境搭建
   - 配置热重载和调试
   - 设置代码格式化和检查
   - 配置pre-commit hooks

**交付成果**:
- 完整的项目结构
- 可运行的开发环境
- 基础数据库模型
- 简单的前后端通信

#### 7.1.2 阶段2 - 用户认证系统 (第3周)

**目标**: 实现完整的用户认证和权限管理

**任务清单**:
1. **用户模型和认证**
   - 用户注册/登录API
   - JWT Token认证机制
   - 密码加密和验证
   - 用户角色和权限

2. **前端认证界面**
   - 登录/注册页面
   - 认证状态管理
   - 路由保护
   - 用户信息展示

3. **权限控制**
   - 基于角色的访问控制
   - API权限中间件
   - 前端权限组件
   - 资源级权限控制

**交付成果**:
- 完整的用户认证系统
- 权限控制机制
- 用户管理界面

#### 7.1.3 阶段3 - 文档管理核心功能 (第4-5周)

**目标**: 实现文档上传、存储、展示的核心功能

**任务清单**:
1. **文档上传功能**
   - 文件上传API
   - 文件类型和大小验证
   - 文件存储管理
   - 上传进度显示

2. **文档管理**
   - 文档列表和详情API
   - 文档CRUD操作
   - 文档权限控制
   - 文档状态管理

3. **前端文档界面**
   - 文档列表组件
   - 文档上传组件
   - 文档详情页面
   - 文档操作界面

4. **基础搜索功能**
   - 简单关键词搜索
   - 搜索结果展示
   - 搜索历史记录

**交付成果**:
- 文档上传和管理功能
- 文档列表和详情展示
- 基础搜索功能

#### 7.1.4 阶段4 - 标签和分类系统 (第6周)

**目标**: 实现文档标签化和分类管理

**任务清单**:
1. **标签系统**
   - 标签CRUD API
   - 文档标签关联
   - 标签颜色和分类
   - 标签统计信息

2. **前端标签功能**
   - 标签选择器组件
   - 标签管理界面
   - 按标签筛选
   - 标签云展示

3. **分类和筛选**
   - 多维度筛选
   - 高级搜索功能
   - 搜索结果排序
   - 筛选条件保存

**交付成果**:
- 完整的标签系统
- 文档分类和筛选功能
- 改进的搜索体验

#### 7.1.5 阶段5 - 团队协作功能 (第7-8周)

**目标**: 实现团队管理和协作功能

**任务清单**:
1. **团队管理**
   - 团队CRUD操作
   - 团队成员管理
   - 团队权限设置
   - 团队文档管理

2. **协作功能**
   - 文档评论系统
   - 文档收藏功能
   - 文档分享链接
   - 活动动态展示

3. **权限优化**
   - 团队级权限控制
   - 文档可见性设置
   - 细粒度权限管理
   - 权限继承机制

**交付成果**:
- 团队管理系统
- 文档协作功能
- 完善的权限体系

#### 7.1.6 阶段6 - 高级功能和优化 (第9-10周)

**目标**: 实现高级功能和系统优化

**任务清单**:
1. **高级搜索**
   - 全文搜索(SQLite FTS5)
   - 搜索建议和自动完成
   - 搜索结果高亮
   - 搜索分析统计

2. **文档版本控制**
   - 文档版本管理
   - 版本比较功能
   - 版本回滚机制
   - 变更历史追踪

3. **系统管理**
   - 用户管理界面(管理员)
   - 系统统计信息
   - 操作审计日志
   - 系统配置管理

4. **性能优化**
   - 数据库查询优化
   - 缓存策略实现
   - 前端性能优化
   - 文件传输优化

**交付成果**:
- 全文搜索功能
- 文档版本控制
- 系统管理功能
- 性能优化改进

#### 7.1.7 阶段7 - 测试和部署 (第11-12周)

**目标**: 完善测试覆盖和部署上线

**任务清单**:
1. **测试完善**
   - 单元测试编写
   - 集成测试实现
   - E2E测试覆盖
   - 性能测试验证

2. **安全加固**
   - 安全漏洞扫描
   - 输入验证加强
   - 权限检查完善
   - 安全配置优化

3. **部署准备**
   - 生产环境配置
   - Docker镜像优化
   - CI/CD流水线
   - 监控告警设置

4. **文档编写**
   - API文档完善
   - 用户使用手册
   - 部署运维文档
   - 开发者文档

**交付成果**:
- 完整的测试覆盖
- 生产就绪的系统
- 完善的文档体系
- 可靠的部署流程

### 7.2 技术风险和缓解策略

#### 7.2.1 主要技术风险

1. **文件存储和管理**
   - 风险: 大文件上传性能问题
   - 缓解: 分片上传、压缩、CDN加速

2. **搜索性能**
   - 风险: 大量文档时搜索响应慢
   - 缓解: 索引优化、缓存策略、分页

3. **并发访问**
   - 风险: 多用户同时操作冲突
   - 缓解: 数据库锁、乐观锁、队列处理

4. **数据安全**
   - 风险: 敏感数据泄露
   - 缓解: 加密存储、访问控制、审计日志

#### 7.2.2 开发风险控制

1. **代码质量保证**
   - 代码review机制
   - 自动化测试
   - 静态代码分析
   - 持续集成

2. **依赖管理**
   - 版本锁定
   - 安全漏洞扫描
   - 定期更新策略
   - 备用方案准备

3. **性能监控**
   - APM集成
   - 关键指标监控
   - 告警机制
   - 性能基准测试

### 7.3 团队协作和工作流程

#### 7.3.1 Git工作流程
- 使用Git Flow分支策略
- 主分支保护和代码review
- 自动化CI/CD流水线
- 版本标签和发布管理

#### 7.3.2 开发规范
- 代码风格统一(Black, ESLint)
- 提交信息规范(Conventional Commits)
- API设计规范(RESTful)
- 文档编写标准

#### 7.3.3 质量保证
- 代码覆盖率要求(>80%)
- 性能基准要求
- 安全检查标准
- 用户体验测试

这个详细的设计文档涵盖了KMS项目的所有技术细节和实施计划，为项目开发提供了完整的指导。