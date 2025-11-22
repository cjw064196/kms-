.PHONY: help install dev test lint format clean docker-build docker-up docker-down

# 默认目标
help:
	@echo "KMS 团队知识库管理系统 - 可用命令:"
	@echo ""
	@echo "  install         - 安装所有依赖"
	@echo "  dev             - 启动后端开发服务器"
	@echo "  dev-frontend    - 启动前端开发服务器"
	@echo "  test            - 运行后端测试"
	@echo "  test-frontend   - 运行前端测试"
	@echo "  lint            - 运行代码检查"
	@echo "  format          - 格式化代码"
	@echo "  clean           - 清理缓存和临时文件"
	@echo ""
	@echo "  数据库操作:"
	@echo "  migrate         - 应用数据库迁移"
	@echo "  makemigrations  - 创建数据库迁移 (使用: make makemigrations message=\"描述\")"
	@echo "  init-db         - 初始化数据库"
	@echo "  seed-data       - 填充种子数据"
	@echo ""
	@echo "  Docker操作:"
	@echo "  docker-build    - 构建Docker镜像"
	@echo "  docker-up       - 启动开发环境"
	@echo "  docker-up-prod  - 启动生产环境"
	@echo "  docker-down     - 停止容器"
	@echo "  docker-logs     - 查看容器日志"
	@echo ""
	@echo "  生产部署:"
	@echo "  deploy-prod     - 部署到生产环境"
	@echo "  backup          - 备份数据库"

# 安装依赖
install:
	@echo "📦 安装后端依赖..."
	cd backend && poetry install
	@echo "📦 安装前端依赖..."
	cd frontend && npm install
	@echo "✅ 依赖安装完成"

# 开发服务器
dev:
	@echo "🚀 启动后端开发服务器..."
	cd backend && poetry run uvicorn src.kms.main:app --reload --host 0.0.0.0 --port 8000

# 前端开发服务器
dev-frontend:
	@echo "🚀 启动前端开发服务器..."
	cd frontend && npm start

# 运行测试
test:
	@echo "🧪 运行后端测试..."
	cd backend && poetry run pytest tests/ -v --cov=src/kms --cov-report=html --cov-report=term-missing

test-frontend:
	@echo "🧪 运行前端测试..."
	cd frontend && npm test -- --coverage --watchAll=false

# 代码检查
lint:
	@echo "🔍 运行后端代码检查..."
	cd backend && poetry run ruff check src/ tests/
	cd backend && poetry run black --check src/ tests/
	cd backend && poetry run mypy src/
	@echo "🔍 运行前端代码检查..."
	cd frontend && npm run lint

# 代码格式化
format:
	@echo "✨ 格式化后端代码..."
	cd backend && poetry run black src/ tests/
	cd backend && poetry run ruff check --fix src/ tests/
	@echo "✨ 格式化前端代码..."
	cd frontend && npm run format

# 数据库迁移
migrate:
	@echo "📊 应用数据库迁移..."
	cd backend && poetry run alembic upgrade head

# 创建迁移
makemigrations:
	@echo "📊 创建数据库迁移..."
	cd backend && poetry run alembic revision --autogenerate -m "$(message)"

# 初始化数据库
init-db:
	@echo "📊 初始化数据库..."
	cd backend && poetry run python scripts/init_db.py

# 填充种子数据
seed-data:
	@echo "🌱 填充种子数据..."
	cd backend && poetry run python scripts/seed_data.py

# 清理缓存
clean:
	@echo "🧹 清理缓存和临时文件..."
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete 2>/dev/null || true
	find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".coverage" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name "htmlcov" -exec rm -rf {} + 2>/dev/null || true
	cd frontend && rm -rf node_modules/.cache 2>/dev/null || true
	cd frontend && rm -rf build 2>/dev/null || true
	@echo "✅ 清理完成"

# Docker命令
docker-build:
	@echo "🐳 构建Docker镜像..."
	docker-compose build

docker-up:
	@echo "🐳 启动开发环境..."
	docker-compose -f docker-compose.dev.yml up -d

docker-up-prod:
	@echo "🐳 启动生产环境..."
	docker-compose up -d

docker-down:
	@echo "🐳 停止容器..."
	docker-compose down
	docker-compose -f docker-compose.dev.yml down

docker-logs:
	@echo "📋 查看容器日志..."
	docker-compose logs -f

docker-restart:
	@echo "🔄 重启容器..."
	docker-compose restart

# 生产部署
deploy-prod:
	@echo "🚀 部署到生产环境..."
	docker-compose -f docker-compose.yml up -d --build

# 数据库备份
backup:
	@echo "💾 备份数据库..."
	cd backend && poetry run python scripts/backup.py

# 环境设置
setup-env:
	@echo "⚙️  设置环境配置..."
	@if [ ! -f backend/.env ]; then \
		cp backend/.env.example backend/.env; \
		echo "✅ 已创建 backend/.env 文件，请编辑配置"; \
	else \
		echo "ℹ️  backend/.env 文件已存在"; \
	fi

# 完整设置（首次运行）
setup: setup-env install migrate
	@echo "🎉 项目设置完成！"
	@echo ""
	@echo "下一步:"
	@echo "1. 编辑 backend/.env 文件配置数据库和密钥"
	@echo "2. 运行 'make dev' 启动后端服务器"
	@echo "3. 运行 'make dev-frontend' 启动前端服务器"
	@echo "4. 访问 http://localhost:3000 查看应用"