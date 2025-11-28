import pytest
from pydantic import ValidationError
from nlu_service.core.models import (
    NLURequest,
    NLUResponse,
    IntentResult,
    Entity,
    SentimentResult,
    Urgency,
    ConfidenceScores,
    Language
)

def test_nlu_request_validation():
    """测试 NLU 请求验证"""
    # 正常请求
    request = NLURequest(text="测试文本")
    assert request.text == "测试文本"
    assert request.language == Language.ZH_CN
    
    # 文本长度验证
    with pytest.raises(ValidationError):
        NLURequest(text="")  # 空文本
    
    with pytest.raises(ValidationError):
        NLURequest(text="a" * 5001)  # 超长文本
    
    # 可选字段
    request = NLURequest(
        text="测试",
        session_id="session-123",
        channel="web_chat",
        language=Language.EN_US
    )
    assert request.session_id == "session-123"
    assert request.channel == "web_chat"
    assert request.language == Language.EN_US

def test_intent_result():
    """测试意图结果模型"""
    intent = IntentResult(
        label="FAQ",
        confidence=0.95,
        alternatives=[
            {"label": "OTHER", "confidence": 0.05}
        ]
    )
    assert intent.label == "FAQ"
    assert intent.confidence == 0.95
    assert len(intent.alternatives) == 1
    
    # 置信度范围验证
    with pytest.raises(ValidationError):
        IntentResult(label="FAQ", confidence=1.5)  # 超出范围

def test_entity():
    """测试实体模型"""
    entity = Entity(
        type="ORDER_ID",
        value="12345",
        text="#12345",
        start=5,
        end=11,
        confidence=0.98
    )
    assert entity.type == "ORDER_ID"
    assert entity.value == "12345"
    assert entity.start == 5
    assert entity.end == 11

def test_sentiment_result():
    """测试情绪结果模型"""
    urgency = Urgency(level="HIGH", score=7.5)
    sentiment = SentimentResult(
        label="FRUSTRATED",
        score=0.78,
        urgency=urgency,
        keywords=["等了3天", "还没解决"]
    )
    assert sentiment.label == "FRUSTRATED"
    assert sentiment.score == 0.78
    assert sentiment.urgency.level == "HIGH"
    assert len(sentiment.keywords) == 2

def test_confidence_scores():
    """测试置信度分数模型"""
    confidence = ConfidenceScores(
        overall=0.88,
        intent=0.92,
        entities=0.85,
        sentiment=0.90
    )
    assert confidence.overall == 0.88
    assert confidence.intent == 0.92
    
    # 范围验证
    with pytest.raises(ValidationError):
        ConfidenceScores(
            overall=1.5,  # 超出范围
            intent=0.9,
            entities=0.8,
            sentiment=0.9
        )
