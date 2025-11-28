"""数据验证工具"""
from typing import List, Dict, Any


def validate_intent_result(result: Dict[str, Any]) -> bool:
    """验证意图识别结果
    
    Args:
        result: 意图识别结果字典
        
    Returns:
        True 如果验证通过,否则 False
    """
    required_fields = ["intent", "confidence"]
    return all(field in result for field in required_fields)


def validate_entity_result(result: Dict[str, Any]) -> bool:
    """验证实体抽取结果
    
    Args:
        result: 实体抽取结果字典
        
    Returns:
        True 如果验证通过,否则 False
    """
    if "entities" not in result:
        return False
    entities = result["entities"]
    if not isinstance(entities, list):
        return False
    required_fields = ["type", "value", "text", "start", "end", "confidence"]
    return all(
        all(field in entity for field in required_fields)
        for entity in entities
    )


def validate_sentiment_result(result: Dict[str, Any]) -> bool:
    """验证情绪分析结果
    
    Args:
        result: 情绪分析结果字典
        
    Returns:
        True 如果验证通过,否则 False
    """
    if "sentiment" not in result:
        return False
    sentiment = result["sentiment"]
    required_fields = ["label", "score", "urgency"]
    if not all(field in sentiment for field in required_fields):
        return False
    urgency = sentiment["urgency"]
    return "level" in urgency and "score" in urgency
