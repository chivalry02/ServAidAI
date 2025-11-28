import hashlib
import json
from typing import Optional, Dict, Any
from cachetools import TTLCache
from nlu_service.core.config import get_settings
import structlog

logger = structlog.get_logger()

class CacheManager:
    """缓存管理器"""
    
    def __init__(self):
        self.settings = get_settings()
        self.local_cache: Optional[TTLCache] = None
        self._initialize_caches()
    
    def _initialize_caches(self):
        """初始化缓存"""
        # 本地缓存
        if self.settings.cache_enabled:
            self.local_cache = TTLCache(
                maxsize=self.settings.cache_max_size,
                ttl=self.settings.cache_ttl
            )
        
        # postgresql 缓存 (TODO: Implement PostgreSQL cache connection)
    
    def _generate_cache_key(self, text: str, session_id: Optional[str] = None) -> str:
        """生成缓存键"""
        normalized_text = text.strip().lower()
        hash_value = hashlib.md5(normalized_text.encode()).hexdigest()
        cache_key = f"nlu:{hash_value}"
        if session_id:
            cache_key += f":{session_id}"
        return cache_key
    
    async def get(self, text: str, session_id: Optional[str] = None) -> Optional[Dict[str, Any]]:
        """获取缓存结果"""
        if not self.settings.cache_enabled:
            return None
        
        cache_key = self._generate_cache_key(text, session_id)
        
        # 先查本地缓存
        if self.local_cache and cache_key in self.local_cache:
            logger.debug("Cache hit (local)", cache_key=cache_key)
            return self.local_cache[cache_key]
        
        # 再查 postgresql (TODO: Implement PostgreSQL cache retrieval)
        
        logger.debug("Cache miss", cache_key=cache_key)
        return None
    
    async def set(
        self,
        text: str,
        result: Dict[str, Any],
        session_id: Optional[str] = None,
        ttl: Optional[int] = None
    ):
        """设置缓存结果"""
        if not self.settings.cache_enabled:
            return
        
        cache_key = self._generate_cache_key(text, session_id)
        ttl = ttl or self.settings.cache_ttl
        
        # 更新本地缓存
        if self.local_cache is not None:
            self.local_cache[cache_key] = result
        
        # 更新 postgresql (TODO: Implement PostgreSQL cache update)
