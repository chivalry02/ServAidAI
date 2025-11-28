import uuid
from datetime import datetime, timedelta
from typing import Optional
from channel_gateway.core.database import db
from channel_gateway.config import settings
from channel_gateway.core.logging import logger

class RateLimiter:
    """限流器（Token Bucket）"""
    
    async def _get_or_create_record(
        self, 
        customer_id: Optional[str], 
        channel: str
    ) -> dict:
        """获取或创建限流记录"""
        record_id = f"{customer_id or 'anonymous'}:{channel}"
        
        # 尝试获取现有记录
        record = await db.fetchrow(
            """
            SELECT * FROM rate_limit_records 
            WHERE customer_id = $1 AND channel = $2
            """,
            customer_id,
            channel
        )
        
        if record:
            return dict(record)
        
        # 创建新记录
        new_record_id = str(uuid.uuid4())
        await db.execute(
            """
            INSERT INTO rate_limit_records (
                record_id, customer_id, channel, tokens,
                last_refill_at, created_at, updated_at
            ) VALUES ($1, $2, $3, $4, $5, $6, $7)
            """,
            new_record_id,
            customer_id,
            channel,
            settings.RATE_LIMIT_TOKENS_PER_MINUTE,  # 初始token数
            datetime.utcnow(),
            datetime.utcnow(),
            datetime.utcnow(),
        )
        
        return {
            "record_id": new_record_id,
            "customer_id": customer_id,
            "channel": channel,
            "tokens": settings.RATE_LIMIT_TOKENS_PER_MINUTE,
            "last_refill_at": datetime.utcnow(),
        }
    
    async def _refill_tokens(self, record: dict, channel: str):
        """补充token"""
        now = datetime.utcnow()
        last_refill = record["last_refill_at"]
        
        # 计算需要补充的token数（每分钟补充）
        minutes_passed = (now - last_refill).total_seconds() / 60
        tokens_to_add = int(minutes_passed * settings.RATE_LIMIT_TOKENS_PER_MINUTE)
        
        if tokens_to_add > 0:
            new_tokens = min(
                record["tokens"] + tokens_to_add,
                settings.RATE_LIMIT_TOKENS_PER_MINUTE
            )
            
            await db.execute(
                """
                UPDATE rate_limit_records 
                SET tokens = $1, last_refill_at = $2, updated_at = $3
                WHERE record_id = $4
                """,
                new_tokens,
                now,
                now,
                record["record_id"],
            )
            
            record["tokens"] = new_tokens
            record["last_refill_at"] = now
    
    async def check_rate_limit(
        self, 
        customer_id: Optional[str], 
        channel: str
    ) -> bool:
        """
        检查是否超过限流
        
        Args:
            customer_id: 客户ID（None表示匿名用户）
            channel: 渠道类型
            
        Returns:
            True表示允许，False表示限流
        """
        if not settings.RATE_LIMIT_ENABLED:
            return True
        
        # 获取或创建限流记录
        record = await self._get_or_create_record(customer_id, channel)
        
        # 补充token
        await self._refill_tokens(record, channel)
        
        # 检查token数量
        if record["tokens"] >= 1:
            # 消耗一个token
            await db.execute(
                """
                UPDATE rate_limit_records 
                SET tokens = tokens - 1, updated_at = $1
                WHERE record_id = $2
                """,
                datetime.utcnow(),
                record["record_id"],
            )
            
            logger.debug(
                "Rate limit check passed",
                customer_id=customer_id,
                channel=channel,
                remaining_tokens=record["tokens"] - 1,
            )
            return True
        else:
            # 限流触发
            logger.warning(
                "Rate limit exceeded",
                customer_id=customer_id,
                channel=channel,
            )
            return False
    
    async def record_rate_limit_event(
        self, 
        customer_id: Optional[str], 
        channel: str
    ):
        """记录限流事件"""
        await db.execute(
            """
            INSERT INTO audit_logs (
                log_id, event_type, customer_id, channel,
                action, details, created_at
            ) VALUES ($1, $2, $3, $4, $5, $6, $7)
            """,
            str(uuid.uuid4()),
            "rate_limit",
            customer_id,
            channel,
            "rate_limit_exceeded",
            {"customer_id": customer_id, "channel": channel},
            datetime.utcnow(),
        )
