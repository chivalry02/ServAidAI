"""数据模型单元测试"""

import pytest
from datetime import datetime
from conversation_manager.core.models import (
    SessionStatus,
    SenderType,
    PayloadType,
    Message,
    Session,
)


def test_session_model():
    """测试会话模型"""
    now = datetime.utcnow()
    session = Session(
        session_id="sess_test123",
        customer_id="cus_123",
        channel="web_chat",
        status=SessionStatus.NEW,
        language="zh-CN",
        priority="medium",
        created_at=now,
        last_active_at=now
    )
    
    assert session.session_id == "sess_test123"
    assert session.customer_id == "cus_123"
    assert session.status == SessionStatus.NEW
    assert session.language == "zh-CN"


def test_message_model():
    """测试消息模型"""
    now = datetime.utcnow()
    message = Message(
        message_id="msg_test123",
        session_id="sess_test123",
        sender_type=SenderType.USER,
        payload_type=PayloadType.TEXT,
        text="测试消息",
        timestamp=now
    )
    
    assert message.message_id == "msg_test123"
    assert message.sender_type == SenderType.USER
    assert message.text == "测试消息"


def test_session_status_enum():
    """测试会话状态枚举"""
    assert SessionStatus.NEW.value == "NEW"
    assert SessionStatus.PROCESSING.value == "PROCESSING"
    assert SessionStatus.RESOLVED.value == "RESOLVED"
    assert SessionStatus.ESCALATING.value == "ESCALATING"
    assert SessionStatus.CLOSED.value == "CLOSED"
