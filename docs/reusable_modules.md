# 可复用模块文档

本文档介绍了 `libs/common-utils` 和 `libs/data-models` 中提供的可复用模块，旨在帮助其他服务（如 NLU 服务、对话管理服务）快速集成通用功能，并由其他服务共同维护。

## 1. 通用工具库 (libs/common-utils)

### 1.1 配置管理 (Config)

提供基于 `pydantic-settings` 的基础配置类，支持从 `.env` 文件和环境变量加载配置。

**使用方法：**

```python
from pydantic import Field
from common_utils.config import BaseAppSettings

class Settings(BaseAppSettings):
    # 定义服务特有的配置
    MY_SERVICE_PORT: int = Field(default=8080, env="MY_SERVICE_PORT")
    
    class Config:
        env_file = ".env"

settings = Settings()
```

**基础配置项：**
- `APP_NAME`: 应用名称
- `APP_VERSION`: 应用版本
- `DEBUG`: 调试模式
- `SERVER_HOST`: 服务监听地址
- `SERVER_PORT`: 服务监听端口
- `LOG_LEVEL`: 日志级别
- `LOG_FORMAT`: 日志格式 (json/text)

### 1.2 日志管理 (Logging)

提供基于 `structlog` 的结构化日志配置，支持 JSON 格式输出，便于 ELK 集成。

**使用方法：**

```python
from common_utils.logging import configure_logging
from my_service.config import settings

logger = configure_logging(
    log_level=settings.LOG_LEVEL,
    log_format=settings.LOG_FORMAT
)

logger.info("Service started", port=settings.SERVER_PORT)
```

### 1.3 数据库连接池 (Database)

提供基于 `asyncpg` 的 PostgreSQL 异步连接池管理。

**使用方法：**

```python
from common_utils.database import Database
from my_service.config import settings

db = Database(
    database_url=settings.DATABASE_URL,
    min_size=5,
    max_size=20
)

# 初始化
await db.connect()

# 查询
rows = await db.fetch("SELECT * FROM users WHERE id = $1", user_id)

# 关闭
await db.close()
```

### 1.4 基础异常 (Exceptions)

提供统一的异常基类，便于统一错误处理。

**使用方法：**

```python
from common_utils.exceptions import ValidationError, DatabaseError

raise ValidationError("Invalid input", details={"field": "email"})
```

## 2. 数据模型库 (libs/data-models)

### 2.1 统一响应模型 (Response)

提供统一的 API 响应格式。

**使用方法：**

```python
from data_models.response import Response, ErrorResponse

# 成功响应
class UserResponse(Response[UserSchema]):
    pass

# 错误响应
class MyErrorResponse(ErrorResponse):
    pass
```

### 2.2 基础模型 (Base)

提供带有常用配置（如 `populate_by_name`）的基础 Pydantic 模型。

**使用方法：**

```python
from data_models.base import BaseSchema, TimestampMixin

class User(BaseSchema, TimestampMixin):
    id: str
    name: str
```
