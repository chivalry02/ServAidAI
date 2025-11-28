# Channel Gateway API 文档

## 概述

Channel Gateway 提供了统一的消息接入 API，支持多渠道消息处理、身份映射、PII 脱敏等功能。

## 基础信息

- **Base URL**: `http://localhost:8000`
- **API 版本**: v1
- **认证方式**: API Key (Header: `X-API-Key`)

## 认证

所有 API 请求都需要在 HTTP Header 中包含有效的 API Key:

```
X-API-Key: your-api-key-here
```

## API 端点

### 1. 健康检查

**端点**: `GET /health`

**描述**: 检查服务健康状态

**认证**: 不需要

**响应示例**:
```json
{
  "status": "healthy",
  "service": "channel-gateway",
  "version": "1.0.0"
}
```

---

### 2. 接收渠道消息

**端点**: `POST /api/v1/channels/{channel}/messages`

**描述**: 接收来自不同渠道的用户消息

**路径参数**:
- `channel` (string): 渠道类型，可选值: `webchat`, `email`, `slack`

**请求体**:
```json
{
  "session_id": "sess_123456",
  "user_id": "user_789",
  "message": "你好，我想咨询产品信息",
  "message_id": "msg_optional_001",
  "timestamp": "2023-01-01T12:00:00Z",
  "attachments": []
}
```

**字段说明**:
- `session_id` (必填): 会话ID
- `user_id` (必填): 用户ID
- `message` (必填): 消息内容，最大长度 10000 字符
- `message_id` (可选): 渠道消息ID，用于去重
- `timestamp` (可选): 消息时间戳
- `attachments` (可选): 附件列表

**响应示例**:
```json
{
  "success": true,
  "event_id": "evt_abc123",
  "session_id": "sess_123456",
  "reply": "您好！我是智能客服助手，很高兴为您服务。",
  "confidence": 0.95,
  "processed_at": "2023-01-01T12:00:01Z"
}
```

**错误响应**:

限流 (429):
```json
{
  "detail": {
    "code": "RATE_LIMIT_EXCEEDED",
    "message": "请求过于频繁，请稍后再试",
    "retry_after": 60
  }
}
```

---

### 3. 获取消息详情

**端点**: `GET /api/v1/messages/{event_id}`

**描述**: 获取指定消息的详细信息

**路径参数**:
- `event_id` (string): 事件ID

**响应示例**:
```json
{
  "event_id": "evt_abc123",
  "session_id": "sess_123456",
  "customer_id": "cust_789",
  "channel": "webchat",
  "timestamp": "2023-01-01T12:00:00Z",
  "message_type": "text",
  "payload": {
    "text": "你好，我想咨询产品信息",
    "attachments": []
  },
  "pii_detected": {
    "phones": ["138****8000"]
  },
  "nlu_response": {
    "intent": "product_inquiry",
    "confidence": 0.95
  },
  "created_at": "2023-01-01T12:00:00Z"
}
```

---

### 4. 获取会话消息历史

**端点**: `GET /api/v1/sessions/{session_id}/messages`

**描述**: 获取指定会话的消息历史

**路径参数**:
- `session_id` (string): 会话ID

**查询参数**:
- `limit` (integer, 可选): 返回消息数量，默认 50

**响应示例**:
```json
{
  "session_id": "sess_123456",
  "messages": [
    {
      "event_id": "evt_abc123",
      "session_id": "sess_123456",
      "customer_id": "cust_789",
      "channel": "webchat",
      "timestamp": "2023-01-01T12:00:00Z",
      "message_type": "text",
      "payload": {
        "text": "你好"
      },
      "created_at": "2023-01-01T12:00:00Z"
    }
  ]
}
```

---

### 5. 身份映射

**端点**: `POST /api/v1/identity/map`

**描述**: 创建或查询用户身份映射

**请求体**:
```json
{
  "channel": "webchat",
  "user_id": "user_789",
  "identifiers": {
    "phone": "13800138000",
    "email": "user@example.com"
  }
}
```

**响应示例**:
```json
{
  "customer_id": "cust_abc123",
  "created": true
}
```

**字段说明**:
- `customer_id`: 统一客户ID
- `created`: 是否新建客户记录

---

## 功能特性

### 1. 消息标准化

自动将不同渠道的消息格式转换为统一的标准格式。

### 2. PII 脱敏

自动检测并脱敏以下敏感信息:
- 手机号: `138****8000`
- 身份证号: `110101********1234`
- 银行卡号: `6222****5678`

### 3. 消息去重

基于以下策略进行去重:
- 消息ID去重 (24小时窗口)
- 内容哈希去重 (5分钟窗口)

### 4. 限流保护

采用 Token Bucket 算法:
- 每分钟 60 个请求
- 每小时 1000 个请求

### 5. 身份映射

支持多渠道用户身份统一:
- 基于手机号/邮箱自动关联
- 跨渠道身份合并

---

## 错误码

| 状态码 | 错误码 | 说明 |
|--------|--------|------|
| 400 | VALIDATION_ERROR | 请求参数验证失败 |
| 401 | UNAUTHORIZED | API Key 无效或缺失 |
| 404 | NOT_FOUND | 资源不存在 |
| 429 | RATE_LIMIT_EXCEEDED | 请求频率超限 |
| 500 | INTERNAL_ERROR | 服务器内部错误 |
| 500 | NLU_SERVICE_ERROR | NLU 服务调用失败 |

---

## 使用示例

### Python

```python
import httpx
import asyncio

async def send_message():
    async with httpx.AsyncClient() as client:
        response = await client.post(
            "http://localhost:8000/api/v1/channels/webchat/messages",
            json={
                "session_id": "sess_001",
                "user_id": "user_001",
                "message": "你好"
            },
            headers={"X-API-Key": "your-api-key"}
        )
        print(response.json())

asyncio.run(send_message())
```

### cURL

```bash
curl -X POST "http://localhost:8000/api/v1/channels/webchat/messages" \
  -H "X-API-Key: your-api-key" \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": "sess_001",
    "user_id": "user_001",
    "message": "你好"
  }'
```

---

## 注意事项

1. **API Key 安全**: 请妥善保管 API Key，不要在客户端代码中硬编码
2. **限流策略**: 建议实现客户端重试机制，遇到 429 错误时进行指数退避
3. **消息长度**: 单条消息最大 10000 字符
4. **PII 处理**: 系统会自动脱敏敏感信息，原始数据仅用于审计
5. **NLU 超时**: NLU 服务调用超时时间为 30 秒，建议设置合理的客户端超时

---

## 更新日志

### v1.0.0 (2025-01-XX)
- 初始版本发布
- 支持 WebChat 渠道
- 实现基础消息处理流程
- 支持 PII 脱敏和限流
