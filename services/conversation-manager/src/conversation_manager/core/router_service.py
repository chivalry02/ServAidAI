"""路由服务实现"""

import json
from typing import Dict, Any, List, Optional
from pathlib import Path
import structlog
from conversation_manager.core.models import Session, SessionStatus
from conversation_manager.core.config import get_settings
from conversation_manager.core.exceptions import RouteRuleError

logger = structlog.get_logger()


class RouterService:
    """路由服务"""
    
    def __init__(self):
        self.settings = get_settings()
        self.rules = self._load_route_rules()
    
    def _load_route_rules(self) -> List[Dict[str, Any]]:
        """加载路由规则"""
        try:
            rules_file = Path(self.settings.ROUTE_RULES_FILE)
            
            if not rules_file.exists():
                logger.warning(
                    "Route rules file not found, using default rules",
                    file=str(rules_file)
                )
                return self._get_default_rules()
            
            with open(rules_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                rules = data.get('rules', [])
            
            logger.info(f"Loaded {len(rules)} route rules")
            return rules
            
        except Exception as e:
            logger.error("Failed to load route rules", error=str(e))
            return self._get_default_rules()
    
    def _get_default_rules(self) -> List[Dict[str, Any]]:
        """获取默认路由规则"""
        return [
            {
                "name": "默认队列",
                "priority": 999,
                "conditions": [],
                "target_queue": "default_queue",
                "route_priority": "medium"
            }
        ]
    
    async def route(
        self,
        session: Session,
        nlu_result: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """执行路由决策"""
        # 按优先级评估路由规则
        for rule in sorted(self.rules, key=lambda x: x.get("priority", 999)):
            if self._evaluate_rule(rule, session, nlu_result or {}):
                result = {
                    "session_id": session.session_id,
                    "route_queue": rule.get("target_queue", "default_queue"),
                    "priority": rule.get("route_priority", "medium"),
                    "reason": rule.get("name", "Unknown rule"),
                    "rule_name": rule.get("name")
                }
                
                logger.info(
                    "Route decision made",
                    session_id=session.session_id,
                    rule_name=rule.get("name"),
                    target_queue=result["route_queue"]
                )
                
                return result
        
        # 默认路由
        return {
            "session_id": session.session_id,
            "route_queue": "default_queue",
            "priority": "medium",
            "reason": "No matching rule",
            "rule_name": "default"
        }
    
    def _evaluate_rule(
        self,
        rule: Dict[str, Any],
        session: Session,
        nlu_result: Dict[str, Any]
    ) -> bool:
        """评估路由规则"""
        conditions = rule.get("conditions", [])
        
        # 如果没有条件,规则总是匹配(通常是默认规则)
        if not conditions:
            return True
        
        # 所有条件都必须满足
        for condition in conditions:
            if not self._check_condition(condition, session, nlu_result):
                return False
        
        return True
    
    def _check_condition(
        self,
        condition: Dict[str, Any],
        session: Session,
        nlu_result: Dict[str, Any]
    ) -> bool:
        """检查单个条件"""
        field = condition.get("field")
        operator = condition.get("operator")
        expected_value = condition.get("value")
        
        # 获取实际值
        actual_value = self._get_field_value(field, session, nlu_result)
        
        # 根据操作符进行比较
        return self._compare(operator, actual_value, expected_value)
    
    def _get_field_value(
        self,
        field: str,
        session: Session,
        nlu_result: Dict[str, Any]
    ) -> Any:
        """获取字段值"""
        # 首先尝试从 NLU 结果中获取
        if field in nlu_result:
            return nlu_result[field]
        
        # 然后尝试从会话中获取
        if hasattr(session, field):
            return getattr(session, field)
        
        # 尝试从会话元数据中获取
        if session.metadata and field in session.metadata:
            return session.metadata[field]
        
        # 特殊字段处理
        if field == "customer_level":
            # 从元数据或用户档案中获取
            return session.metadata.get("customer_level") if session.metadata else None
        
        return None
    
    def _compare(
        self,
        operator: str,
        actual_value: Any,
        expected_value: Any
    ) -> bool:
        """比较值"""
        if actual_value is None:
            return False
        
        try:
            if operator == "eq" or operator == "==":
                return actual_value == expected_value
            
            elif operator == "ne" or operator == "!=":
                return actual_value != expected_value
            
            elif operator == "gt" or operator == ">":
                return actual_value > expected_value
            
            elif operator == "lt" or operator == "<":
                return actual_value < expected_value
            
            elif operator == "gte" or operator == ">=":
                return actual_value >= expected_value
            
            elif operator == "lte" or operator == "<=":
                return actual_value <= expected_value
            
            elif operator == "in":
                return actual_value in expected_value
            
            elif operator == "not_in":
                return actual_value not in expected_value
            
            elif operator == "contains":
                return expected_value in str(actual_value)
            
            elif operator == "startswith":
                return str(actual_value).startswith(str(expected_value))
            
            elif operator == "endswith":
                return str(actual_value).endswith(str(expected_value))
            
            else:
                logger.warning(f"Unknown operator: {operator}")
                return False
                
        except Exception as e:
            logger.error(
                "Error comparing values",
                operator=operator,
                actual_value=actual_value,
                expected_value=expected_value,
                error=str(e)
            )
            return False
    
    def reload_rules(self):
        """重新加载路由规则"""
        logger.info("Reloading route rules")
        self.rules = self._load_route_rules()
    
    def get_rules(self) -> List[Dict[str, Any]]:
        """获取当前路由规则"""
        return self.rules
    
    def calculate_priority_score(
        self,
        session: Session,
        nlu_result: Optional[Dict[str, Any]] = None
    ) -> int:
        """计算优先级分数"""
        score = 0
        nlu_result = nlu_result or {}
        
        # 基于客户等级
        customer_level = session.metadata.get("customer_level") if session.metadata else None
        if customer_level == "VIP":
            score += 50
        elif customer_level == "premium":
            score += 30
        
        # 基于意图类型
        intent = nlu_result.get("intent")
        if intent == "故障报告":
            score += 40
        elif intent == "投诉":
            score += 35
        
        # 基于情绪
        sentiment = nlu_result.get("sentiment")
        if sentiment in ["angry", "frustrated"]:
            score += 30
        elif sentiment == "negative":
            score += 20
        
        # 基于会话状态
        if session.status == SessionStatus.ESCALATING:
            score += 25
        
        return score
