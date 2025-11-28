"""降级策略实现"""

import structlog
from typing import Optional, Dict, Any, Callable
from functools import wraps
import asyncio

from conversation_manager.core.exceptions import (
    DatabaseError,
    LangChainError,
    RouteDecisionError,
    CacheError
)

logger = structlog.get_logger(__name__)


class DegradationManager:
    """降级管理器"""
    
    def __init__(self):
        self.degradation_enabled = True
        self.degradation_status = {
            "database": False,
            "langchain": False,
            "cache": False,
            "router": False
        }
    
    def enable_degradation(self, component: str):
        """启用组件降级"""
        if component in self.degradation_status:
            self.degradation_status[component] = True
            logger.warning(
                "Component degradation enabled",
                component=component
            )
    
    def disable_degradation(self, component: str):
        """禁用组件降级"""
        if component in self.degradation_status:
            self.degradation_status[component] = False
            logger.info(
                "Component degradation disabled",
                component=component
            )
    
    def is_degraded(self, component: str) -> bool:
        """检查组件是否处于降级状态"""
        return self.degradation_status.get(component, False)
    
    def get_status(self) -> Dict[str, bool]:
        """获取降级状态"""
        return self.degradation_status.copy()


# 全局降级管理器实例
degradation_manager = DegradationManager()


def with_database_degradation(
    fallback_value: Any = None,
    use_cache: bool = True
):
    """
    数据库降级装饰器
    
    当数据库连接失败时,返回缓存数据或默认值
    """
    def decorator(func: Callable):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            try:
                return await func(*args, **kwargs)
            except Exception as e:
                logger.error(
                    "Database operation failed, using degradation",
                    function=func.__name__,
                    error=str(e)
                )
                
                degradation_manager.enable_degradation("database")
                
                # 尝试从缓存获取数据
                if use_cache:
                    try:
                        # 这里应该调用缓存获取逻辑
                        # 暂时返回fallback_value
                        pass
                    except Exception:
                        pass
                
                return fallback_value
        
        return wrapper
    return decorator


def with_langchain_degradation(
    skip_summary: bool = True
):
    """
    LangChain降级装饰器
    
    当LangChain服务失败时,跳过摘要生成
    """
    def decorator(func: Callable):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            try:
                return await func(*args, **kwargs)
            except Exception as e:
                logger.error(
                    "LangChain operation failed, using degradation",
                    function=func.__name__,
                    error=str(e)
                )
                
                degradation_manager.enable_degradation("langchain")
                
                if skip_summary:
                    # 跳过摘要生成,返回空摘要
                    return ""
                
                raise LangChainError(
                    operation=func.__name__,
                    reason=str(e)
                )
        
        return wrapper
    return decorator


def with_router_degradation(
    default_queue: str = "default_queue",
    default_priority: str = "medium"
):
    """
    路由服务降级装饰器
    
    当路由服务失败时,使用默认路由
    """
    def decorator(func: Callable):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            try:
                return await func(*args, **kwargs)
            except Exception as e:
                logger.error(
                    "Router operation failed, using degradation",
                    function=func.__name__,
                    error=str(e)
                )
                
                degradation_manager.enable_degradation("router")
                
                # 返回默认路由
                return {
                    "route_queue": default_queue,
                    "priority": default_priority,
                    "reason": "Degraded - using default route"
                }
        
        return wrapper
    return decorator


def with_cache_degradation(
    skip_cache: bool = True
):
    """
    缓存降级装饰器
    
    当缓存失败时,跳过缓存操作
    """
    def decorator(func: Callable):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            try:
                return await func(*args, **kwargs)
            except Exception as e:
                logger.error(
                    "Cache operation failed, using degradation",
                    function=func.__name__,
                    error=str(e)
                )
                
                degradation_manager.enable_degradation("cache")
                
                if skip_cache:
                    # 跳过缓存操作
                    return None
                
                raise CacheError(
                    operation=func.__name__,
                    reason=str(e)
                )
        
        return wrapper
    return decorator


async def check_component_health(component: str) -> bool:
    """
    检查组件健康状态
    
    Args:
        component: 组件名称
        
    Returns:
        组件是否健康
    """
    try:
        if component == "database":
            # 检查数据库连接
            from conversation_manager.db.database import get_db_pool
            pool = await get_db_pool()
            async with pool.acquire() as conn:
                await conn.fetchval("SELECT 1")
            return True
            
        elif component == "langchain":
            # 检查LangChain服务
            # 暂时返回True
            return True
            
        elif component == "cache":
            # 检查缓存服务
            from conversation_manager.cache import get_cache_manager
            cache_manager = await get_cache_manager()
            stats = await cache_manager.get_cache_stats()
            return stats is not None
            
        elif component == "router":
            # 检查路由服务
            # 暂时返回True
            return True
            
        return False
        
    except Exception as e:
        logger.error(
            "Component health check failed",
            component=component,
            error=str(e)
        )
        return False


async def auto_recover_components():
    """
    自动恢复降级的组件
    
    定期检查降级组件的健康状态,如果恢复则禁用降级
    """
    while True:
        try:
            for component, is_degraded in degradation_manager.get_status().items():
                if is_degraded:
                    # 检查组件是否恢复
                    is_healthy = await check_component_health(component)
                    
                    if is_healthy:
                        degradation_manager.disable_degradation(component)
                        logger.info(
                            "Component recovered from degradation",
                            component=component
                        )
            
            # 每30秒检查一次
            await asyncio.sleep(30)
            
        except Exception as e:
            logger.error(
                "Auto recovery check failed",
                error=str(e)
            )
            await asyncio.sleep(30)
