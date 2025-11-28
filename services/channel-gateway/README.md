# Channel Gateway Service

渠道网关服务 - 统一接收/下发消息、身份映射、预处理

## ✨ 功能特性

- 🌐 **多渠道接入**: 支持 Web Chat、Email、Slack 等多种渠道
- 🔄 **消息标准化**: 统一不同渠道的消息格式
- 👤 **身份映射**: 跨渠道用户身份统一管理
- 🔒 **PII 脱敏**: 自动检测和脱敏敏感信息（手机号、身份证、银行卡）
- ⚡ **限流保护**: Token Bucket 算法实现请求限流
- 🔁 **消息去重**: 基于消息ID和内容哈希的智能去重
- 🔐 **API 认证**: 基于 API Key 的安全认证
- 📊 **结构化日志**: JSON 格式日志，便于分析和监控

## 🚀 快速开始

### 前置要求

- Python 3.10+
- PostgreSQL 14+ (需要 pgvector 扩展)

### 1. 环境配置

```bash
# 进入项目目录
cd services/channel-gateway

# 创建虚拟环境
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt
```

### 2. 数据库配置

```bash
# 创建数据库和用户
./scripts/init_db.sh

# 运行数据库迁移
python3 scripts/migrate.py
```

### 3. 配置环境变量

创建 `.env` 文件（参考 `.env.example`）:

```bash
DATABASE_URL=postgresql://channel_gateway_user:password@localhost:5432/channel_gateway
NLU_SERVICE_URL=http://localhost:8001
DEEPSEEK_API_KEY=your-api-key
API_KEYS=["test-api-key-123"]
```

### 4. 启动服务

```bash
# 开发模式（自动重载）
python3 -m uvicorn channel_gateway.main:app --reload

# 生产模式
python3 -m uvicorn channel_gateway.main:app --workers 4
```

服务将在 http://localhost:8000 启动

### 5. 验证服务

```bash
# 检查健康状态
curl http://localhost:8000/health

# 查看 API 文档
# 浏览器访问: http://localhost:8000/docs
```

## 📚 API 接口

### 主要端点

| 方法 | 端点 | 描述 |
|------|------|------|
| POST | `/api/v1/channels/{channel}/messages` | 接收渠道消息 |
| GET | `/api/v1/messages/{event_id}` | 获取消息详情 |
| GET | `/api/v1/sessions/{session_id}/messages` | 获取会话历史 |
| POST | `/api/v1/identity/map` | 身份映射 |
| GET | `/health` | 健康检查 |

详细 API 文档请查看:
- [API 文档](./docs/API.md)
- [Swagger UI](http://localhost:8000/docs)
- [ReDoc](http://localhost:8000/redoc)

### 使用示例

```bash
# 发送消息
curl -X POST "http://localhost:8000/api/v1/channels/webchat/messages" \
  -H "X-API-Key: test-api-key-123" \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": "sess_001",
    "user_id": "user_001",
    "message": "你好，我想咨询产品信息"
  }'
```

## 🏗️ 项目结构

```
channel-gateway/
├── src/channel_gateway/
│   ├── api/              # API 层
│   │   └── v1/
│   │       ├── routes.py    # API 路由
│   │       └── schemas.py   # Pydantic 模型
│   ├── core/             # 核心模块
│   │   ├── database.py      # 数据库连接
│   │   ├── logging.py       # 日志配置
│   │   └── security.py      # 安全认证
│   ├── models/           # 数据模型
│   │   └── domain.py        # 领域模型
│   ├── adapters/         # 渠道适配器
│   │   ├── base.py          # 适配器基类
│   │   └── webchat.py       # WebChat 适配器
│   ├── processors/       # 消息处理器
│   │   ├── normalizer.py    # 消息标准化
│   │   ├── deduplicator.py  # 消息去重
│   │   ├── pii_masker.py    # PII 脱敏
│   │   ├── rate_limiter.py  # 限流器
│   │   └── identity_mapper.py # 身份映射
│   ├── services/         # 服务层
│   │   ├── nlu_client.py    # NLU 客户端
│   │   └── message_service.py # 消息服务
│   ├── config.py         # 配置管理
│   └── main.py           # 应用入口
├── migrations/           # 数据库迁移
├── scripts/              # 工具脚本
├── tests/                # 测试
└── docs/                 # 文档
```

## 🧪 测试

### 运行验证

```bash
# 验证实现完整性
python3 scripts/verify_implementation.py
```

### 运行测试

```bash
# 安装测试依赖
pip install pytest pytest-asyncio pytest-cov

# 运行单元测试
pytest tests/ -v

# 生成覆盖率报告
pytest tests/ --cov=channel_gateway --cov-report=html
```

### API 手动测试

```bash
# 运行 API 测试脚本
python3 scripts/test_api.py
```

## 📖 文档

- [快速启动指南](./docs/QUICKSTART.md)
- [API 文档](./docs/API.md)
- [实现报告](./docs/API_IMPLEMENTATION_REPORT.md)
- [数据库迁移说明](./migrations/README.md)

## 🔧 开发工具

```bash
# 代码格式化
black src/

# 代码检查
ruff check src/

# 类型检查
mypy src/
```

## 📊 技术栈

- **Web 框架**: FastAPI 0.104.1
- **数据库**: PostgreSQL + asyncpg
- **AI 框架**: LangChain, LangGraph
- **HTTP 客户端**: httpx
- **日志**: structlog
- **测试**: pytest

## 🎯 开发状态

- ✅ 项目初始化与基础设施
- ✅ 数据库设计与迁移
- ✅ 核心组件实现
- ✅ **API 接口实现** (已完成)
- ⏳ 测试与验收
- ⏳ 部署与监控

## 📝 更新日志

### v1.0.0 (2025-11-27)
- ✅ 完成 API 接口实现
- ✅ 实现消息接收、查询、身份映射接口
- ✅ 实现 API 安全认证
- ✅ 完成 NLU 服务客户端
- ✅ 完成消息服务
- ✅ 添加完整的 API 文档和测试

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

## 📄 许可证

MIT License
