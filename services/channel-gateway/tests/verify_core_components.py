import asyncio
import uuid
from datetime import datetime
from unittest.mock import MagicMock, AsyncMock, patch
from channel_gateway.models.domain import MessageRequest, Channel, StandardMessage
from channel_gateway.processors.normalizer import MessageNormalizer
from channel_gateway.processors.pii_masker import PIIMasker
from channel_gateway.processors.deduplicator import MessageDeduplicator
from channel_gateway.processors.rate_limiter import RateLimiter
from channel_gateway.config import settings

async def verify_components():
    print("Starting verification of core components (with Mock DB)...")
    
    try:
        # 1. 验证消息标准化 (不需要 DB)
        print("\n[1] Verifying Message Normalizer...")
        normalizer = MessageNormalizer()
        request = MessageRequest(
            session_id=str(uuid.uuid4()),
            user_id="user123",
            message="Hello, my phone is 13800138000",
            timestamp=datetime.utcnow()
        )
        raw_data = {"phone": "13800138000"}
        
        standard_message = await normalizer.normalize(Channel.WEBCHAT, request, raw_data)
        print(f"Normalized message: {standard_message.event_id}")
        assert standard_message.channel == Channel.WEBCHAT
        assert standard_message.payload["text"] == "Hello, my phone is 13800138000"
        print("✅ Message Normalizer verified.")
        
        # 2. 验证 PII 脱敏 (不需要 DB)
        print("\n[2] Verifying PII Masker...")
        pii_masker = PIIMasker()
        masked_text, pii_info = pii_masker.mask_message(standard_message.payload["text"])
        print(f"Original: {standard_message.payload['text']}")
        print(f"Masked: {masked_text}")
        print(f"PII Info: {pii_info}")
        assert "138****8000" in masked_text
        assert "phones" in pii_info
        print("✅ PII Masker verified.")
        
        # 3. 验证消息去重 (Mock DB)
        print("\n[3] Verifying Message Deduplicator...")
        with patch("channel_gateway.processors.deduplicator.db") as mock_db:
            deduplicator = MessageDeduplicator()
            
            # 模拟第一次检查（无重复）
            mock_db.fetchrow = AsyncMock(return_value=None)
            is_dup, existing_id = await deduplicator.is_duplicate(standard_message)
            print(f"Is duplicate (first time): {is_dup}")
            assert not is_dup
            
            # 模拟标记处理
            mock_db.execute = AsyncMock()
            await deduplicator.mark_as_processed(standard_message)
            print("Marked as processed.")
            
            # 模拟第二次检查（有重复）
            mock_db.fetchrow = AsyncMock(return_value={"event_id": standard_message.event_id})
            is_dup, existing_id = await deduplicator.is_duplicate(standard_message)
            print(f"Is duplicate (second time): {is_dup}, Existing ID: {existing_id}")
            assert is_dup
            assert existing_id == standard_message.event_id
            print("✅ Message Deduplicator verified.")
        
        # 4. 验证限流 (Mock DB)
        print("\n[4] Verifying Rate Limiter...")
        with patch("channel_gateway.processors.rate_limiter.db") as mock_db:
            rate_limiter = RateLimiter()
            customer_id = "cust_test_001"
            channel = "webchat"
            
            # 模拟获取记录（有足够 token）
            mock_db.fetchrow = AsyncMock(return_value={
                "record_id": "rec_123",
                "tokens": 10,
                "last_refill_at": datetime.utcnow()
            })
            mock_db.execute = AsyncMock()
            
            allowed = await rate_limiter.check_rate_limit(customer_id, channel)
            print(f"Check with tokens: {allowed}")
            assert allowed
            
            # 模拟获取记录（无 token）
            mock_db.fetchrow = AsyncMock(return_value={
                "record_id": "rec_123",
                "tokens": 0,
                "last_refill_at": datetime.utcnow()
            })
            
            allowed = await rate_limiter.check_rate_limit(customer_id, channel)
            print(f"Check without tokens: {allowed}")
            assert not allowed
            print("✅ Rate Limiter verified.")

    except Exception as e:
        print(f"❌ Verification failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(verify_components())
