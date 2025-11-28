"""
数据库迁移脚本

执行数据库表结构迁移，支持幂等性和错误处理。

使用方法：
    python scripts/migrate.py

环境变量：
    DATABASE_URL: PostgreSQL 数据库连接字符串
"""

import asyncio
import asyncpg
import sys
from pathlib import Path
from datetime import datetime

# 添加项目根目录到 Python 路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root / "src"))

from channel_gateway.config import settings
from channel_gateway.core.logging import logger


async def run_migration():
    """执行数据库迁移"""
    conn = None
    
    try:
        logger.info("开始数据库迁移", database_url=settings.DATABASE_URL.split("@")[-1])
        
        # 连接数据库
        conn = await asyncpg.connect(settings.DATABASE_URL)
        logger.info("数据库连接成功")
        
        # 读取迁移文件
        migration_file = project_root / "migrations" / "001_initial_schema.sql"
        
        if not migration_file.exists():
            raise FileNotFoundError(f"迁移文件不存在: {migration_file}")
        
        logger.info("读取迁移文件", file=str(migration_file))
        sql = migration_file.read_text(encoding="utf-8")
        
        # 执行迁移
        logger.info("开始执行迁移 SQL")
        await conn.execute(sql)
        
        logger.info("数据库迁移完成", timestamp=datetime.now().isoformat())
        
        # 验证表是否创建成功
        tables = await conn.fetch("""
            SELECT table_name 
            FROM information_schema.tables 
            WHERE table_schema = 'public' 
            AND table_type = 'BASE TABLE'
            ORDER BY table_name
        """)
        
        table_names = [row['table_name'] for row in tables]
        logger.info("已创建的表", tables=table_names, count=len(table_names))
        
        # 验证 pgvector 扩展
        extensions = await conn.fetch("""
            SELECT extname, extversion 
            FROM pg_extension 
            WHERE extname = 'vector'
        """)
        
        if extensions:
            ext = extensions[0]
            logger.info("pgvector 扩展已启用", version=ext['extversion'])
        else:
            logger.warning("pgvector 扩展未找到")
        
        return True
        
    except FileNotFoundError as e:
        logger.error("迁移文件未找到", error=str(e))
        return False
        
    except asyncpg.PostgresError as e:
        logger.error("数据库错误", error=str(e), error_code=e.sqlstate)
        return False
        
    except Exception as e:
        logger.error("迁移失败", error=str(e), error_type=type(e).__name__)
        return False
        
    finally:
        if conn:
            await conn.close()
            logger.info("数据库连接已关闭")


async def verify_migration():
    """验证迁移结果"""
    conn = None
    
    try:
        conn = await asyncpg.connect(settings.DATABASE_URL)
        
        # 检查必需的表
        required_tables = [
            'customers',
            'sessions',
            'channel_identities',
            'messages',
            'rate_limit_records',
            'audit_logs'
        ]
        
        for table_name in required_tables:
            exists = await conn.fetchval("""
                SELECT EXISTS (
                    SELECT FROM information_schema.tables 
                    WHERE table_schema = 'public' 
                    AND table_name = $1
                )
            """, table_name)
            
            if exists:
                logger.info(f"✓ 表 {table_name} 存在")
            else:
                logger.error(f"✗ 表 {table_name} 不存在")
                return False
        
        logger.info("所有必需的表都已创建")
        return True
        
    except Exception as e:
        logger.error("验证失败", error=str(e))
        return False
        
    finally:
        if conn:
            await conn.close()


def main():
    """主函数"""
    try:
        # 执行迁移
        success = asyncio.run(run_migration())
        
        if not success:
            logger.error("迁移失败")
            sys.exit(1)
        
        # 验证迁移
        logger.info("开始验证迁移结果")
        verified = asyncio.run(verify_migration())
        
        if not verified:
            logger.error("迁移验证失败")
            sys.exit(1)
        
        logger.info("迁移和验证都已成功完成")
        sys.exit(0)
        
    except KeyboardInterrupt:
        logger.warning("迁移被用户中断")
        sys.exit(1)
        
    except Exception as e:
        logger.error("未预期的错误", error=str(e))
        sys.exit(1)


if __name__ == "__main__":
    main()
