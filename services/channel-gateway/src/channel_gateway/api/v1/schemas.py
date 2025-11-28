from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from channel_gateway.models.domain import Channel
from data_models.response import Response, ErrorResponse

class MessageRequestSchema(BaseModel):
    """消息请求 Schema"""
    session_id: str = Field(..., description="会话ID")
    user_id: str = Field(..., description="用户ID")
    message: str = Field(..., description="消息内容", max_length=10000)
    message_id: Optional[str] = Field(None, description="消息ID")
    timestamp: Optional[datetime] = Field(None, description="时间戳")
    attachments: Optional[List[Dict[str, Any]]] = Field(default_factory=list)

class MessageResponseSchema(Response):
    """消息响应 Schema"""
    pass

class ErrorResponseSchema(ErrorResponse):
    """错误响应 Schema"""
    pass

class MessageDetailSchema(BaseModel):
    """消息详情 Schema"""
    event_id: str
    session_id: str
    customer_id: str
    channel: str
    timestamp: datetime
    message_type: str
    payload: Dict[str, Any]
    pii_detected: Optional[Dict[str, Any]] = None
    nlu_response: Optional[Dict[str, Any]] = None
    created_at: datetime

class SessionMessagesSchema(BaseModel):
    """会话消息列表 Schema"""
    session_id: str
    messages: List[MessageDetailSchema]

class IdentityMapRequestSchema(BaseModel):
    """身份映射请求 Schema"""
    channel: Channel
    user_id: str = Field(..., alias="user_id")
    identifiers: Dict[str, str]

class IdentityMapResponseSchema(BaseModel):
    """身份映射响应 Schema"""
    customer_id: str
    created: bool
