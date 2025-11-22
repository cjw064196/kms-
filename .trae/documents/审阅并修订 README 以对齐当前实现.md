## 对齐说明
- 一致性：本次建议仅修订 README 的描述，使其与当前代码实现保持一致；不修改后端/前端代码或配置。
- 依据：对齐内容来源于仓库现状（后端 FastAPI/SQLAlchemy 同步会话、JWT、文档/标签/团队服务与路由；前端 React/AntD/Zustand；Docker 组合；仅存在 docs/detailed_design.md）。

## 与现状的逐项对齐
1. 搜索能力：将“全文搜索/FTS5/Whoosh”改为“关键词搜索+权重（标题/描述/内容/文件名）”，并将 FTS5/Whoosh 标注为规划项（backend/src/kms/services/search.py:121-177, 281-312）。
2. 文档版本：保留模型存在的说明，补充“版本 API 与前端页面规划中”（backend/src/kms/models/document.py:40-59），避免误导为已完成。
3. 权限体系：描述为“基础读/写/授权检查，团队成员校验待完善”（backend/src/kms/services/document.py:434-461, 449-452）。
4. 缓存/队列：Redis/Celery 在 compose 中声明，但后端未使用缓存、缺少 celery_app；README 改为“规划中/可选组件”（backend/src/kms/tasks/__init__.py）。
5. 项目结构与文档链接：按当前目录树调整（backend/frontend/docs/storage），移除或标注 docs/api、docs/deployment、docs/development 为“规划中”；保留 docs/detailed_design.md 链接。
6. 部署指引：开发用 docker-compose.dev.yml；生产用 docker-compose.yml（或注明暂未提供 prod 文件），与 Makefile 保持一致（Makefile:114-121）。
7. 安全与配置：注明生产需配置 TrustedHostMiddleware 的 allowed_hosts 与 CORS 源（backend/src/kms/main.py:57-61）；文件类型白名单为逗号分隔字符串，与实现一致（backend/src/kms/config/settings.py:27-30, 52-55）。
8. 前端登录：去除临时用户叙述，建议登录后调用 /auth/me 获取用户信息（frontend/src/pages/Login.tsx:33-43；frontend/src/services/authService.ts:17-21）。
9. 路线图：勾选已完成的基础框架/认证/文档/标签/团队与搜索入口；将 FTS、版本 API、权限细化、异步任务列入下一阶段。

## 交付改动点（README）
- 功能特性与技术架构的措辞调整为“已实现/规划中”。
- 项目结构与文档链接修正为现状；去除不存在目录或标注规划。
- Docker 开发/生产命令与文件名统一说明。
- 安全注意事项与配置说明补充生产建议。
- 路线图更新为真实进度与下一步目标。

## 后续可选增强（非本次改动）
- 引入 FTS5 或 PostgreSQL tsvector、补齐索引维护与异步任务（Celery）。
- 增加版本 API（创建/列表/获取/回滚）与前端版本历史页面。
- 完善权限（团队成员校验、RBAC 矩阵、策略集中化）。
- 前端改为登录后统一拉取 /auth/me 并存储真实用户信息。