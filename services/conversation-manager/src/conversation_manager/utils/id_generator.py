```python
"""ID 生成器"""

import uuid
from datetime import datetime


def generate_session_id() -> str:
    """生成会话ID"""
    timestamp = datetime.utcnow().strftime("%Y%m%d%H%M%S")
    unique_id = uuid.uuid4().hex[:8]
    return f"sess_{timestamp}_{unique_id}"


def generate_message_id() -> str:
    """生成消息ID"""
    timestamp = datetime.utcnow().strftime("%Y%m%d%H%M%S")
    unique_id = uuid.uuid4().hex[:8]
    return f"msg_{timestamp}_{unique_id}"


def generate_summary_id() -> str:
    """生成摘要ID"""
    timestamp = datetime.utcnow().strftime("%Y%m%d%H%M%S")
    unique_id = uuid.uuid4().hex[:8]
    return f"sum_{timestamp}_{unique_id}"


def generate_snapshot_id() -> str:
    """生成快照ID"""
    timestamp = datetime.utcnow().strftime("%Y%m%d%H%M%S")
    unique_id = uuid.uuid4().hex[:8]
    return f"snap_{timestamp}_{unique_id}"


def generate_timestamp() -> datetime:
    """生成当前 UTC 时间戳"""
    return datetime.utcnow()
