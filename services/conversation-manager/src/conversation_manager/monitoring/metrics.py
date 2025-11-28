"""Prometheus监控指标"""

from prometheus_client import Counter, Histogram, Gauge

# 会话创建计数器
session_created = Counter(
    'conversation_sessions_created_total',
    'Total number of sessions created',
    ['channel']
)

# 会话状态转换计数器
session_state_changes = Counter(
    'conversation_state_changes_total',
    'Total number of state changes',
    ['from_status', 'to_status']
)

# 上下文检索耗时直方图
context_retrieval_duration = Histogram(
    'conversation_context_retrieval_seconds',
    'Time spent retrieving context',
    buckets=[0.01, 0.05, 0.1, 0.5, 1.0, 2.0, 5.0]
)

# 活跃会话数量计量器
active_sessions = Gauge(
    'conversation_active_sessions',
    'Number of active sessions',
    ['status']
)

# 路由决策耗时直方图
route_decision_duration = Histogram(
    'conversation_route_decision_seconds',
    'Time spent making route decisions',
    buckets=[0.01, 0.05, 0.1, 0.5]
)

# 快照生成耗时直方图
snapshot_generation_duration = Histogram(
    'conversation_snapshot_generation_seconds',
    'Time spent generating snapshots',
    buckets=[0.5, 1.0, 2.0, 3.0, 5.0, 10.0]
)

# 消息添加计数器
message_added = Counter(
    'conversation_messages_added_total',
    'Total number of messages added',
    ['sender_type']
)

# 缓存命中率计数器
cache_hits = Counter(
    'conversation_cache_hits_total',
    'Total number of cache hits',
    ['cache_type']
)

cache_misses = Counter(
    'conversation_cache_misses_total',
    'Total number of cache misses',
    ['cache_type']
)

# 错误计数器
errors = Counter(
    'conversation_errors_total',
    'Total number of errors',
    ['error_type', 'operation']
)

# API请求耗时直方图
api_request_duration = Histogram(
    'conversation_api_request_seconds',
    'API request duration',
    ['method', 'endpoint', 'status_code'],
    buckets=[0.01, 0.05, 0.1, 0.5, 1.0, 2.0, 5.0]
)

# 数据库查询耗时直方图
db_query_duration = Histogram(
    'conversation_db_query_seconds',
    'Database query duration',
    ['operation'],
    buckets=[0.001, 0.005, 0.01, 0.05, 0.1, 0.5, 1.0]
)
