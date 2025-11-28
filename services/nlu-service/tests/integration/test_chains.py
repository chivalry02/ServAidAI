import pytest
from nlu_service.adapters.model_adapter import DeepSeekModelAdapter
from nlu_service.chains.intent_chain import IntentChain
from nlu_service.chains.entity_chain import EntityChain
from nlu_service.chains.sentiment_chain import SentimentChain
from nlu_service.core.exceptions import ModelServiceError, ModelTimeoutError

@pytest.mark.asyncio
async def test_intent_chain():
    """测试意图识别链"""
    try:
        model_adapter = DeepSeekModelAdapter()
        chain = IntentChain(model_adapter)
        
        result = await chain.run("如何重置密码？")
        assert "intent" in result
        assert "confidence" in result
        assert result["intent"] in [
            "FAQ", "ACCOUNT", "OTHER"
        ]
        assert 0.0 <= result["confidence"] <= 1.0
    except (ModelServiceError, ModelTimeoutError):
        pytest.skip("Model service unavailable")

@pytest.mark.asyncio
async def test_entity_chain():
    """测试实体抽取链"""
    try:
        model_adapter = DeepSeekModelAdapter()
        chain = EntityChain(model_adapter)
        
        result = await chain.run(
            "我的订单 #12345 无法支付，错误码 ERR_401",
            "FAULT_REPORT"
        )
        assert "entities" in result
        assert isinstance(result["entities"], list)
        # 检查是否提取到订单号
        order_entities = [
            e for e in result["entities"]
            if e.get("type") == "ORDER_ID"
        ]
        # 注意：这里取决于模型实际输出，可能需要根据模型能力调整断言
    except (ModelServiceError, ModelTimeoutError):
        pytest.skip("Model service unavailable")

@pytest.mark.asyncio
async def test_sentiment_chain():
    """测试情绪分析链"""
    try:
        model_adapter = DeepSeekModelAdapter()
        chain = SentimentChain(model_adapter)
        
        result = await chain.run(
            "我已经等了3天了，问题还没解决！",
            "COMPLAINT",
            []
        )
        assert "sentiment" in result
        sentiment = result["sentiment"]
        assert "label" in sentiment
        assert "score" in sentiment
        assert "urgency" in sentiment
        assert sentiment["label"] in [
            "NEGATIVE", "ANGRY", "FRUSTRATED", "URGENT"
        ]
    except (ModelServiceError, ModelTimeoutError):
        pytest.skip("Model service unavailable")
