"""API 请求和响应模型定义"""

from datetime import datetime
from typing import Optional, Dict, Any, List
from pydantic import BaseModel, Field

from conversation_manager.core.models import (
    SessionStatus,
    SenderType,
    PayloadType,
    Message,
    Session
)


# ========== 请求模型 ==========

class CreateSessionRequest(BaseModel):
    """创建会话请求"""
    customer_id: str = Field(..., description="客户ID")
    channel: str = Field(..., description="渠道")
    initial_message: Optional[Dict[str, Any]] = Field(None, description="初始消息")
    language: Optional[str] = Field(None, description="语言")
    metadata: Optional[Dict[str, Any]] = Field(None, description="元数据")


class AddMessageRequest(BaseModel):
    """添加消息请求"""
    sender_type: SenderType = Field(..., description="发送者类型")
    text: Optional[str] = Field(None, description="消息文本")
    payload_type: PayloadType = Field(PayloadType.TEXT, description="消息类型")
    attachments: Optional[Dict[str, Any]] = Field(None, description="附件")
    nlu_result: Optional[Dict[str, Any]] = Field(None, description="NLU结果")


class UpdateSessionStatusRequest(BaseModel):
    """更新会话状态请求"""
    status: SessionStatus = Field(..., description="新状态")
    reason: Optional[str] = Field(None, description="变更原因")
    metadata: Optional[Dict[str, Any]] = Field(None, description="元数据")


class CloseSessionRequest(BaseModel):
    """关闭会话请求"""
    reason: Optional[str] = Field(None, description="关闭原因")
    summary: Optional[str] = Field(None, description="会话摘要")


class GenerateSnapshotRequest(BaseModel):
    """生成快照请求"""
    format: str = Field("json", description="快照格式")
    include_messages: bool = Field(True, description="是否包含消息")
    include_nlu_history: bool = Field(True, description="是否包含NLU历史")


class RouteDecisionRequest(BaseModel):
    """路由决策请求"""
    nlu_result: Dict[str, Any] = Field(..., description="NLU结果")


# ========== 响应模型 ==========

class SessionResponse(BaseModel):
    """会话响应"""
    session_id: str
    customer_id: str
    channel: str
    status: SessionStatus
    language: Optional[str] = None
    route_queue: Optional[str] = None
    priority: str
    created_at: datetime
    last_active_at: datetime
    closed_at: Optional[datetime] = None
    metadata: Optional[Dict[str, Any]] = None


class MessageResponse(BaseModel):
    """消息响应"""
    message_id: str
    session_id: str
    sender_type: SenderType
    payload_type: PayloadType
    text: Optional[str] = None
    attachments: Optional[Dict[str, Any]] = None
    nlu_result: Optional[Dict[str, Any]] = None
    timestamp: datetime


class ContextResponse(BaseModel):
    """上下文响应"""
    session_id: str
    messages: List[MessageResponse]
    summary: Optional[str] = None
    user_profile: Optional[Dict[str, Any]] = None


class SnapshotResponse(BaseModel):
    """快照响应"""
    session_id: str
    snapshot: Dict[str, Any]
    generated_at: datetime


class RouteDecisionResponse(BaseModel):
    """路由决策响应"""
    session_id: str
    route_queue: str
    priority: str
    reason: str
    estimated_wait_time: int = 0


class SuccessResponse(BaseModel):
    """成功响应"""
    success: bool = True
    message: str
    data: Optional[Dict[str, Any]] = None


class ErrorResponse(BaseModel):
    """错误响应"""
    success: bool = False
    error: str
    detail: Optional[str] = None
