"""Prometheus 监控指标模块"""
from prometheus_client import Counter, Histogram, Gauge
from prometheus_fastapi_instrumentator import Instrumentator

# 定义业务指标
messages_received = Counter(
    "gateway_messages_received_total",
    "接收消息总数",
    ["channel"]
)

messages_processed = Counter(
    "gateway_messages_processed_total",
    "处理消息总数",
    ["channel", "status"]
)

message_processing_time = Histogram(
    "gateway_message_processing_seconds",
    "消息处理时间（秒）",
    ["channel"],
    buckets=[0.001, 0.005, 0.01, 0.025, 0.05, 0.075, 0.1, 0.25, 0.5, 0.75, 1.0, 2.5, 5.0, 7.5, 10.0]
)

rate_limit_hits = Counter(
    "gateway_rate_limit_hits_total",
    "限流触发总次数",
    ["channel"]
)

active_sessions = Gauge(
    "gateway_active_sessions",
    "当前活跃会话数",
    ["channel"]
)

pii_detections = Counter(
    "gateway_pii_detections_total",
    "PII检测总次数",
    ["pii_type"]
)

duplicate_messages = Counter(
    "gateway_duplicate_messages_total",
    "重复消息总数",
    ["channel"]
)


def setup_metrics(app):
    """设置 Prometheus 指标收集
    
    Args:
        app: FastAPI 应用实例
    """
    # 使用 Instrumentator 自动收集 HTTP 指标
    instrumentator = Instrumentator(
        should_group_status_codes=False,
        should_ignore_untemplated=True,
        should_instrument_requests_inprogress=True,
        excluded_handlers=[".*admin.*", "/metrics"],
        inprogress_name="http_requests_inprogress",
        inprogress_labels=True,
    )
    
    # 添加自定义指标
    instrumentator.instrument(app).expose(app, endpoint="/metrics")
    
    return instrumentator
