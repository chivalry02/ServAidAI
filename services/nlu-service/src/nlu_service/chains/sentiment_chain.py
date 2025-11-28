"""情绪分析链"""
from langchain.chains import LLMChain
from langchain.prompts import PromptTemplate
from nlu_service.adapters.langchain_adapter import DeepSeekLLM
from nlu_service.adapters.model_adapter import DeepSeekModelAdapter
from nlu_service.chains.prompts import SENTIMENT_PROMPT_TEMPLATE
import json
import re
from typing import List
from common_utils.logging import configure_logging

logger = configure_logging()


class SentimentChain:
    """情绪分析链"""
    
    def __init__(self, model_adapter: DeepSeekModelAdapter):
        self.model_adapter = model_adapter
        self.llm = DeepSeekLLM(model_adapter=model_adapter)
        self.prompt = PromptTemplate(
            input_variables=["user_input", "intent", "entities"],
            template=SENTIMENT_PROMPT_TEMPLATE
        )
        self.chain = LLMChain(
            llm=self.llm,
            prompt=self.prompt,
            output_key="sentiment_result"
        )
    
    async def run(self, user_input: str, intent: str, entities: List[dict]) -> dict:
        """执行情绪分析
        
        Args:
            user_input: 用户输入文本
            intent: 意图标签
            entities: 实体列表
            
        Returns:
            情绪分析结果字典
            
        Raises:
            Exception: 执行失败时抛出异常
        """
        try:
            # 将实体列表转换为字符串
            entities_str = json.dumps(entities, ensure_ascii=False)
            
            result = await self.chain.arun(
                user_input=user_input,
                intent=intent,
                entities=entities_str
            )
            parsed_result = self._parse_json(result)
            return parsed_result
        except Exception as e:
            logger.error(
                "Sentiment chain error",
                error=str(e),
                user_input=user_input[:100],
                intent=intent
            )
            raise
    
    def _parse_json(self, text: str) -> dict:
        """解析 JSON 结果(处理可能的格式问题)
        
        Args:
            text: 模型输出文本
            
        Returns:
            解析后的字典
            
        Raises:
            ValueError: JSON 解析失败
        """
        try:
            # 尝试直接解析
            return json.loads(text)
        except json.JSONDecodeError:
            # 尝试提取 JSON 部分
            json_match = re.search(r'\{.*\}', text, re.DOTALL)
            if json_match:
                return json.loads(json_match.group())
            raise ValueError(f"Failed to parse JSON from: {text[:200]}")
