"""会话管理器 - 整合所有核心服务"""

from typing import Optional, Dict, Any
from datetime import datetime
import structlog
from conversation_manager.core.models import (
    Session,
    SessionStatus,
    Message,
    ConversationContext,
    SessionSnapshot,
    SenderType,
    PayloadType
)
from conversation_manager.core.state_machine import SessionStateMachine
from conversation_manager.core.context_manager import ContextManager
from conversation_manager.core.router_service import RouterService
from conversation_manager.core.snapshot_generator import SnapshotGenerator
from conversation_manager.db.repositories.session_repo import SessionRepository
from conversation_manager.utils.id_generator import generate_session_id

logger = structlog.get_logger()


class SessionManager:
    """会话管理器"""
    
    def __init__(self):
        self.session_repo = SessionRepository()
        self.state_machine = SessionStateMachine()
        self.context_manager = ContextManager()
        self.router_service = RouterService()
        self.snapshot_generator = SnapshotGenerator()
    
    async def create_session(
        self,
        customer_id: str,
        channel: str,
        language: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
        session_id: Optional[str] = None
    ) -> Session:
        """创建新会话"""
        # 生成会话ID(如果未提供)
        if not session_id:
            session_id = generate_session_id()
        
        # 创建会话
        session = await self.session_repo.create_session(
            session_id=session_id,
            customer_id=customer_id,
            channel=channel,
            language=language,
            metadata=metadata
        )
        
        logger.info(
            "Session created",
            session_id=session_id,
            customer_id=customer_id,
            channel=channel
        )
        
        return session
    
    async def get_session(self, session_id: str) -> Session:
        """获取会话详情"""
        return await self.session_repo.get_session(session_id)
    
    async def update_session_status(
        self,
        session_id: str,
        new_status: SessionStatus,
        reason: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
        changed_by: Optional[str] = None
    ) -> Session:
        """更新会话状态"""
        # 获取当前会话
        session = await self.session_repo.get_session(session_id)
        
        # 执行状态转换
        await self.state_machine.transition(
            session_id=session_id,
            from_status=session.status,
            to_status=new_status,
            reason=reason,
            metadata=metadata,
            changed_by=changed_by
        )
        
        # 如果转换到 ESCALATING 或 RESOLVED,生成快照
        if new_status in [SessionStatus.ESCALATING, SessionStatus.RESOLVED]:
            await self.snapshot_generator.generate_snapshot(
                session_id=session_id,
                created_by=changed_by
            )
        
        # 返回更新后的会话
        return await self.session_repo.get_session(session_id)
    
    async def add_message(
        self,
        session_id: str,
        sender_type: SenderType,
        text: Optional[str] = None,
        payload_type: PayloadType = PayloadType.TEXT,
        attachments: Optional[Dict[str, Any]] = None,
        nlu_result: Optional[Dict[str, Any]] = None,
        message_id: Optional[str] = None
    ) -> Message:
        """添加消息到会话"""
        # 添加消息到上下文
        message = await self.context_manager.add_message_to_context(
            session_id=session_id,
            sender_type=sender_type,
            text=text,
            payload_type=payload_type,
            attachments=attachments,
            nlu_result=nlu_result,
            message_id=message_id
        )
        
        # 如果是第一条消息,自动转换状态为 PROCESSING
        session = await self.session_repo.get_session(session_id)
        if session.status == SessionStatus.NEW:
            await self.update_session_status(
                session_id=session_id,
                new_status=SessionStatus.PROCESSING,
                reason="收到第一条消息"
            )
        
        return message
    
    async def get_context(
        self,
        session_id: str,
        limit: Optional[int] = None,
        include_summary: bool = True,
        include_user_profile: bool = False
    ) -> ConversationContext:
        """获取会话上下文"""
        return await self.context_manager.get_context(
            session_id=session_id,
            limit=limit,
            include_summary=include_summary,
            include_user_profile=include_user_profile
        )
    
    async def route_session(
        self,
        session_id: str,
        nlu_result: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """执行路由决策"""
        # 获取会话
        session = await self.session_repo.get_session(session_id)
        
        # 执行路由决策
        route_result = await self.router_service.route(
            session=session,
            nlu_result=nlu_result
        )
        
        # 更新会话路由信息
        await self.update_route(
            session_id=session_id,
            route_queue=route_result["route_queue"],
            priority=route_result["priority"]
        )
        
        return route_result
    
    async def update_route(
        self,
        session_id: str,
        route_queue: str,
        priority: str
    ):
        """更新会话路由信息"""
        # 注意: 这里需要在 SessionRepository 中添加更新路由的方法
        # 暂时通过更新元数据实现
        session = await self.session_repo.get_session(session_id)
        
        # 更新元数据
        metadata = session.metadata or {}
        metadata["route_queue"] = route_queue
        metadata["priority"] = priority
        
        logger.info(
            "Route updated",
            session_id=session_id,
            route_queue=route_queue,
            priority=priority
        )
    
    async def generate_snapshot(
        self,
        session_id: str,
        format: str = "json",
        include_messages: bool = True,
        include_nlu_history: bool = True,
        created_by: Optional[str] = None
    ) -> SessionSnapshot:
        """生成会话快照"""
        return await self.snapshot_generator.generate_snapshot(
            session_id=session_id,
            format=format,
            include_messages=include_messages,
            include_nlu_history=include_nlu_history,
            created_by=created_by
        )
    
    async def close_session(
        self,
        session_id: str,
        reason: Optional[str] = None,
        summary: Optional[str] = None,
        closed_by: Optional[str] = None
    ) -> Session:
        """关闭会话"""
        # 获取当前会话
        session = await self.session_repo.get_session(session_id)
        
        # 生成快照
        await self.snapshot_generator.generate_snapshot(
            session_id=session_id,
            created_by=closed_by
        )
        
        # 执行状态转换到 CLOSED
        await self.state_machine.transition(
            session_id=session_id,
            from_status=session.status,
            to_status=SessionStatus.CLOSED,
            reason=reason,
            metadata={"summary": summary} if summary else None,
            changed_by=closed_by
        )
        
        # 返回更新后的会话
        return await self.session_repo.get_session(session_id)
    
    async def get_active_sessions(
        self,
        customer_id: Optional[str] = None,
        limit: int = 100
    ) -> list[Session]:
        """获取活跃会话列表"""
        return await self.session_repo.get_active_sessions(
            customer_id=customer_id,
            limit=limit
        )
