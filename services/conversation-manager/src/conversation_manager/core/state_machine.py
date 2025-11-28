"""会话状态机实现"""

from typing import Optional, Dict, Any
import structlog
from conversation_manager.core.models import SessionStatus
from conversation_manager.core.exceptions import InvalidStateTransitionError
from conversation_manager.db.repositories.state_history_repo import StateHistoryRepository
from conversation_manager.db.repositories.session_repo import SessionRepository

logger = structlog.get_logger()


class SessionStateMachine:
    """会话状态机"""
    
    # 状态转换规则
    TRANSITIONS = {
        SessionStatus.NEW: [SessionStatus.PROCESSING],
        SessionStatus.PROCESSING: [
            SessionStatus.RESOLVED,
            SessionStatus.ESCALATING,
            SessionStatus.CLOSED
        ],
        SessionStatus.ESCALATING: [
            SessionStatus.PROCESSING,
            SessionStatus.RESOLVED,
            SessionStatus.CLOSED
        ],
        SessionStatus.RESOLVED: [SessionStatus.CLOSED],
        SessionStatus.CLOSED: []
    }
    
    def __init__(self):
        self.state_history_repo = StateHistoryRepository()
        self.session_repo = SessionRepository()
    
    @classmethod
    def can_transition(
        cls,
        from_status: SessionStatus,
        to_status: SessionStatus
    ) -> bool:
        """检查状态转换是否允许"""
        allowed_transitions = cls.TRANSITIONS.get(from_status, [])
        return to_status in allowed_transitions
    
    async def transition(
        self,
        session_id: str,
        from_status: SessionStatus,
        to_status: SessionStatus,
        reason: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
        changed_by: Optional[str] = None
    ) -> bool:
        """执行状态转换"""
        # 验证转换是否允许
        if not self.can_transition(from_status, to_status):
            error_msg = f"Invalid transition: {from_status.value} -> {to_status.value}"
            logger.error(
                "Invalid state transition",
                session_id=session_id,
                from_status=from_status.value,
                to_status=to_status.value
            )
            raise InvalidStateTransitionError(error_msg)
        
        # 记录状态变更历史
        await self.state_history_repo.record_state_change(
            session_id=session_id,
            old_status=from_status,
            new_status=to_status,
            changed_by=changed_by,
            reason=reason,
            metadata=metadata
        )
        
        # 更新会话状态
        await self.session_repo.update_session_status(
            session_id=session_id,
            new_status=to_status,
            reason=reason
        )
        
        # 执行状态特定的动作
        await self._execute_state_actions(
            session_id=session_id,
            from_status=from_status,
            to_status=to_status,
            metadata=metadata
        )
        
        logger.info(
            "State transition completed",
            session_id=session_id,
            from_status=from_status.value,
            to_status=to_status.value,
            reason=reason
        )
        
        return True
    
    async def _execute_state_actions(
        self,
        session_id: str,
        from_status: SessionStatus,
        to_status: SessionStatus,
        metadata: Optional[Dict[str, Any]] = None
    ):
        """执行状态转换时的特定动作"""
        # 升级到人工时的动作
        if to_status == SessionStatus.ESCALATING:
            await self._on_escalating(session_id, metadata)
        
        # 解决问题时的动作
        elif to_status == SessionStatus.RESOLVED:
            await self._on_resolved(session_id, metadata)
        
        # 关闭会话时的动作
        elif to_status == SessionStatus.CLOSED:
            await self._on_closed(session_id, metadata)
    
    async def _on_escalating(
        self,
        session_id: str,
        metadata: Optional[Dict[str, Any]] = None
    ):
        """升级到人工时的动作"""
        logger.info("Executing escalation actions", session_id=session_id)
        
        # 这里可以添加升级时的特定动作,例如:
        # - 生成会话快照
        # - 发送通知给人工客服
        # - 更新路由队列
        
        # 注意: 为了避免循环依赖,快照生成将在上层调用
        pass
    
    async def _on_resolved(
        self,
        session_id: str,
        metadata: Optional[Dict[str, Any]] = None
    ):
        """解决问题时的动作"""
        logger.info("Executing resolution actions", session_id=session_id)
        
        # 这里可以添加解决时的特定动作,例如:
        # - 生成会话快照
        # - 发送满意度调查
        # - 更新统计数据
        
        pass
    
    async def _on_closed(
        self,
        session_id: str,
        metadata: Optional[Dict[str, Any]] = None
    ):
        """关闭会话时的动作"""
        logger.info("Executing close actions", session_id=session_id)
        
        # 这里可以添加关闭时的特定动作,例如:
        # - 归档会话数据
        # - 清理缓存
        # - 更新统计数据
        
        pass
    
    async def get_available_transitions(
        self,
        current_status: SessionStatus
    ) -> list[SessionStatus]:
        """获取当前状态可用的转换"""
        return self.TRANSITIONS.get(current_status, [])
