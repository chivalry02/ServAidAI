"""辅助函数"""
import uuid
from typing import Dict, Any, Optional
from datetime import datetime


def generate_request_id() -> str:
    """生成请求 ID
    
    Returns:
        UUID 格式的请求 ID
    """
    return str(uuid.uuid4())


def get_current_timestamp() -> str:
    """获取当前时间戳(ISO 格式)
    
    Returns:
        ISO 格式的时间戳字符串
    """
    return datetime.utcnow().isoformat() + "Z"


def safe_get(d: Dict[str, Any], *keys, default: Any = None) -> Any:
    """安全获取嵌套字典的值
    
    Args:
        d: 字典
        *keys: 键路径
        default: 默认值
        
    Returns:
        获取到的值或默认值
    """
    result = d
    for key in keys:
        if isinstance(result, dict):
            result = result.get(key)
            if result is None:
                return default
        else:
            return default
    return result if result is not None else default
