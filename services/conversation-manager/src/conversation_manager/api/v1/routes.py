"""API 路由定义"""

from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
import structlog

from conversation_manager.api.v1.schemas import (
    CreateSessionRequest,
    AddMessageRequest,
    UpdateSessionStatusRequest,
    CloseSessionRequest,
    GenerateSnapshotRequest,
    RouteDecisionRequest,
    SessionResponse,
    MessageResponse,
    ContextResponse,
    SnapshotResponse,
    RouteDecisionResponse,
)
from conversation_manager.core.session_manager import SessionManager
from conversation_manager.core.exceptions import (
    SessionNotFoundException,
    InvalidStateTransitionError,
)

logger = structlog.get_logger()

router = APIRouter(prefix="/api/v1", tags=["conversations"])

# 依赖注入
def get_session_manager() -> SessionManager:
    """获取会话管理器实例"""
    return SessionManager()


@router.post("/conversations", response_model=SessionResponse, status_code=status.HTTP_201_CREATED)
async def create_session(
    request: CreateSessionRequest,
    session_manager: SessionManager = Depends(get_session_manager)
):
    """创建新会话"""
    try:
        # 创建会话
        session = await session_manager.create_session(
            customer_id=request.customer_id,
            channel=request.channel,
            language=request.language,
            metadata=request.metadata
        )
        
        # 如果有初始消息,添加到会话
        if request.initial_message:
            await session_manager.add_message(
                session_id=session.session_id,
                sender_type=request.initial_message.get("sender_type", "user"),
                text=request.initial_message.get("text"),
                payload_type=request.initial_message.get("payload_type", "text"),
                nlu_result=request.initial_message.get("nlu_result")
            )
        
        return SessionResponse(**session.model_dump())
        
    except Exception as e:
        logger.error("Failed to create session", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create session: {str(e)}"
        )


@router.get("/conversations/{session_id}", response_model=SessionResponse)
async def get_session(
    session_id: str,
    session_manager: SessionManager = Depends(get_session_manager)
):
    """获取会话详情"""
    try:
        session = await session_manager.get_session(session_id)
        return SessionResponse(**session.model_dump())
        
    except SessionNotFoundException:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Session {session_id} not found"
        )
    except Exception as e:
        logger.error("Failed to get session", session_id=session_id, error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get session: {str(e)}"
        )


@router.patch("/conversations/{session_id}/status", response_model=SessionResponse)
async def update_session_status(
    session_id: str,
    request: UpdateSessionStatusRequest,
    session_manager: SessionManager = Depends(get_session_manager)
):
    """更新会话状态"""
    try:
        session = await session_manager.update_session_status(
            session_id=session_id,
            new_status=request.status,
            reason=request.reason,
            metadata=request.metadata
        )
        
        return SessionResponse(**session.model_dump())
        
    except SessionNotFoundException:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Session {session_id} not found"
        )
    except InvalidStateTransitionError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error("Failed to update session status", session_id=session_id, error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update session status: {str(e)}"
        )


@router.get("/conversations/{session_id}/context", response_model=ContextResponse)
async def get_context(
    session_id: str,
    limit: int = Query(default=20, ge=1, le=100, description="消息数量限制"),
    include_summary: bool = Query(default=True, description="是否包含摘要"),
    include_user_profile: bool = Query(default=False, description="是否包含用户档案"),
    session_manager: SessionManager = Depends(get_session_manager)
):
    """获取会话上下文"""
    try:
        context = await session_manager.get_context(
            session_id=session_id,
            limit=limit,
            include_summary=include_summary,
            include_user_profile=include_user_profile
        )
        
        # 转换消息格式
        messages = [MessageResponse(**msg.model_dump()) for msg in context.messages]
        
        return ContextResponse(
            session_id=context.session_id,
            messages=messages,
            summary=context.summary,
            user_profile=context.user_profile
        )
        
    except SessionNotFoundException:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Session {session_id} not found"
        )
    except Exception as e:
        logger.error("Failed to get context", session_id=session_id, error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get context: {str(e)}"
        )


@router.post("/conversations/{session_id}/messages", response_model=MessageResponse, status_code=status.HTTP_201_CREATED)
async def add_message(
    session_id: str,
    request: AddMessageRequest,
    session_manager: SessionManager = Depends(get_session_manager)
):
    """添加消息到会话"""
    try:
        message = await session_manager.add_message(
            session_id=session_id,
            sender_type=request.sender_type,
            text=request.text,
            payload_type=request.payload_type,
            attachments=request.attachments,
            nlu_result=request.nlu_result
        )
        
        return MessageResponse(**message.model_dump())
        
    except SessionNotFoundException:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Session {session_id} not found"
        )
    except Exception as e:
        logger.error("Failed to add message", session_id=session_id, error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to add message: {str(e)}"
        )


@router.post("/conversations/{session_id}/route", response_model=RouteDecisionResponse)
async def route_session(
    session_id: str,
    request: RouteDecisionRequest,
    session_manager: SessionManager = Depends(get_session_manager)
):
    """执行路由决策"""
    try:
        route_result = await session_manager.route_session(
            session_id=session_id,
            nlu_result=request.nlu_result
        )
        
        return RouteDecisionResponse(**route_result)
        
    except SessionNotFoundException:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Session {session_id} not found"
        )
    except Exception as e:
        logger.error("Failed to route session", session_id=session_id, error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to route session: {str(e)}"
        )


@router.post("/conversations/{session_id}/snapshot", response_model=SnapshotResponse)
async def generate_snapshot(
    session_id: str,
    request: GenerateSnapshotRequest,
    session_manager: SessionManager = Depends(get_session_manager)
):
    """生成会话快照"""
    try:
        snapshot = await session_manager.generate_snapshot(
            session_id=session_id,
            format=request.format,
            include_messages=request.include_messages,
            include_nlu_history=request.include_nlu_history
        )
        
        return SnapshotResponse(
            session_id=snapshot.session_id,
            snapshot=snapshot.snapshot_data,
            generated_at=snapshot.created_at
        )
        
    except SessionNotFoundException:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Session {session_id} not found"
        )
    except Exception as e:
        logger.error("Failed to generate snapshot", session_id=session_id, error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate snapshot: {str(e)}"
        )


@router.post("/conversations/{session_id}/close", response_model=SessionResponse)
async def close_session(
    session_id: str,
    request: CloseSessionRequest,
    session_manager: SessionManager = Depends(get_session_manager)
):
    """关闭会话"""
    try:
        session = await session_manager.close_session(
            session_id=session_id,
            reason=request.reason,
            summary=request.summary
        )
        
        return SessionResponse(**session.model_dump())
        
    except SessionNotFoundException:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Session {session_id} not found"
        )
    except InvalidStateTransitionError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error("Failed to close session", session_id=session_id, error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to close session: {str(e)}"
        )


@router.get("/health")
async def health_check():
    """健康检查"""
    return {"status": "healthy", "service": "conversation-manager"}
