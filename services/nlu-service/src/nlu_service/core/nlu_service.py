"""NLU 核心服务"""
from typing import Dict, Any, Optional
import uuid
import time
from nlu_service.adapters.model_adapter import DeepSeekModelAdapter
from nlu_service.chains.intent_chain import IntentChain
from nlu_service.chains.entity_chain import EntityChain
from nlu_service.chains.sentiment_chain import SentimentChain
from nlu_service.core.models import (
    NLUResult, IntentResult, IntentAlternative, 
    Entity, SentimentResult, Urgency, ConfidenceScores
)
from nlu_service.utils.text_processor import normalize_text
from nlu_service.core.config import get_settings
from common_utils.logging import configure_logging

logger = configure_logging()


class NLUService:
    """NLU 核心服务"""
    
    def __init__(self):
        self.model_adapter = DeepSeekModelAdapter()
        self.intent_chain = IntentChain(self.model_adapter)
        self.entity_chain = EntityChain(self.model_adapter)
        self.sentiment_chain = SentimentChain(self.model_adapter)
        
        # 初始化缓存管理器(如果启用)
        settings = get_settings()
        self.cache_enabled = settings.CACHE_ENABLED
        self.cache_manager = None  # 暂时不实现缓存,预留接口
    
    async def analyze(
        self,
        text: str,
        session_id: Optional[str] = None,
        channel: Optional[str] = None,
        language: Optional[str] = None,
        enable_cache: bool = True,
        **kwargs
    ) -> Dict[str, Any]:
        """执行 NLU 分析
        
        Args:
            text: 用户输入文本
            session_id: 会话 ID(可选)
            channel: 渠道标识(可选)
            language: 语言代码(可选)
            enable_cache: 是否启用缓存
            **kwargs: 其他参数
            
        Returns:
            NLU 分析结果字典
            
        Raises:
            Exception: 分析失败时抛出异常
        """
        request_id = str(uuid.uuid4())
        start_time = time.time()
        cache_hit = False
        
        try:
            # 文本预处理
            normalized_text = normalize_text(text)
            
            # 检查缓存(暂未实现)
            # if enable_cache and self.cache_manager:
            #     cached_result = await self.cache_manager.get(normalized_text, session_id)
            #     if cached_result:
            #         cache_hit = True
            #         return cached_result
            
            # 1. 意图识别
            intent_result = await self.intent_chain.run(normalized_text)
            
            # 2. 实体抽取
            entity_result = await self.entity_chain.run(
                normalized_text,
                intent_result.get("intent", "")
            )
            
            # 3. 情绪分析
            sentiment_result = await self.sentiment_chain.run(
                normalized_text,
                intent_result.get("intent", ""),
                entity_result.get("entities", [])
            )
            
            # 4. 计算置信度
            confidence = self._calculate_confidence(
                intent_result,
                entity_result,
                sentiment_result
            )
            
            # 5. 构建结果
            result = self._build_result(
                intent_result,
                entity_result,
                sentiment_result,
                confidence
            )
            
            processing_time = (time.time() - start_time) * 1000
            
            response_data = {
                "request_id": request_id,
                "result": result,
                "metadata": {
                    "processing_time_ms": processing_time,
                    "cache_hit": cache_hit,
                    "model_version": "deepseek-v1.0"
                }
            }
            
            # 更新缓存(暂未实现)
            # if enable_cache and self.cache_manager and not cache_hit:
            #     await self.cache_manager.set(normalized_text, response_data, session_id)
            
            logger.info(
                "NLU analysis completed",
                request_id=request_id,
                processing_time_ms=processing_time,
                intent=result["intent"]["label"],
                confidence=confidence["overall"],
                cache_hit=cache_hit
            )
            
            return response_data
        
        except Exception as e:
            logger.error(
                "NLU analysis failed",
                request_id=request_id,
                error=str(e),
                exc_info=True
            )
            raise
    
    def _calculate_confidence(
        self,
        intent_result: dict,
        entity_result: dict,
        sentiment_result: dict
    ) -> Dict[str, float]:
        """计算置信度
        
        Args:
            intent_result: 意图识别结果
            entity_result: 实体抽取结果
            sentiment_result: 情绪分析结果
            
        Returns:
            置信度分数字典
        """
        intent_conf = intent_result.get("confidence", 0.0)
        
        # 实体置信度:取平均值
        entities = entity_result.get("entities", [])
        if entities:
            entity_conf = sum(e.get("confidence", 0.0) for e in entities) / len(entities)
        else:
            entity_conf = 1.0  # 如果没有实体,不影响整体置信度
        
        sentiment_conf = sentiment_result.get("sentiment", {}).get("score", 0.0)
        
        # 整体置信度:加权平均
        overall = (intent_conf * 0.5 + entity_conf * 0.3 + sentiment_conf * 0.2)
        
        return {
            "overall": overall,
            "intent": intent_conf,
            "entities": entity_conf,
            "sentiment": sentiment_conf
        }
    
    def _build_result(
        self,
        intent_result: dict,
        entity_result: dict,
        sentiment_result: dict,
        confidence: dict
    ) -> Dict[str, Any]:
        """构建 NLU 结果
        
        Args:
            intent_result: 意图识别结果
            entity_result: 实体抽取结果
            sentiment_result: 情绪分析结果
            confidence: 置信度分数
            
        Returns:
            NLU 结果字典
        """
        # 构建意图结果
        intent = IntentResult(
            label=intent_result.get("intent", "OTHER"),
            confidence=intent_result.get("confidence", 0.0),
            alternatives=[
                IntentAlternative(
                    label=alt.get("intent", ""),
                    confidence=alt.get("confidence", 0.0)
                )
                for alt in intent_result.get("alternatives", [])
            ]
        )
        
        # 构建实体列表
        entities = [
            Entity(**entity) for entity in entity_result.get("entities", [])
        ]
        
        # 构建情绪结果
        sentiment_data = sentiment_result.get("sentiment", {})
        urgency_data = sentiment_data.get("urgency", {})
        sentiment = SentimentResult(
            label=sentiment_data.get("label", "NEUTRAL"),
            score=sentiment_data.get("score", 0.0),
            urgency=Urgency(
                level=urgency_data.get("level", "LOW"),
                score=urgency_data.get("score", 0.0)
            ),
            keywords=sentiment_data.get("keywords", [])
        )
        
        # 构建置信度
        confidence_scores = ConfidenceScores(**confidence)
        
        return NLUResult(
            intent=intent,
            entities=entities,
            sentiment=sentiment,
            confidence=confidence_scores
        ).model_dump()
    
    async def close(self):
        """关闭服务,释放资源"""
        if self.model_adapter:
            await self.model_adapter.close()
