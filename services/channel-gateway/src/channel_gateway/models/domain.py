from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from datetime import datetime
from enum import Enum

class Channel(str, Enum):
    """渠道类型"""
    WEBCHAT = "webchat"
    EMAIL = "email"
    SLACK = "slack"

class MessageType(str, Enum):
    """消息类型"""
    TEXT = "text"
    IMAGE = "image"
    VOICE = "voice"
    FILE = "file"

class StandardMessage(BaseModel):
    """标准化消息格式"""
    event_id: str = Field(..., description="事件ID，UUID v4")
    session_id: str = Field(..., description="会话ID")
    customer_id: str = Field(..., description="客户ID")
    channel: Channel = Field(..., description="渠道类型")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="时间戳")
    message_type: MessageType = Field(default=MessageType.TEXT, description="消息类型")
    message_id: Optional[str] = Field(None, description="渠道消息ID")
    content_hash: Optional[str] = Field(None, description="内容哈希")
    payload: Dict[str, Any] = Field(..., description="消息负载")
    original_payload: Optional[Dict[str, Any]] = Field(None, description="原始负载")
    pii_detected: Optional[Dict[str, Any]] = Field(None, description="检测到的PII")
    created_at: datetime = Field(default_factory=datetime.utcnow)

class MessageRequest(BaseModel):
    """消息请求模型"""
    session_id: str = Field(..., description="会话ID")
    user_id: str = Field(..., description="用户ID")
    message: str = Field(..., description="消息内容")
    message_id: Optional[str] = Field(None, description="消息ID")
    timestamp: Optional[datetime] = Field(None, description="时间戳")
    attachments: Optional[List[Dict[str, Any]]] = Field(default_factory=list)

class MessageResponse(BaseModel):
    """消息响应模型"""
    success: bool
    event_id: Optional[str] = None
    session_id: Optional[str] = None
    reply: Optional[str] = None
    confidence: Optional[float] = None
    processed_at: Optional[datetime] = None
    error: Optional[Dict[str, Any]] = None

class Customer(BaseModel):
    """客户模型"""
    customer_id: str
    phone: Optional[str] = None
    email: Optional[str] = None
    created_at: datetime
    last_active_at: datetime

class Session(BaseModel):
    """会话模型"""
    session_id: str
    customer_id: str
    channel: Channel
    status: str = "active"
    metadata: Optional[Dict[str, Any]] = None
    created_at: datetime
    last_active_at: datetime
