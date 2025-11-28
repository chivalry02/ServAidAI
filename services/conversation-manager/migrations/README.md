# 数据库迁移说明

## 概述

本目录包含对话与会话管理服务的数据库迁移脚本。

## 迁移脚本

### 001_initial_schema.sql

初始化数据库表结构,包含:
- `sessions`: 会话主表
- `messages`: 消息表
- `context_summaries`: 上下文摘要表
- `session_snapshots`: 会话快照表
- `session_state_history`: 状态变更历史表

## 执行迁移

### 前置条件

1. 确保 PostgreSQL 已安装并运行
2. 创建数据库和用户

```bash
# 连接到 PostgreSQL
psql -U postgres

# 创建数据库
CREATE DATABASE servaidai;

# 创建用户(如果还没有)
CREATE USER servaidai_user WITH PASSWORD 'your_password';

# 授予权限
GRANT ALL PRIVILEGES ON DATABASE servaidai TO servaidai_user;
```

### 执行迁移脚本

```bash
# 方法1: 使用 psql 命令
psql -U servaidai_user -d servaidai -f migrations/001_initial_schema.sql

# 方法2: 在 psql 交互式界面中
psql -U servaidai_user -d servaidai
\i migrations/001_initial_schema.sql
```

### 验证迁移

```sql
-- 查看所有表
\dt

-- 查看表结构
\d sessions
\d messages
\d context_summaries
\d session_snapshots
\d session_state_history

-- 查看索引
\di
```

## 回滚

如需回滚,执行以下 SQL:

```sql
DROP TABLE IF EXISTS session_state_history CASCADE;
DROP TABLE IF EXISTS session_snapshots CASCADE;
DROP TABLE IF EXISTS context_summaries CASCADE;
DROP TABLE IF EXISTS messages CASCADE;
DROP TABLE IF EXISTS sessions CASCADE;
```

## 注意事项

1. 执行迁移前请备份数据库
2. 确保数据库连接信息正确
3. 生产环境执行前请在测试环境验证
