"""日志配置和操作日志记录"""

import structlog
from typing import Optional, Dict, Any
from contextvars import ContextVar

# 上下文变量用于存储会话ID
session_id_ctx: ContextVar[Optional[str]] = ContextVar('session_id', default=None)
customer_id_ctx: ContextVar[Optional[str]] = ContextVar('customer_id', default=None)


def add_session_context(
    logger,
    method_name: str,
    event_dict: Dict[str, Any]
) -> Dict[str, Any]:
    """
    添加会话上下文到日志
    
    这是一个structlog处理器,自动添加会话ID和客户ID到日志中
    """
    session_id = session_id_ctx.get()
    customer_id = customer_id_ctx.get()
    
    if session_id:
        event_dict['session_id'] = session_id
    if customer_id:
        event_dict['customer_id'] = customer_id
    
    return event_dict


def setup_operation_logging():
    """
    设置操作日志记录
    
    配置structlog处理器链,添加会话上下文
    """
    structlog.configure(
        processors=[
            structlog.stdlib.filter_by_level,
            structlog.stdlib.add_logger_name,
            structlog.stdlib.add_log_level,
            structlog.stdlib.PositionalArgumentsFormatter(),
            structlog.processors.TimeStamper(fmt="iso"),
            structlog.processors.StackInfoRenderer(),
            structlog.processors.format_exc_info,
            add_session_context,  # 添加会话上下文处理器
            structlog.processors.UnicodeDecoder(),
            structlog.processors.JSONRenderer()
        ],
        context_class=dict,
        logger_factory=structlog.stdlib.LoggerFactory(),
        wrapper_class=structlog.stdlib.BoundLogger,
        cache_logger_on_first_use=True,
    )


class OperationLogger:
    """操作日志记录器"""
    
    def __init__(self):
        self.logger = structlog.get_logger(__name__)
    
    def log_session_created(
        self,
        session_id: str,
        customer_id: str,
        channel: str,
        **kwargs
    ):
        """记录会话创建"""
        self.logger.info(
            "session_created",
            session_id=session_id,
            customer_id=customer_id,
            channel=channel,
            **kwargs
        )
    
    def log_state_changed(
        self,
        session_id: str,
        old_status: str,
        new_status: str,
        reason: Optional[str] = None,
        **kwargs
    ):
        """记录状态转换"""
        self.logger.info(
            "state_changed",
            session_id=session_id,
            old_status=old_status,
            new_status=new_status,
            reason=reason,
            **kwargs
        )
    
    def log_context_retrieved(
        self,
        session_id: str,
        message_count: int,
        duration: float,
        **kwargs
    ):
        """记录上下文检索"""
        self.logger.info(
            "context_retrieved",
            session_id=session_id,
            message_count=message_count,
            duration_seconds=duration,
            **kwargs
        )
    
    def log_message_added(
        self,
        session_id: str,
        message_id: str,
        sender_type: str,
        **kwargs
    ):
        """记录消息添加"""
        self.logger.info(
            "message_added",
            session_id=session_id,
            message_id=message_id,
            sender_type=sender_type,
            **kwargs
        )
    
    def log_route_decision(
        self,
        session_id: str,
        route_queue: str,
        priority: str,
        duration: float,
        **kwargs
    ):
        """记录路由决策"""
        self.logger.info(
            "route_decision",
            session_id=session_id,
            route_queue=route_queue,
            priority=priority,
            duration_seconds=duration,
            **kwargs
        )
    
    def log_snapshot_generated(
        self,
        session_id: str,
        snapshot_id: str,
        format: str,
        duration: float,
        **kwargs
    ):
        """记录快照生成"""
        self.logger.info(
            "snapshot_generated",
            session_id=session_id,
            snapshot_id=snapshot_id,
            format=format,
            duration_seconds=duration,
            **kwargs
        )
    
    def log_error(
        self,
        operation: str,
        error_type: str,
        error_message: str,
        session_id: Optional[str] = None,
        **kwargs
    ):
        """记录错误"""
        self.logger.error(
            "operation_error",
            operation=operation,
            error_type=error_type,
            error_message=error_message,
            session_id=session_id,
            **kwargs
        )
    
    def log_cache_hit(
        self,
        cache_type: str,
        session_id: str,
        **kwargs
    ):
        """记录缓存命中"""
        self.logger.debug(
            "cache_hit",
            cache_type=cache_type,
            session_id=session_id,
            **kwargs
        )
    
    def log_cache_miss(
        self,
        cache_type: str,
        session_id: str,
        **kwargs
    ):
        """记录缓存未命中"""
        self.logger.debug(
            "cache_miss",
            cache_type=cache_type,
            session_id=session_id,
            **kwargs
        )


# 全局操作日志记录器实例
operation_logger = OperationLogger()
