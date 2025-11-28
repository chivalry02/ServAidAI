"""会话快照生成器"""

from typing import Dict, Any, List, Optional
from datetime import datetime
import structlog
from conversation_manager.core.models import Message, SessionSnapshot, SenderType
from conversation_manager.db.repositories.session_repo import SessionRepository
from conversation_manager.db.repositories.message_repo import MessageRepository
from conversation_manager.db.repositories.snapshot_repo import SnapshotRepository
from conversation_manager.chains.summary_chain import SummaryChain
from conversation_manager.utils.id_generator import generate_snapshot_id

logger = structlog.get_logger()


class SnapshotGenerator:
    """会话快照生成器"""
    
    def __init__(self):
        self.session_repo = SessionRepository()
        self.message_repo = MessageRepository()
        self.snapshot_repo = SnapshotRepository()
        self.summary_chain = SummaryChain()
    
    async def generate_snapshot(
        self,
        session_id: str,
        format: str = "json",
        include_messages: bool = True,
        include_nlu_history: bool = True,
        created_by: Optional[str] = None
    ) -> SessionSnapshot:
        """生成会话快照"""
        # 获取会话数据
        session = await self.session_repo.get_session(session_id)
        messages = await self.message_repo.get_messages(session_id)
        
        # 生成快照数据
        snapshot_data = {
            "session_id": session_id,
            "customer_id": session.customer_id,
            "channel": session.channel,
            "status": session.status.value,
            "created_at": session.created_at.isoformat(),
            "closed_at": session.closed_at.isoformat() if session.closed_at else None,
            "duration": self._calculate_duration(session),
            "message_count": len(messages)
        }
        
        # 添加关键消息
        if include_messages:
            snapshot_data["key_messages"] = self._extract_key_messages(messages)
        
        # 添加 NLU 历史
        if include_nlu_history:
            snapshot_data["intent_timeline"] = self._build_intent_timeline(messages)
            snapshot_data["sentiment_trend"] = self._analyze_sentiment_trend(messages)
        
        # 生成文本摘要
        snapshot_data["summary"] = await self._generate_text_summary(session, messages)
        
        # 格式化快照
        if format == "markdown":
            snapshot_data["markdown"] = self._format_as_markdown(snapshot_data)
        
        # 保存快照
        snapshot_id = generate_snapshot_id()
        snapshot = await self.snapshot_repo.save_snapshot(
            snapshot_id=snapshot_id,
            session_id=session_id,
            snapshot_data=snapshot_data,
            format=format,
            created_by=created_by
        )
        
        logger.info(
            "Snapshot generated",
            session_id=session_id,
            snapshot_id=snapshot_id,
            format=format
        )
        
        return snapshot
    
    def _calculate_duration(self, session) -> int:
        """计算会话持续时间(秒)"""
        if session.closed_at:
            duration = (session.closed_at - session.created_at).total_seconds()
        else:
            duration = (datetime.utcnow() - session.created_at).total_seconds()
        
        return int(duration)
    
    def _extract_key_messages(
        self,
        messages: List[Message],
        max_count: int = 10
    ) -> List[Dict[str, Any]]:
        """提取关键消息"""
        # 简单实现:提取用户消息和重要的助手回复
        key_messages = []
        
        for msg in messages:
            # 用户消息总是重要的
            if msg.sender_type == SenderType.USER:
                key_messages.append({
                    "message_id": msg.message_id,
                    "sender_type": msg.sender_type.value,
                    "text": msg.text,
                    "timestamp": msg.timestamp.isoformat(),
                    "nlu_result": msg.nlu_result
                })
            
            # 助手消息:选择包含重要信息的
            elif msg.sender_type == SenderType.ASSISTANT and msg.text:
                # 简单规则:长度超过50字符的回复
                if len(msg.text) > 50:
                    key_messages.append({
                        "message_id": msg.message_id,
                        "sender_type": msg.sender_type.value,
                        "text": msg.text,
                        "timestamp": msg.timestamp.isoformat()
                    })
        
        # 限制数量
        return key_messages[:max_count]
    
    def _build_intent_timeline(self, messages: List[Message]) -> List[Dict[str, Any]]:
        """构建意图时间线"""
        timeline = []
        
        for msg in messages:
            if msg.nlu_result and "intent" in msg.nlu_result:
                timeline.append({
                    "timestamp": msg.timestamp.isoformat(),
                    "intent": msg.nlu_result.get("intent"),
                    "confidence": msg.nlu_result.get("confidence", 0.0)
                })
        
        return timeline
    
    def _analyze_sentiment_trend(self, messages: List[Message]) -> Dict[str, Any]:
        """分析情绪趋势"""
        sentiments = []
        
        for msg in messages:
            if msg.nlu_result and "sentiment" in msg.nlu_result:
                sentiments.append({
                    "timestamp": msg.timestamp.isoformat(),
                    "sentiment": msg.nlu_result.get("sentiment")
                })
        
        # 统计情绪分布
        sentiment_counts = {}
        for s in sentiments:
            sentiment = s["sentiment"]
            sentiment_counts[sentiment] = sentiment_counts.get(sentiment, 0) + 1
        
        return {
            "timeline": sentiments,
            "distribution": sentiment_counts
        }
    
    async def _generate_text_summary(
        self,
        session,
        messages: List[Message]
    ) -> str:
        """生成文本摘要"""
        try:
            # 准备会话信息
            session_info = {
                "会话ID": session.session_id,
                "客户ID": session.customer_id,
                "渠道": session.channel,
                "状态": session.status.value,
                "创建时间": session.created_at.isoformat()
            }
            
            # 提取意图列表
            intents = []
            for msg in messages:
                if msg.nlu_result and "intent" in msg.nlu_result:
                    intent = msg.nlu_result["intent"]
                    if intent not in intents:
                        intents.append(intent)
            
            # 使用 LangChain 生成摘要
            summary = await self.summary_chain.generate_snapshot_summary(
                session_info=session_info,
                messages=messages,
                intents=intents
            )
            
            return summary
            
        except Exception as e:
            logger.error("Failed to generate text summary", error=str(e))
            return f"会话包含 {len(messages)} 条消息"
    
    def _format_as_markdown(self, snapshot_data: Dict[str, Any]) -> str:
        """格式化为 Markdown"""
        md_lines = []
        
        # 标题
        md_lines.append(f"# 会话快照: {snapshot_data['session_id']}")
        md_lines.append("")
        
        # 基本信息
        md_lines.append("## 基本信息")
        md_lines.append(f"- **客户ID**: {snapshot_data['customer_id']}")
        md_lines.append(f"- **渠道**: {snapshot_data['channel']}")
        md_lines.append(f"- **状态**: {snapshot_data['status']}")
        md_lines.append(f"- **创建时间**: {snapshot_data['created_at']}")
        md_lines.append(f"- **持续时间**: {snapshot_data['duration']} 秒")
        md_lines.append(f"- **消息数量**: {snapshot_data['message_count']}")
        md_lines.append("")
        
        # 摘要
        md_lines.append("## 对话摘要")
        md_lines.append(snapshot_data.get('summary', '无'))
        md_lines.append("")
        
        # 关键消息
        if 'key_messages' in snapshot_data:
            md_lines.append("## 关键消息")
            for msg in snapshot_data['key_messages']:
                sender = msg['sender_type']
                text = msg['text']
                md_lines.append(f"- **{sender}**: {text}")
            md_lines.append("")
        
        # 意图时间线
        if 'intent_timeline' in snapshot_data:
            md_lines.append("## 意图时间线")
            for item in snapshot_data['intent_timeline']:
                md_lines.append(f"- {item['timestamp']}: {item['intent']}")
            md_lines.append("")
        
        return "\n".join(md_lines)
