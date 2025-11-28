"""自定义异常类"""

from typing import Optional, Dict, Any


class ConversationManagerException(Exception):
    """基础异常类"""
    
    def __init__(
        self,
        message: str,
        error_code: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None
    ):
        super().__init__(message)
        self.message = message
        self.error_code = error_code or self.__class__.__name__
        self.details = details or {}


class SessionNotFoundError(ConversationManagerException):
    """会话不存在异常"""
    
    def __init__(self, session_id: str, **kwargs):
        super().__init__(
            message=f"Session not found: {session_id}",
            error_code="SESSION_NOT_FOUND",
            details={"session_id": session_id, **kwargs}
        )


class InvalidStateTransitionError(ConversationManagerException):
    """无效的状态转换异常"""
    
    def __init__(self, from_status: str, to_status: str, **kwargs):
        super().__init__(
            message=f"Invalid state transition from {from_status} to {to_status}",
            error_code="INVALID_STATE_TRANSITION",
            details={
                "from_status": from_status,
                "to_status": to_status,
                **kwargs
            }
        )


class ContextRetrievalError(ConversationManagerException):
    """上下文检索错误"""
    
    def __init__(self, session_id: str, reason: str, **kwargs):
        super().__init__(
            message=f"Failed to retrieve context for session {session_id}: {reason}",
            error_code="CONTEXT_RETRIEVAL_ERROR",
            details={"session_id": session_id, "reason": reason, **kwargs}
        )


class RouteDecisionError(ConversationManagerException):
    """路由决策错误"""
    
    def __init__(self, session_id: str, reason: str, **kwargs):
        super().__init__(
            message=f"Failed to make route decision for session {session_id}: {reason}",
            error_code="ROUTE_DECISION_ERROR",
            details={"session_id": session_id, "reason": reason, **kwargs}
        )


class SnapshotGenerationError(ConversationManagerException):
    """快照生成错误"""
    
    def __init__(self, session_id: str, reason: str, **kwargs):
        super().__init__(
            message=f"Failed to generate snapshot for session {session_id}: {reason}",
            error_code="SNAPSHOT_GENERATION_ERROR",
            details={"session_id": session_id, "reason": reason, **kwargs}
        )


class DatabaseError(ConversationManagerException):
    """数据库错误"""
    
    def __init__(self, operation: str, reason: str, **kwargs):
        super().__init__(
            message=f"Database error during {operation}: {reason}",
            error_code="DATABASE_ERROR",
            details={"operation": operation, "reason": reason, **kwargs}
        )


class CacheError(ConversationManagerException):
    """缓存错误"""
    
    def __init__(self, operation: str, reason: str, **kwargs):
        super().__init__(
            message=f"Cache error during {operation}: {reason}",
            error_code="CACHE_ERROR",
            details={"operation": operation, "reason": reason, **kwargs}
        )


class ValidationError(ConversationManagerException):
    """数据验证错误"""
    
    def __init__(self, field: str, reason: str, **kwargs):
        super().__init__(
            message=f"Validation error for field {field}: {reason}",
            error_code="VALIDATION_ERROR",
            details={"field": field, "reason": reason, **kwargs}
        )


class LangChainError(ConversationManagerException):
    """LangChain服务错误"""
    
    def __init__(self, operation: str, reason: str, **kwargs):
        super().__init__(
            message=f"LangChain error during {operation}: {reason}",
            error_code="LANGCHAIN_ERROR",
            details={"operation": operation, "reason": reason, **kwargs}
        )


class MessageNotFoundError(ConversationManagerException):
    """消息不存在异常"""
    
    def __init__(self, message_id: str, **kwargs):
        super().__init__(
            message=f"Message not found: {message_id}",
            error_code="MESSAGE_NOT_FOUND",
            details={"message_id": message_id, **kwargs}
        )


class DuplicateMessageError(ConversationManagerException):
    """重复消息异常"""
    
    def __init__(self, message_id: str, **kwargs):
        super().__init__(
            message=f"Duplicate message: {message_id}",
            error_code="DUPLICATE_MESSAGE",
            details={"message_id": message_id, **kwargs}
        )


class SessionClosedError(ConversationManagerException):
    """会话已关闭异常"""

class RouteConfigException(ConversationManagerException):
    """路由配置异常"""
    pass
