import uuid
from datetime import datetime
from typing import Dict, Optional
from channel_gateway.core.database import db
from channel_gateway.core.logging import logger
from channel_gateway.models.domain import Channel

class IdentityMapper:
    """身份映射器"""
    
    async def find_customer_by_identifiers(
        self, 
        identifiers: Dict[str, str]
    ) -> Optional[str]:
        """
        通过标识符查找客户
        
        Args:
            identifiers: 标识符字典（phone, email, openid等）
            
        Returns:
            客户ID，如果不存在返回None
        """
        # 优先通过手机号查找
        if "phone" in identifiers and identifiers["phone"]:
            customer = await db.fetchrow(
                "SELECT customer_id FROM customers WHERE phone = $1",
                identifiers["phone"]
            )
            if customer:
                return customer["customer_id"]
        
        # 通过邮箱查找
        if "email" in identifiers and identifiers["email"]:
            customer = await db.fetchrow(
                "SELECT customer_id FROM customers WHERE email = $1",
                identifiers["email"]
            )
            if customer:
                return customer["customer_id"]
        
        return None
