"""NLU 服务核心数据模型"""
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from enum import Enum


class Language(str, Enum):
    """支持的语言"""
    ZH_CN = "zh-CN"
    ZH_TW = "zh-TW"
    EN_US = "en-US"
    JA_JP = "ja-JP"


class NLURequest(BaseModel):
    """NLU 请求模型"""
    text: str = Field(
        ...,
        description="用户输入文本",
        min_length=1,
        max_length=5000,
        examples=["我的订单 #12345 无法支付"]
    )
    session_id: Optional[str] = Field(
        None,
        description="会话 ID",
        examples=["session-123"]
    )
    channel: Optional[str] = Field(
        None,
        description="渠道标识",
        examples=["web_chat", "email", "slack"]
    )
    language: Optional[Language] = Field(
        Language.ZH_CN,
        description="语言代码"
    )
    options: Optional[Dict[str, Any]] = Field(
        default_factory=dict,
        description="可选参数",
        examples=[{"enable_cache": True, "timeout": 5000}]
    )

    model_config = {
        "json_schema_extra": {
            "example": {
                "text": "我的订单 #12345 无法支付,错误码 ERR_401",
                "session_id": "session-123",
                "channel": "web_chat",
                "language": "zh-CN",
                "options": {
                    "enable_cache": True,
                    "timeout": 5000
                }
            }
        }
    }


class BatchNLURequest(BaseModel):
    """批量 NLU 请求模型"""
    requests: List[NLURequest] = Field(
        ...,
        description="请求列表",
        min_length=1,
        max_length=100
    )
    options: Optional[Dict[str, Any]] = Field(
        default_factory=dict,
        description="批量请求的全局选项"
    )


class IntentAlternative(BaseModel):
    """意图备选项"""
    label: str = Field(..., description="意图标签")
    confidence: float = Field(
        ...,
        ge=0.0,
        le=1.0,
        description="置信度分数"
    )


class IntentResult(BaseModel):
    """意图识别结果"""
    label: str = Field(..., description="主意图标签")
    confidence: float = Field(
        ...,
        ge=0.0,
        le=1.0,
        description="主意图置信度"
    )
    alternatives: List[IntentAlternative] = Field(
        default_factory=list,
        description="备选意图列表"
    )


class Entity(BaseModel):
    """实体"""
    type: str = Field(..., description="实体类型")
    value: str = Field(..., description="实体值")
    text: str = Field(..., description="原始文本")
    start: int = Field(..., ge=0, description="起始位置")
    end: int = Field(..., ge=0, description="结束位置")
    confidence: float = Field(
        ...,
        ge=0.0,
        le=1.0,
        description="实体置信度"
    )


class Urgency(BaseModel):
    """紧急程度"""
    level: str = Field(
        ...,
        description="紧急程度等级",
        examples=["LOW", "MEDIUM", "HIGH", "CRITICAL"]
    )
    score: float = Field(
        ...,
        ge=0.0,
        le=10.0,
        description="紧急程度分数"
    )


class SentimentResult(BaseModel):
    """情绪分析结果"""
    label: str = Field(
        ...,
        description="情绪标签",
        examples=["POSITIVE", "NEUTRAL", "NEGATIVE", "ANGRY", "FRUSTRATED", "URGENT"]
    )
    score: float = Field(
        ...,
        ge=0.0,
        le=1.0,
        description="情绪强度"
    )
    urgency: Urgency = Field(..., description="紧急程度")
    keywords: List[str] = Field(
        default_factory=list,
        description="触发情绪的关键词"
    )


class ConfidenceScores(BaseModel):
    """置信度分数"""
    overall: float = Field(
        ...,
        ge=0.0,
        le=1.0,
        description="整体置信度"
    )
    intent: float = Field(
        ...,
        ge=0.0,
        le=1.0,
        description="意图置信度"
    )
    entities: float = Field(
        ...,
        ge=0.0,
        le=1.0,
        description="实体置信度"
    )
    sentiment: float = Field(
        ...,
        ge=0.0,
        le=1.0,
        description="情绪置信度"
    )


class NLUResult(BaseModel):
    """NLU 结果"""
    intent: IntentResult = Field(..., description="意图识别结果")
    entities: List[Entity] = Field(
        default_factory=list,
        description="实体列表"
    )
    sentiment: SentimentResult = Field(..., description="情绪分析结果")
    confidence: ConfidenceScores = Field(..., description="置信度分数")


class NLUResponse(BaseModel):
    """NLU 响应"""
    request_id: str = Field(..., description="请求 ID")
    result: NLUResult = Field(..., description="NLU 结果")
    metadata: Dict[str, Any] = Field(
        default_factory=dict,
        description="元数据",
        examples=[{
            "processing_time_ms": 245,
            "cache_hit": False,
            "model_version": "deepseek-v1.0"
        }]
    )


class BatchNLUResponse(BaseModel):
    """批量 NLU 响应"""
    results: List[NLUResponse] = Field(..., description="结果列表")
    summary: Dict[str, Any] = Field(
        ...,
        description="汇总信息",
        examples=[{
            "total": 2,
            "success": 2,
            "failed": 0,
            "processing_time_ms": 450
        }]
    )


class ErrorCode(str, Enum):
    """错误代码枚举"""
    INVALID_REQUEST = "INVALID_REQUEST"
    MODEL_TIMEOUT = "MODEL_TIMEOUT"
    MODEL_SERVICE_ERROR = "MODEL_SERVICE_ERROR"
    INTERNAL_ERROR = "INTERNAL_ERROR"
    CACHE_ERROR = "CACHE_ERROR"
    VALIDATION_ERROR = "VALIDATION_ERROR"


class ErrorDetail(BaseModel):
    """错误详情"""
    code: str = Field(..., description="错误代码")
    message: str = Field(..., description="错误消息")
    details: Dict[str, Any] = Field(
        default_factory=dict,
        description="错误详情"
    )


class ErrorResponse(BaseModel):
    """错误响应"""
    error: ErrorDetail = Field(..., description="错误信息")
