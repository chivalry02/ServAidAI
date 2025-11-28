"""上下文管理器实现"""

from typing import Optional, List, Dict, Any
from datetime import datetime
import structlog
from conversation_manager.core.models import (
    Message,
    ConversationContext,
    SenderType,
    PayloadType
)
from conversation_manager.core.config import get_settings
from conversation_manager.db.repositories.message_repo import MessageRepository
from conversation_manager.db.repositories.summary_repo import SummaryRepository
from conversation_manager.db.repositories.session_repo import SessionRepository
from conversation_manager.utils.id_generator import generate_message_id

logger = structlog.get_logger()


class ContextManager:
    """上下文管理器"""
    
    def __init__(self):
        self.settings = get_settings()
        self.message_repo = MessageRepository()
        self.summary_repo = SummaryRepository()
        self.session_repo = SessionRepository()
    
    async def add_message_to_context(
        self,
        session_id: str,
        sender_type: SenderType,
        text: Optional[str] = None,
        payload_type: PayloadType = PayloadType.TEXT,
        attachments: Optional[Dict[str, Any]] = None,
        nlu_result: Optional[Dict[str, Any]] = None,
        message_id: Optional[str] = None
    ) -> Message:
        """添加消息到上下文"""
        # 生成消息ID(如果未提供)
        if not message_id:
            message_id = generate_message_id()
        
        # 添加消息到数据库
        message = await self.message_repo.add_message(
            message_id=message_id,
            session_id=session_id,
            sender_type=sender_type.value,
            payload_type=payload_type.value,
            text=text,
            attachments=attachments,
            nlu_result=nlu_result
        )
        
        # 更新会话最后活动时间
        await self.session_repo.update_last_active(session_id)
        
        # 检查是否需要生成摘要
        message_count = await self.message_repo.count_messages(session_id)
        if message_count >= self.settings.SUMMARY_THRESHOLD:
            # 触发摘要生成(异步)
            await self._trigger_summary_generation(session_id)
        
        logger.info(
            "Message added to context",
            session_id=session_id,
            message_id=message_id,
            sender_type=sender_type.value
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
        # 获取限制数量
        if limit is None:
            limit = self.settings.MAX_CONTEXT_MESSAGES
        
        # 获取最近的消息
        messages = await self.message_repo.get_recent_messages(
            session_id=session_id,
            limit=limit
        )
        
        # 获取摘要(如果需要)
        summary = None
        if include_summary:
            summaries = await self.summary_repo.get_summaries(session_id)
            if summaries:
                summary = self._combine_summaries(summaries)
        
        # 获取用户档案(如果需要)
        user_profile = None
        if include_user_profile:
            session = await self.session_repo.get_session(session_id)
            user_profile = await self._load_user_profile(session.customer_id)
        
        context = ConversationContext(
            session_id=session_id,
            messages=messages,
            summary=summary,
            user_profile=user_profile
        )
        
        logger.info(
            "Context retrieved",
            session_id=session_id,
            message_count=len(messages),
            has_summary=summary is not None
        )
        
        return context
    
    async def _trigger_summary_generation(self, session_id: str):
        """触发摘要生成"""
        logger.info("Triggering summary generation", session_id=session_id)
        
        # 注意: 实际的摘要生成将在 LangChain 集成后实现
        # 这里只是记录触发事件
        # 在实际实现中,这里应该调用摘要生成服务
        
        pass
    
    def _combine_summaries(self, summaries: List) -> str:
        """合并多个摘要"""
        if not summaries:
            return ""
        
        # 按创建时间排序
        sorted_summaries = sorted(summaries, key=lambda x: x.created_at)
        
        # 合并摘要文本
        combined = " ".join([s.summary_text for s in sorted_summaries])
        
        return combined
    
    async def _load_user_profile(self, customer_id: str) -> Dict[str, Any]:
        """加载用户档案"""
        # 注意: 这里需要从用户服务或数据库加载用户档案
        # 暂时返回基本信息
        
        logger.info("Loading user profile", customer_id=customer_id)
        
        # 获取用户的活跃会话
        sessions = await self.session_repo.get_active_sessions(
            customer_id=customer_id,
            limit=5
        )
        
        profile = {
            "customer_id": customer_id,
            "active_sessions": len(sessions),
            "language": sessions[0].language if sessions else None
        }
        
        return profile
    
    async def get_message_count(self, session_id: str) -> int:
        """获取会话消息数量"""
        return await self.message_repo.count_messages(session_id)
    
    async def clear_old_messages(
        self,
        session_id: str,
        keep_count: Optional[int] = None
    ):
        """清理旧消息(保留最近N条)"""
        if keep_count is None:
            keep_count = self.settings.MAX_CONTEXT_MESSAGES
        
        # 获取所有消息
        all_messages = await self.message_repo.get_messages(session_id)
        
        # 如果消息数量超过限制,删除旧消息
        if len(all_messages) > keep_count:
            # 按时间排序,保留最近的
            sorted_messages = sorted(
                all_messages,
                key=lambda x: x.timestamp,
                reverse=True
            )
            
            # 获取要删除的消息ID
            messages_to_delete = sorted_messages[keep_count:]
            
            logger.info(
                "Clearing old messages",
                session_id=session_id,
                total_messages=len(all_messages),
                keeping=keep_count,
                deleting=len(messages_to_delete)
            )
            
            # 注意: 实际删除操作需要在 MessageRepository 中实现
            # 这里只是记录日志
