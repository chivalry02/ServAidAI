# 对话与会话管理服务 (Conversation Manager)

## 概述

对话与会话管理服务是 SaaS 客服智能 Agent 系统的核心组件,负责:
- 维护会话状态和生命周期
- 管理对话上下文(短期和长期)
- 追踪多轮对话历史
- 实现会话路由策略
- 生成会话快照

## 技术栈

- **语言**: Python 3.10+
- **框架**: FastAPI
- **数据库**: PostgreSQL 14+
- **AI 框架**: LangChain, LangGraph
- **依赖管理**: Poetry

## 快速开始

### 1. 安装依赖

```bash
cd services/conversation-manager
poetry install
```

### 2. 配置环境变量

复制环境变量模板:
```bash
cp .env.example .env
```

编辑 `.env` 文件,配置数据库连接等参数。

### 3. 初始化数据库

```bash
# 连接到 PostgreSQL
psql -U postgres

# 创建数据库
CREATE DATABASE servaidai;

# 执行迁移脚本
psql -U postgres -d servaidai -f migrations/001_initial_schema.sql
```

### 4. 运行服务

```bash
poetry run uvicorn src.conversation_manager.main:app --reload --host 0.0.0.0 --port 8001
```

服务将在 http://localhost:8001 启动。

## 项目结构

```
conversation-manager/
├── src/conversation_manager/    # 源代码
│   ├── api/                     # API 路由层
│   ├── core/                    # 核心业务逻辑
│   ├── db/                      # 数据库访问层
│   └── utils/                   # 工具函数
├── migrations/                  # 数据库迁移
├── tests/                       # 测试
├── config/                      # 配置文件
└── pyproject.toml              # 项目配置
```

## API 文档

启动服务后访问:
- Swagger UI: http://localhost:8001/docs
- ReDoc: http://localhost:8001/redoc

## 开发

### 运行测试

```bash
# 单元测试
poetry run pytest tests/unit -v

# 集成测试
poetry run pytest tests/integration -v

# 覆盖率报告
poetry run pytest --cov=src/conversation_manager --cov-report=html
```

### 代码质量

```bash
# 格式化代码
poetry run black src/ tests/

# 代码检查
poetry run ruff check src/ tests/

# 类型检查
poetry run mypy src/
```

## 许可证

内部项目
