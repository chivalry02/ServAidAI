from prometheus_client import Counter, Histogram, Gauge
from nlu_service.core.config import get_settings

settings = get_settings()

# 请求计数
nlu_requests_total = Counter(
    'nlu_requests_total',
    'Total number of NLU requests',
    ['status', 'intent', 'channel']
)

# 处理延迟
nlu_processing_duration = Histogram(
    'nlu_processing_duration_seconds',
    'NLU processing duration',
    buckets=[0.1, 0.3, 0.5, 1.0, 2.0, 5.0]
)

# 缓存命中率
nlu_cache_hits = Counter('nlu_cache_hits_total', 'Cache hits')
nlu_cache_misses = Counter('nlu_cache_misses_total', 'Cache misses')

# 模型服务状态
model_service_available = Gauge(
    'model_service_available',
    'Model service availability (1=available, 0=unavailable)'
)
