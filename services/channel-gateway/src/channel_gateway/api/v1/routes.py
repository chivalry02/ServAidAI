from fastapi import APIRouter, HTTPException, Depends, status, Path
from typing import Dict, Any
from datetime import datetime
from channel_gateway.api.v1.schemas import (
    MessageRequestSchema,
    MessageResponseSchema,
    ErrorResponseSchema,
    MessageDetailSchema,
    SessionMessagesSchema,
    IdentityMapRequestSchema,
    IdentityMapResponseSchema,
)
from channel_gateway.models.domain import Channel, MessageRequest
from channel_gateway.processors.normalizer import MessageNormalizer
from channel_gateway.processors.deduplicator import MessageDeduplicator
from channel_gateway.processors.pii_masker import PIIMasker
from channel_gateway.processors.rate_limiter import RateLimiter
from channel_gateway.processors.identity_mapper import IdentityMapper
from channel_gateway.services.nlu_client import NLUServiceClient
from channel_gateway.services.message_service import MessageService
from channel_gateway.core.security import verify_api_key
from channel_gateway.core.logging import logger

router = APIRouter()

# 初始化组件
normalizer = MessageNormalizer()
deduplicator = MessageDeduplicator()
pii_masker = PIIMasker()
rate_limiter = RateLimiter()
identity_mapper = IdentityMapper()
nlu_client = NLUServiceClient()
message_service = MessageService()

@router.post(
    "/channels/{channel}/messages",
    response_model=MessageResponseSchema,
    status_code=status.HTTP_200_OK,
)
async def receive_message(
    channel: Channel = Path(..., description="渠道类型"),
    request: MessageRequestSchema = ...,
    raw_data: Dict[str, Any] = None,
    api_key: str = Depends(verify_api_key),
):
    """
    接收渠道消息
    
    处理流程：
    1. 消息标准化
    2. 限流检查
    3. 去重检查
    4. 身份映射
    5. PII 脱敏
    6. 调用 NLU 服务
    7. 保存消息
    8. 返回响应
    """
    try:
        # 1. 转换为领域模型
        message_request = MessageRequest(
            session_id=request.session_id,
            user_id=request.user_id,
            message=request.message,
            message_id=request.message_id,
            timestamp=request.timestamp,
            attachments=request.attachments,
        )
        
        # 2. 消息标准化
        standard_message = await normalizer.normalize(
            channel, message_request, raw_data or {}
        )
        
        # 3. 提取标识符并映射身份
        identifiers = normalizer.extract_identifiers(
            channel, message_request, raw_data or {}
        )
        customer_id = await identity_mapper.map_identity(
            channel, request.user_id, identifiers
        )
        standard_message.customer_id = customer_id
        
        # 4. 限流检查
        if not await rate_limiter.check_rate_limit(customer_id, channel.value):
            await rate_limiter.record_rate_limit_event(customer_id, channel.value)
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail={
                    "code": "RATE_LIMIT_EXCEEDED",
                    "message": "请求过于频繁，请稍后再试",
                    "retry_after": 60,
                },
            )
        
        # 5. 去重检查
        is_dup, existing_event_id = await deduplicator.is_duplicate(standard_message)
        if is_dup:
            # 返回已处理的结果
            existing_response = await message_service.get_duplicate_message_response(
                existing_event_id
            )
            return MessageResponseSchema(
                success=True,
                event_id=existing_event_id,
                session_id=request.session_id,
                reply=existing_response.get("reply") if existing_response else None,
                processed_at=datetime.utcnow(),
            )
        
        # 6. PII 脱敏
        if standard_message.payload.get("text"):
            masked_text, pii_detected = pii_masker.mask_message(
                standard_message.payload["text"]
            )
            standard_message.payload["text"] = masked_text
            standard_message.pii_detected = pii_detected
        
        # 7. 调用 NLU 服务
        try:
            nlu_response = await nlu_client.call_nlu(
                message=standard_message.payload.get("text", ""),
                session_id=request.session_id,
            )
        except Exception as e:
            logger.error("NLU service call failed", error=str(e), exc_info=True)
            # NLU 失败不应阻断流程，可以记录错误并继续，或者返回错误
            # 这里选择记录错误，nlu_response 为 None
            nlu_response = {"error": "NLU service unavailable"}
        
        # 8. 保存消息
        await message_service.save_message(standard_message, nlu_response)
        await deduplicator.mark_as_processed(standard_message)
        
        # 9. 返回响应
        return MessageResponseSchema(
            success=True,
            event_id=standard_message.event_id,
            session_id=request.session_id,
            reply=nlu_response.get("reply") if nlu_response else None,
            confidence=nlu_response.get("confidence") if nlu_response else None,
            processed_at=datetime.utcnow(),
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Message processing failed", error=str(e), exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "code": "INTERNAL_ERROR",
                "message": "服务器内部错误",
            },
        )

@router.get(
    "/messages/{event_id}",
    response_model=MessageDetailSchema,
)
async def get_message(
    event_id: str = Path(..., description="事件ID"),
    api_key: str = Depends(verify_api_key),
):
    """获取消息详情"""
    message = await message_service.get_message(event_id)
    
    if not message:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Message not found",
        )
    
    return MessageDetailSchema(**message)

@router.get(
    "/sessions/{session_id}/messages",
    response_model=SessionMessagesSchema,
)
async def get_session_messages(
    session_id: str = Path(..., description="会话ID"),
    limit: int = 50,
    api_key: str = Depends(verify_api_key),
):
    """获取会话历史消息"""
    messages = await message_service.get_session_messages(session_id, limit)
    
    return SessionMessagesSchema(
        session_id=session_id,
        messages=[MessageDetailSchema(**msg) for msg in messages],
    )

@router.post(
    "/identity/map",
    response_model=IdentityMapResponseSchema,
)
async def map_identity(
    request: IdentityMapRequestSchema,
    api_key: str = Depends(verify_api_key),
):
    """身份映射 API"""
    # 检查是否已存在映射
    existing_customer_id = await identity_mapper.get_customer_by_channel_identity(
        request.channel, request.user_id
    )
    
    if existing_customer_id:
        return IdentityMapResponseSchema(
            customer_id=existing_customer_id,
            created=False,
        )
    
    # 创建新映射
    customer_id = await identity_mapper.map_identity(
        request.channel, request.user_id, request.identifiers
    )
    
    return IdentityMapResponseSchema(
        customer_id=customer_id,
        created=True,
    )
