# NLU 服务

NLU（Natural Language Understanding）服务是 SaaS 客服智能 Agent 系统的核心理解层,负责将用户输入的文本转换为结构化的语义理解结果。

## 功能特性

- **意图识别**: 识别用户的意图类型(FAQ、故障报告、投诉等)
- **实体抽取**: 提取关键信息实体(订单号、错误码、产品名等)
- **情绪分析**: 分析用户情绪和紧急程度
- **置信度评估**: 为理解结果提供可信度指标

## 技术栈

- **Web 框架**: FastAPI
- **AI 框架**: LangChain, LangGraph
- **模型**: DeepSeek (通过 vLLM/TGI/llama.cpp 部署)
- **缓存**: PostgreSQL
- **日志**: structlog
- **监控**: Prometheus

## 快速开始

### 1. 安装依赖

```bash
# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt
```

### 2. 配置环境变量

```bash
# 复制环境变量模板
cp .env.example .env

# 编辑 .env 文件,配置必要的参数
# - DEEPSEEK_MODEL_ENDPOINT: DeepSeek 模型服务端点
# - POSTGRESQL_HOST: PostgreSQL 主机地址
# - 其他配置项...
```

### 3. 运行服务

```bash
# 开发模式
uvicorn src.nlu_service.main:app --reload --port 8001

# 生产模式
uvicorn src.nlu_service.main:app --host 0.0.0.0 --port 8001
```

### 4. 访问 API 文档

服务启动后,访问以下地址查看 API 文档:
- Swagger UI: http://localhost:8001/docs
- ReDoc: http://localhost:8001/redoc

## API 示例

### 单次 NLU 请求

```bash
curl -X POST "http://localhost:8001/api/v1/nlu/analyze" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "我的订单 #12345 无法支付,错误码 ERR_401",
    "session_id": "session-123",
    "channel": "web_chat",
    "language": "zh-CN"
  }'
```

### 批量 NLU 请求

```bash
curl -X POST "http://localhost:8001/api/v1/nlu/batch" \
  -H "Content-Type: application/json" \
  -d '{
    "requests": [
      {"text": "如何重置密码?"},
      {"text": "我的订单还没发货"}
    ]
  }'
```

## 开发

### 运行测试

```bash
# 安装开发依赖
pip install -r requirements-dev.txt

# 运行所有测试
pytest

# 运行单元测试
pytest tests/unit

# 运行集成测试
pytest tests/integration

# 生成覆盖率报告
pytest --cov=src/nlu_service --cov-report=html
```

### 代码质量

```bash
# 格式化代码
black src/ tests/

# 代码检查
ruff check src/ tests/

# 类型检查
mypy src/
```

## 项目结构

```
services/nlu-service/
├── src/nlu_service/          # 源代码
│   ├── api/                  # API 路由层
│   ├── core/                 # 核心业务逻辑
│   ├── adapters/             # 适配器层
│   ├── chains/               # LangChain Chains
│   ├── cache/                # 缓存层
│   ├── utils/                # 工具函数
│   └── monitoring/           # 监控相关
├── tests/                    # 测试代码
├── requirements.txt          # 运行时依赖
├── requirements-dev.txt      # 开发依赖
└── .env.example             # 环境变量模板
```

## 监控

服务提供 Prometheus 指标接口:
- 指标端点: http://localhost:9090/metrics

主要指标:
- `nlu_requests_total`: 请求总数
- `nlu_request_duration_seconds`: 请求处理时长
- `nlu_errors_total`: 错误总数
- `nlu_cache_hits_total`: 缓存命中数

## 许可证

内部项目
