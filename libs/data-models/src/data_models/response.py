from pydantic import BaseModel, Field
from typing import Generic, TypeVar, Optional, Any, Dict

T = TypeVar("T")

class Response(BaseModel, Generic[T]):
    """统一 API 响应格式"""
    success: bool = Field(default=True, description="是否成功")
    data: Optional[T] = Field(default=None, description="响应数据")
    message: Optional[str] = Field(default=None, description="消息提示")
    meta: Optional[Dict[str, Any]] = Field(default=None, description="元数据")

class ErrorDetail(BaseModel):
    """错误详情"""
    code: str = Field(..., description="错误代码")
    message: str = Field(..., description="错误消息")
    details: Optional[Dict[str, Any]] = Field(default=None, description="详细信息")

class ErrorResponse(BaseModel):
    """错误响应格式"""
    success: bool = Field(default=False, description="是否成功")
    error: ErrorDetail = Field(..., description="错误信息")
