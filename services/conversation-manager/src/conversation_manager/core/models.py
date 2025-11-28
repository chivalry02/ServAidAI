"""核心数据模型定义"""

from enum import Enum
from datetime import datetime
from typing import Optional, Dict, Any, List
from pydantic import BaseModel, Field


class SessionStatus(str, Enum):
    """会话状态枚举"""
    NEW = "NEW"
    PROCESSING = "PROCESSING"
    RESOLVED = "RESOLVED"
    ESCALATING = "ESCALATING"
    CLOSED = "CLOSED"


class SenderType(str, Enum):
    """发送者类型枚举"""
    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"


class PayloadType(str, Enum):
    """消息负载类型枚举"""
    TEXT = "text"
    IMAGE = "image"
    FILE = "file"
    AUDIO = "audio"


class Message(BaseModel):
    """消息模型"""
    message_id: str
    session_id: str
    sender_type: SenderType
    payload_type: PayloadType = PayloadType.TEXT
    text: Optional[str] = None
    attachments: Optional[Dict[str, Any]] = None
    nlu_result: Optional[Dict[str, Any]] = None
    timestamp: datetime

    class Config:
        json_schema_extra = {
            "example": {
                "message_id": "msg_123",
                "session_id": "sess_abc",
                "sender_type": "user",
                "payload_type": "text",
                "text": "无法登录",
                "timestamp": "2025-01-20T10:00:00Z"
            }
        }


class Session(BaseModel):
    """会话模型"""
    session_id: str
    customer_id: str
    channel: str
    status: SessionStatus = SessionStatus.NEW
    language: Optional[str] = None
    route_queue: Optional[str] = None
    priority: str = "medium"
    created_at: datetime
    last_active_at: datetime
    closed_at: Optional[datetime] = None
    metadata: Optional[Dict[str, Any]] = None

    class Config:
        json_schema_extra = {
            "example": {
                "session_id": "sess_abc123",
                "customer_id": "cus_123",
                "channel": "web_chat",
                "status": "NEW",
                "language": "zh-CN",
                "priority": "medium",
                "created_at": "2025-01-20T10:00:00Z",
                "last_active_at": "2025-01-20T10:00:00Z"
            }
        }


class ConversationContext(BaseModel):
    """对话上下文模型"""
    session_id: str
    messages: List[Message]
    summary: Optional[str] = None
    user_profile: Optional[Dict[str, Any]] = None

    class Config:
        json_schema_extra = {
            "example": {
                "session_id": "sess_abc123",
                "messages": [],
                "summary": "用户报告登录问题",
                "user_profile": {"customer_id": "cus_123", "language": "zh-CN"}
            }
        }


class ContextSummary(BaseModel):
    """上下文摘要模型"""
    summary_id: str
    session_id: str
    summary_text: str
    message_range_start: int
    message_range_end: int
    created_at: datetime

    class Config:
        json_schema_extra = {
            "example": {
                "summary_id": "sum_123",
                "session_id": "sess_abc123",
                "summary_text": "用户报告登录问题,AI正在询问错误码",
                "message_range_start": 1,
                "message_range_end": 10,
                "created_at": "2025-01-20T10:05:00Z"
            }
        }


class SessionSnapshot(BaseModel):
    """会话快照模型"""
    snapshot_id: str
    session_id: str
    snapshot_data: Dict[str, Any]
    format: str = "json"
    created_at: datetime
    created_by: Optional[str] = None

    class Config:
        json_schema_extra = {
            "example": {
                "snapshot_id": "snap_123",
                "session_id": "sess_abc123",
                "snapshot_data": {},
                "format": "json",
                "created_at": "2025-01-20T10:10:00Z"
            }
        }


class SessionStateHistory(BaseModel):
    """会话状态历史模型"""
    history_id: int
    session_id: str
    old_status: Optional[SessionStatus] = None
    new_status: SessionStatus
    changed_by: Optional[str] = None
    reason: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None
    created_at: datetime

    class Config:
        json_schema_extra = {
            "example": {
                "history_id": 1,
                "session_id": "sess_abc123",
                "old_status": "NEW",
                "new_status": "PROCESSING",
                "reason": "收到第一条消息",
                "created_at": "2025-01-20T10:00:00Z"
            }
        }
