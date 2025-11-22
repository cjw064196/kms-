# KMS - 团队知识库管理系统

一个现代化的团队知识库管理平台，支持文档上传、搜索、标签和团队协作。

## 功能特性
- 文档管理：支持 PDF/Word/文本/图片上传、下载与基本预览
- 关键词搜索：按标题/描述/内容/文件名进行权重匹配；全文搜索（FTS）规划中
- 团队协作：基础读/写/授权；团队成员校验与 RBAC 细化规划中
- 版本模型：已具备文档版本数据结构；版本 API 与回滚功能规划中
- 现代化 UI：React + Ant Design，响应式设计

## 技术架构
- 后端：FastAPI + SQLAlchemy（当前使用同步会话）+ Pydantic v2 + JWT
- 前端：React + TypeScript + Ant Design + React Query + Zustand
- 存储：SQLite（开发）/ PostgreSQL（生产可选）；文件落盘到 `backend/storage/uploads/documents`
- 缓存/队列：Redis/Celery 规划中（Compose 已声明，后端暂未集成）
- 部署：Docker + Docker Compose

## 项目结构
```
KMS/
├── backend/            # FastAPI 后端
│   ├── src/kms/        # 应用代码（配置/模型/仓储/服务/路由）
│   ├── storage/        # 数据库与上传文件
│   ├── tests/          # 测试目录（unit/integration/e2e）
│   ├── pyproject.toml  # Poetry 配置
│   └── Dockerfile
├── frontend/           # React 前端
│   ├── src/            # 组件/页面/服务/状态
│   ├── package.json
│   └── Dockerfile
├── docs/               # 项目文档（当前提供 detailed_design.md）
├── docker-compose.yml
├── docker-compose.dev.yml
└── Makefile
```

## 快速开始
### 环境要求
- Python 3.11+
- Node.js 16+
- Docker & Docker Compose（可选）

### 开发环境搭建
1. 克隆项目
   ```bash
   git clone <repository-url>
   cd KMS
   ```
2. 后端设置
   ```bash
   cd backend
   pip install poetry
   poetry install
   cp .env.example .env
   # 编辑 .env 文件配置（DATABASE_URL/SECRET_KEY/CORS 等）
   poetry run alembic upgrade head
   ```
3. 前端设置
   ```bash
   cd frontend
   npm install
   ```
4. 启动开发服务器
   ```bash
   # 后端（端口 8000）
   make dev
   # 前端（端口 3000）
   make dev-frontend
   ```

### Docker 部署
```bash
# 开发环境（使用 dev 配置）
docker-compose -f docker-compose.dev.yml up -d

# 生产环境（使用默认配置）
docker-compose up -d
```

## 文档
- 详细设计文档：`docs/detailed_design.md`
- 其他文档（API/部署/开发指南）：规划中

## 测试与质量
```bash
# 运行后端测试
make test
# 代码检查
make lint
# 代码格式化
make format
```

## 配置与安全注意事项
- 生产环境需配置 `TrustedHostMiddleware.allowed_hosts` 为具体域名（backend/src/kms/main.py:57-61）
- 配置 `cors_origins`，仅允许可信前端来源（backend/src/kms/config/settings.py:31-58）
- 文件类型白名单为逗号分隔字符串，后端按此校验（backend/src/kms/config/settings.py:27-30, 52-55）
- 预览接口含查询参数 token 的场景建议改为短期签名 URL（规划中）

## 贡献指南
1. Fork 项目
2. 创建功能分支（`git checkout -b feature/AmazingFeature`）
3. 提交更改（`git commit -m 'Add some AmazingFeature'`）
4. 推送到分支（`git push origin feature/AmazingFeature`）
5. 打开 Pull Request

## 许可证
本项目采用 MIT 许可证 - 查看 [LICENSE](LICENSE)

## 实现状态与规划
- 已完成：基础框架、认证（/auth）、文档管理（上传/下载/预览/标签/收藏/权限）、团队与搜索入口
- 进行中：权限细化（团队成员校验、RBAC）、前端登录后统一 `/auth/me` 拉取用户信息
- 规划中：全文搜索（FTS5/Whoosh 或 PostgreSQL tsvector）、版本 API 与回滚、异步任务（Celery）、缓存策略（热门搜索/建议）

## 联系方式
项目维护者 - [@your-username](https://github.com/your-username)
项目链接：[https://github.com/your-username/KMS](https://github.com/your-username/KMS)