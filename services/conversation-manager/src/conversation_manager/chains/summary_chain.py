"""LangChain 摘要生成链"""

from typing import List, Optional
import structlog
from langchain.memory import ConversationSummaryBufferMemory
from langchain_core.messages import HumanMessage, AIMessage
from langchain_openai import ChatOpenAI
from conversation_manager.core.config import get_settings
from conversation_manager.core.models import Message, SenderType
from conversation_manager.chains.prompts import CONTEXT_SUMMARY_PROMPT, SNAPSHOT_SUMMARY_PROMPT

logger = structlog.get_logger()


class SummaryChain:
    """摘要生成链"""
    
    def __init__(self):
        self.settings = get_settings()
        self.llm = self._create_llm()
    
    def _create_llm(self) -> ChatOpenAI:
        """创建 LLM 实例"""
        return ChatOpenAI(
            base_url=self.settings.DEEPSEEK_API_BASE,
            api_key=self.settings.DEEPSEEK_API_KEY,
            model=self.settings.DEEPSEEK_MODEL,
            temperature=self.settings.DEEPSEEK_TEMPERATURE
        )
    
    def create_memory(self) -> ConversationSummaryBufferMemory:
        """创建对话摘要缓冲记忆"""
        memory = ConversationSummaryBufferMemory(
            llm=self.llm,
            max_token_limit=2000,
            return_messages=True
        )
        return memory
    
    async def generate_context_summary(
        self,
        messages: List[Message]
    ) -> str:
        """生成上下文摘要"""
        try:
            # 将消息转换为文本格式
            messages_text = self._format_messages_for_summary(messages)
            
            # 使用 LLM 生成摘要
            prompt = CONTEXT_SUMMARY_PROMPT.format(messages=messages_text)
            response = await self.llm.ainvoke(prompt)
            
            summary = response.content.strip()
            
            logger.info(
                "Context summary generated",
                message_count=len(messages),
                summary_length=len(summary)
            )
            
            return summary
            
        except Exception as e:
            logger.error("Failed to generate context summary", error=str(e))
            # 返回简单的摘要
            return self._generate_simple_summary(messages)
    
    async def generate_snapshot_summary(
        self,
        session_info: dict,
        messages: List[Message],
        intents: List[str]
    ) -> str:
        """生成会话快照摘要"""
        try:
            # 格式化输入
            session_info_text = self._format_session_info(session_info)
            messages_text = self._format_messages_for_summary(messages)
            intents_text = ", ".join(intents) if intents else "无"
            
            # 使用 LLM 生成摘要
            prompt = SNAPSHOT_SUMMARY_PROMPT.format(
                session_info=session_info_text,
                messages=messages_text,
                intents=intents_text
            )
            response = await self.llm.ainvoke(prompt)
            
            summary = response.content.strip()
            
            logger.info("Snapshot summary generated", summary_length=len(summary))
            
            return summary
            
        except Exception as e:
            logger.error("Failed to generate snapshot summary", error=str(e))
            return self._generate_simple_summary(messages)
    
    def _format_messages_for_summary(self, messages: List[Message]) -> str:
        """格式化消息用于摘要生成"""
        formatted = []
        for i, msg in enumerate(messages, 1):
            sender = "用户" if msg.sender_type == SenderType.USER else "助手"
            text = msg.text or "(无文本内容)"
            formatted.append(f"{i}. {sender}: {text}")
        
        return "\n".join(formatted)
    
    def _format_session_info(self, session_info: dict) -> str:
        """格式化会话信息"""
        info_lines = []
        for key, value in session_info.items():
            info_lines.append(f"{key}: {value}")
        return "\n".join(info_lines)
    
    def _generate_simple_summary(self, messages: List[Message]) -> str:
        """生成简单摘要(当 LLM 不可用时)"""
        if not messages:
            return "无对话内容"
        
        # 统计用户和助手的消息数量
        user_messages = [m for m in messages if m.sender_type == SenderType.USER]
        assistant_messages = [m for m in messages if m.sender_type == SenderType.ASSISTANT]
        
        # 获取第一条用户消息
        first_user_msg = user_messages[0].text if user_messages else "无"
        
        summary = (
            f"对话包含 {len(user_messages)} 条用户消息和 "
            f"{len(assistant_messages)} 条助手回复。"
            f"首条消息: {first_user_msg[:50]}..."
        )
        
        return summary
    
    async def generate_summary_with_memory(
        self,
        messages: List[Message]
    ) -> str:
        """使用 ConversationSummaryBufferMemory 生成摘要"""
        try:
            memory = self.create_memory()
            
            # 将消息添加到 memory
            for msg in messages:
                if msg.sender_type == SenderType.USER:
                    memory.chat_memory.add_message(
                        HumanMessage(content=msg.text or "")
                    )
                elif msg.sender_type == SenderType.ASSISTANT:
                    memory.chat_memory.add_message(
                        AIMessage(content=msg.text or "")
                    )
            
            # 获取摘要
            summary = memory.predict_new_summary(
                memory.chat_memory.messages,
                ""
            )
            
            return summary
            
        except Exception as e:
            logger.error("Failed to generate summary with memory", error=str(e))
            return self._generate_simple_summary(messages)
