from pydantic import BaseModel, ConfigDict
from datetime import datetime

class BaseSchema(BaseModel):
    """基础 Pydantic 模型"""
    model_config = ConfigDict(
        populate_by_name=True,
        from_attributes=True,
        arbitrary_types_allowed=True
    )

class TimestampMixin(BaseModel):
    """时间戳 Mixin"""
    created_at: datetime
    updated_at: datetime
