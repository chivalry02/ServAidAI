# 数据库迁移指南

## 概述

本文档说明如何执行 Channel Gateway 的数据库迁移。

## 前置条件

### 1. PostgreSQL 数据库

确保 PostgreSQL 14+ 已安装并运行：

```bash
# macOS (使用 Homebrew)
brew install postgresql@14
brew services start postgresql@14

# 或使用 Docker
docker run -d \
  --name channel-gateway-db \
  -e POSTGRES_USER=channel_gateway \
  -e POSTGRES_PASSWORD=your_password \
  -e POSTGRES_DB=channel_gateway \
  -p 5432:5432 \
  pgvector/pgvector:pg14
```

### 2. pgvector 扩展

如果使用本地 PostgreSQL，需要安装 pgvector 扩展：

```bash
# macOS
brew install pgvector

# 或使用 Docker 镜像（已包含 pgvector）
# 使用 pgvector/pgvector:pg14 镜像
```

### 3. 环境变量配置

复制 `.env.example` 为 `.env` 并配置数据库连接：

```bash
cp .env.example .env
```

编辑 `.env` 文件，设置正确的数据库连接字符串：

```env
DATABASE_URL=postgresql://channel_gateway:your_password@localhost:5432/channel_gateway
```

## 数据库初始化

在执行迁移之前，需要先创建数据库用户和数据库。

### 方法 1：使用初始化脚本（推荐）

我们提供了一个脚本来自动创建用户、数据库并启用必要的扩展。

```bash
# 默认使用 postgres 用户连接本地数据库
./scripts/init_db.sh

# 或者指定超级用户名
./scripts/init_db.sh my_superuser
```

可以通过环境变量自定义配置：

```bash
DB_USER=myuser DB_PASSWORD=mypass ./scripts/init_db.sh
```

### 方法 2：手动创建

如果你想手动执行 SQL 命令：

```sql
-- 1. 创建用户
CREATE USER channel_gateway WITH PASSWORD 'your_password';

-- 2. 创建数据库
CREATE DATABASE channel_gateway OWNER channel_gateway;

-- 3. 连接到新数据库
\c channel_gateway

-- 4. 启用 pgvector 扩展
CREATE EXTENSION IF NOT EXISTS vector;
```

## 执行迁移

### 方法 1：使用迁移脚本（推荐）

```bash
# 激活虚拟环境
source venv/bin/activate

# 执行迁移
python scripts/migrate.py
```

迁移脚本会：
1. 连接到数据库
2. 读取并执行 `migrations/001_initial_schema.sql`
3. 验证表是否创建成功
4. 验证 pgvector 扩展是否启用
5. 输出详细的日志信息

### 方法 2：手动执行 SQL

```bash
# 使用 psql 命令行工具
psql $DATABASE_URL -f migrations/001_initial_schema.sql
```

## 验证迁移

### 1. 检查表是否创建

```bash
psql $DATABASE_URL -c "\dt"
```

应该看到以下 6 张表：
- `customers` - 客户表
- `sessions` - 会话表
- `channel_identities` - 渠道身份映射表
- `messages` - 消息表
- `rate_limit_records` - 限流记录表
- `audit_logs` - 审计日志表

### 2. 检查索引

```bash
psql $DATABASE_URL -c "\di"
```

### 3. 检查 pgvector 扩展

```bash
psql $DATABASE_URL -c "SELECT * FROM pg_extension WHERE extname = 'vector';"
```

### 4. 查看表结构

```bash
# 查看某个表的详细结构
psql $DATABASE_URL -c "\d customers"
```

## 数据库表结构

### customers（客户表）
- `customer_id` - 客户唯一标识（主键）
- `phone` - 手机号
- `email` - 邮箱
- `created_at` - 创建时间
- `last_active_at` - 最后活跃时间
- `updated_at` - 更新时间

### sessions（会话表）
- `session_id` - 会话唯一标识（主键）
- `customer_id` - 关联的客户ID（外键）
- `channel` - 渠道类型
- `status` - 会话状态
- `metadata` - 会话元数据（JSONB）
- `created_at` - 创建时间
- `last_active_at` - 最后活跃时间
- `updated_at` - 更新时间

### channel_identities（渠道身份映射表）
- `identity_id` - 身份映射唯一标识（主键）
- `channel` - 渠道类型
- `channel_user_id` - 渠道中的用户ID
- `customer_id` - 映射到的统一客户ID（外键）
- `created_at` - 创建时间
- `updated_at` - 更新时间
- **唯一约束**：(channel, channel_user_id)

### messages（消息表）
- `event_id` - 事件唯一标识（主键）
- `session_id` - 关联的会话ID（外键）
- `customer_id` - 关联的客户ID（外键）
- `channel` - 渠道类型
- `message_id` - 渠道原始消息ID
- `message_type` - 消息类型
- `content_hash` - 消息内容哈希（用于去重）
- `payload` - 标准化后的消息负载（JSONB）
- `original_payload` - 原始消息负载（JSONB）
- `pii_detected` - 检测到的PII信息（JSONB）
- `nlu_response` - NLU服务的响应（JSONB）
- `created_at` - 创建时间

### rate_limit_records（限流记录表）
- `record_id` - 记录唯一标识（主键）
- `customer_id` - 关联的客户ID
- `channel` - 渠道类型
- `tokens` - 当前可用令牌数
- `last_refill_at` - 最后一次令牌补充时间
- `created_at` - 创建时间
- `updated_at` - 更新时间

### audit_logs（审计日志表）
- `log_id` - 日志唯一标识（主键）
- `event_type` - 事件类型
- `event_id` - 关联的事件ID
- `session_id` - 关联的会话ID
- `customer_id` - 关联的客户ID
- `channel` - 渠道类型
- `action` - 操作类型
- `details` - 详细信息（JSONB）
- `created_at` - 创建时间

## 故障排除

### 错误：连接被拒绝

```
[Errno 61] Connect call failed
```

**原因**：PostgreSQL 服务未运行

**解决方案**：
```bash
# macOS
brew services start postgresql@14

# 或启动 Docker 容器
docker start channel-gateway-db
```

### 错误：数据库不存在

```
database "channel_gateway" does not exist
```

**解决方案**：
```bash
# 创建数据库
createdb channel_gateway

# 或使用 psql
psql -U postgres -c "CREATE DATABASE channel_gateway;"
```

### 错误：pgvector 扩展不可用

```
extension "vector" is not available
```

**解决方案**：
```bash
# 安装 pgvector 扩展
brew install pgvector

# 或使用包含 pgvector 的 Docker 镜像
docker run -d pgvector/pgvector:pg14
```

## 回滚迁移

如果需要回滚迁移，可以手动删除表：

```sql
-- 警告：这将删除所有数据！
DROP TABLE IF EXISTS audit_logs CASCADE;
DROP TABLE IF EXISTS rate_limit_records CASCADE;
DROP TABLE IF EXISTS messages CASCADE;
DROP TABLE IF EXISTS channel_identities CASCADE;
DROP TABLE IF EXISTS sessions CASCADE;
DROP TABLE IF EXISTS customers CASCADE;
DROP EXTENSION IF EXISTS vector;
```

## 幂等性

迁移脚本使用 `CREATE TABLE IF NOT EXISTS` 和 `CREATE INDEX IF NOT EXISTS`，因此可以安全地重复执行，不会导致错误或数据丢失。
