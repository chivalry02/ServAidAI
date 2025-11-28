# ServAidAI

SaaS 客服智能 Agent 系统

## 项目概述

ServAidAI 是一个基于 AI 的智能客服系统，支持多渠道接入、自然语言理解、知识库检索、自动回复和工单管理等功能。

## 项目结构

```
repo-root/
├── README.md
├── pyproject.toml              # 根级配置（pre-commit、formatters）
├── tools/                      # 构建脚本、CI helper 脚本
├── services/
│   ├── channel-gateway/        # 渠道网关服务
│   ├── nlu-service/            # NLU 服务（意图识别、实体抽取、情绪分析）
│   ├── conversation-manager/   # 会话管理器
│   ├── retriever/              # 知识检索服务
│   ├── llm-generator/          # LLM 生成器服务
│   ├── decision-engine/        # 决策引擎
│   ├── ticketing-system/       # 工单系统
│   └── agent-console/          # 人工控制台（前端）
├── libs/
│   ├── common-utils/           # 通用工具库
│   └── data-models/            # 数据模型库
└── infra/                      # Dockerfile、k8s、terraform
```

## 技术栈

### 后端
- **FastAPI**: Web 框架
- **LangChain**: LLM 应用开发框架
- **LangGraph**: 状态图框架
- **DeepSeek**: LLM 模型
- **PostgreSQL + pgvector**: 向量数据库

### 前端
- **React 18+**: UI 框架
- **Zustand**: 状态管理
- **Ant Design**: UI 组件库
- **Tailwind CSS**: 样式框架

## 快速开始

### 前置要求

- Python 3.11+
- Poetry
- PostgreSQL 14+ (with pgvector extension)
- Docker (可选)

### 安装依赖

```bash
# 安装根项目依赖
poetry install

# 安装各个服务的依赖
cd services/channel-gateway && poetry install
cd ../nlu-service && poetry install
# ... 其他服务
```

### 运行服务

```bash
# 启动各个服务（具体命令见各服务 README）
cd services/channel-gateway
poetry run uvicorn src.channel_gateway.main:app --reload
```

## 开发指南

### 代码格式化

```bash
# 使用 black 格式化代码
poetry run black .

# 使用 ruff 检查和修复
poetry run ruff check .
poetry run ruff check --fix .
```

### 运行测试

```bash
poetry run pytest
```

## 文档

详细文档请参考 `docs/` 目录：
- 需求分析与模块功能点
- 架构图与数据流程
- 各模块的设计文档

## 许可证

[待定]

