# Multi-stage build for production
FROM python:3.11-slim as builder

# 设置工作目录
WORKDIR /app

# 安装系统依赖
RUN apt-get update && apt-get install -y \
    build-essential \
    curl \
    && rm -rf /var/lib/apt/lists/*

# 安装Poetry
RUN pip install poetry

# 配置Poetry
ENV POETRY_NO_INTERACTION=1 \
    POETRY_VENV_IN_PROJECT=1 \
    POETRY_CACHE_DIR=/opt/poetry-cache

# 复制依赖文件
COPY pyproject.toml poetry.lock ./

# 安装依赖
RUN poetry install --only=main && rm -rf $POETRY_CACHE_DIR

# 生产阶段
FROM python:3.11-slim as production

# 创建非root用户
RUN groupadd -r kms && useradd -r -g kms kms

# 安装运行时依赖
RUN apt-get update && apt-get install -y \
    curl \
    && rm -rf /var/lib/apt/lists/*

# 设置工作目录
WORKDIR /app

# 从builder阶段复制虚拟环境
ENV VIRTUAL_ENV=/app/.venv
COPY --from=builder ${VIRTUAL_ENV} ${VIRTUAL_ENV}

# 确保使用虚拟环境
ENV PATH="$VIRTUAL_ENV/bin:$PATH"

# 复制应用代码
COPY src/ ./src/
COPY migrations/ ./migrations/
COPY scripts/ ./scripts/
COPY alembic.ini ./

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