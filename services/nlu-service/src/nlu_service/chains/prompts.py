"""Prompt 模板定义"""

INTENT_PROMPT_TEMPLATE = """你是一个专业的客服意图分类系统。请分析用户输入,识别用户的意图。

用户输入:{user_input}

支持的意图类别:
- FAQ: 常见问答
- FAULT_REPORT: 故障报告
- COMPLAINT: 投诉
- FEATURE_REQUEST: 功能请求
- BILLING: 结算/退费相关
- ACCOUNT: 账户相关(登录、注册、密码重置等)
- OTHER: 其他

请以 JSON 格式返回结果:
{{
  "intent": "意图类别",
  "confidence": 0.0-1.0之间的置信度分数,
  "alternatives": [
    {{"intent": "备选意图1", "confidence": 0.0-1.0}},
    {{"intent": "备选意图2", "confidence": 0.0-1.0}}
  ],
  "reasoning": "简要说明分类理由"
}}
"""

ENTITY_PROMPT_TEMPLATE = """你是一个专业的实体抽取系统。请从用户输入中提取关键实体。

用户输入:{user_input}
意图:{intent}

需要提取的实体类型:
- PRODUCT_NAME: 产品名称
- VERSION: 版本号
- ORDER_ID: 订单号
- ERROR_CODE: 错误码
- TIMESTAMP: 时间戳/日期
- DEVICE_TYPE: 设备类型
- EMAIL: 邮箱地址
- PHONE: 电话号码
- URL: 网址链接

请以 JSON 格式返回结果:
{{
  "entities": [
    {{
      "type": "实体类型",
      "value": "实体值",
      "text": "原始文本",
      "start": 起始位置,
      "end": 结束位置,
      "confidence": 0.0-1.0之间的置信度分数
    }}
  ]
}}
"""

SENTIMENT_PROMPT_TEMPLATE = """你是一个专业的情绪分析系统。请分析用户输入的情绪状态和紧急程度。

用户输入:{user_input}
意图:{intent}
实体:{entities}

情绪分类:
- POSITIVE: 积极/满意
- NEUTRAL: 中性
- NEGATIVE: 消极/不满
- ANGRY: 愤怒
- FRUSTRATED: 沮丧
- URGENT: 紧急

紧急程度评分(0-10):
- LOW: 0-3
- MEDIUM: 4-6
- HIGH: 7-8
- CRITICAL: 9-10

请以 JSON 格式返回结果:
{{
  "sentiment": {{
    "label": "情绪标签",
    "score": 0.0-1.0之间的情绪强度,
    "urgency": {{
      "level": "紧急程度等级",
      "score": 0-10之间的紧急程度分数
    }},
    "keywords": ["触发情绪的关键词1", "关键词2"]
  }}
}}
"""
