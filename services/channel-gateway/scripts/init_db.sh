#!/bin/bash

# 默认配置
DB_USER=${DB_USER:-channel_gateway}
DB_PASSWORD=${DB_PASSWORD:-123123}
DB_NAME=${DB_NAME:-channel_gateway}
DB_HOST=${DB_HOST:-localhost}
DB_PORT=${DB_PORT:-5432}
SUPERUSER=${1:-postgres}

echo "正在初始化数据库..."
echo "目标: $DB_HOST:$DB_PORT"
echo "用户: $DB_USER"
echo "数据库: $DB_NAME"

# 创建用户
echo "1. 创建用户..."
psql -h $DB_HOST -p $DB_PORT -U $SUPERUSER -c "CREATE USER $DB_USER WITH PASSWORD '$DB_PASSWORD';" 2>/dev/null
if [ $? -eq 0 ]; then
    echo "   用户创建成功"
else
    echo "   用户可能已存在 (忽略错误)"
fi

# 创建数据库
echo "2. 创建数据库..."
psql -h $DB_HOST -p $DB_PORT -U $SUPERUSER -c "CREATE DATABASE $DB_NAME OWNER $DB_USER;" 2>/dev/null
if [ $? -eq 0 ]; then
    echo "   数据库创建成功"
else
    echo "   数据库可能已存在 (忽略错误)"
fi

# 启用扩展
echo "3. 启用 pgvector 扩展..."
psql -h $DB_HOST -p $DB_PORT -U $SUPERUSER -d $DB_NAME -c "CREATE EXTENSION IF NOT EXISTS vector;"

echo "初始化完成！"
