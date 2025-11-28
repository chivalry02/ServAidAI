# Channel Gateway API 快速启动指南

## 🚀 快速开始

### 前置要求

- Python 3.10+
- PostgreSQL 14+ (需要 pgvector 扩展)
- 虚拟环境工具

### 1. 环境配置

```bash
# 进入项目目录
cd services/channel-gateway

# 创建虚拟环境
python3 -m venv venv

# 激活虚拟环境
source venv/bin/activate  # Linux/Mac
# 或
.\venv\Scripts\activate  # Windows

# 安装依赖
pip install -r requirements.txt
```

### 2. 数据库配置

```bash
# 创建数据库
createdb channel_gateway

# 启用 pgvector 扩展
psql channel_gateway -c "CREATE EXTENSION IF NOT EXISTS vector;"

# 运行数据库迁移
python3 scripts/migrate.py
```

### 3. 环境变量配置

创建 `.env` 文件:

```bash
# 服务配置
DEBUG=true
SERVER_HOST=0.0.0.0
SERVER_PORT=8000

# 数据库配置
DATABASE_URL=postgresql://user:password@localhost:5432/channel_gateway

# API 认证
API_KEYS=["test-api-key-123","prod-api-key-456"]

# NLU 服务配置
NLU_SERVICE_URL=http://localhost:8001
NLU_SERVICE_TIMEOUT=30
NLU_SERVICE_MAX_RETRIES=3

# DeepSeek API 配置
DEEPSEEK_API_KEY=your-deepseek-api-key
DEEPSEEK_API_URL=https://api.deepseek.com/v1/chat/completions
DEEPSEEK_MODEL=deepseek-chat

# 限流配置
RATE_LIMIT_ENABLED=true
RATE_LIMIT_TOKENS_PER_MINUTE=60
RATE_LIMIT_TOKENS_PER_HOUR=1000

# PII 脱敏配置
PII_MASKING_ENABLED=true
PII_DETECT_PHONES=true
PII_DETECT_ID_CARDS=true
PII_DETECT_BANK_CARDS=true

# 日志配置
LOG_LEVEL=INFO
LOG_FORMAT=json
```

### 4. 启动服务

```bash
# 开发模式（自动重载）
python3 -m uvicorn channel_gateway.main:app --reload --host 0.0.0.0 --port 8000

# 生产模式
python3 -m uvicorn channel_gateway.main:app --host 0.0.0.0 --port 8000 --workers 4
```

### 5. 验证服务

```bash
# 检查健康状态
curl http://localhost:8000/health

# 查看 API 文档
# 浏览器访问: http://localhost:8000/docs
```

---

## 📝 API 使用示例

### 发送消息

```bash
curl -X POST "http://localhost:8000/api/v1/channels/webchat/messages" \
  -H "X-API-Key: test-api-key-123" \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": "sess_001",
    "user_id": "user_001",
    "message": "你好，我想咨询产品信息"
  }'
```

### 查询消息

```bash
curl -X GET "http://localhost:8000/api/v1/messages/evt_abc123" \
  -H "X-API-Key: test-api-key-123"
```

### 身份映射

```bash
curl -X POST "http://localhost:8000/api/v1/identity/map" \
  -H "X-API-Key: test-api-key-123" \
  -H "Content-Type: application/json" \
  -d '{
    "channel": "webchat",
    "user_id": "user_001",
    "identifiers": {
      "phone": "13800138000",
      "email": "user@example.com"
    }
  }'
```

---

## 🧪 运行测试

### 验证实现

```bash
# 运行验证脚本
python3 scripts/verify_implementation.py
```

### 单元测试

```bash
# 安装测试依赖
pip install pytest pytest-asyncio pytest-cov

# 运行测试
pytest tests/ -v

# 运行测试并生成覆盖率报告
pytest tests/ --cov=channel_gateway --cov-report=html
```

### API 手动测试

```bash
# 运行 API 测试脚本
python3 scripts/test_api.py
```

---

## 🔧 开发工具

### 代码格式化

```bash
# 安装开发工具
pip install black ruff mypy

# 格式化代码
black src/

# 代码检查
ruff check src/

# 类型检查
mypy src/
```

### 查看日志

```bash
# 实时查看日志（如果使用 JSON 格式）
tail -f logs/channel-gateway.log | jq .

# 查看错误日志
grep "ERROR" logs/channel-gateway.log
```

---

## 📊 监控和调试

### 性能监控

访问 FastAPI 内置的性能监控:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### 数据库查询

```sql
-- 查看最近的消息
SELECT * FROM messages ORDER BY created_at DESC LIMIT 10;

-- 查看限流记录
SELECT * FROM rate_limit_records;

-- 查看客户统计
SELECT COUNT(*) FROM customers;
```

---

## 🐛 常见问题

### 1. 数据库连接失败

**问题**: `asyncpg.exceptions.InvalidCatalogNameError`

**解决**:
```bash
# 确保数据库存在
createdb channel_gateway

# 检查 DATABASE_URL 配置
echo $DATABASE_URL
```

### 2. NLU 服务调用失败

**问题**: `NLU service call failed`

**解决**:
- 检查 NLU_SERVICE_URL 是否正确
- 确保 NLU 服务已启动
- 在开发环境可以暂时 Mock NLU 服务

### 3. API Key 验证失败

**问题**: `401 Unauthorized`

**解决**:
- 检查 API_KEYS 环境变量配置
- 确保请求头包含正确的 X-API-Key

### 4. 限流触发

**问题**: `429 Too Many Requests`

**解决**:
- 调整 RATE_LIMIT_TOKENS_PER_MINUTE 配置
- 或在开发环境设置 RATE_LIMIT_ENABLED=false

---

## 📚 更多资源

- [API 文档](./API.md)
- [实现报告](./API_IMPLEMENTATION_REPORT.md)
- [数据库迁移说明](../migrations/README.md)
- [开发任务清单](../../../docs/tasks/1.ChannelGateway_开发任务清单.md)

---

## 🎯 下一步

1. **集成 NLU 服务**: 确保 NLU 服务正常运行
2. **添加更多渠道**: 实现 Email、Slack 等适配器
3. **完善测试**: 增加集成测试和端到端测试
4. **性能优化**: 添加缓存、连接池优化
5. **监控告警**: 集成 Prometheus、Grafana

---

**最后更新**: 2025-11-27
