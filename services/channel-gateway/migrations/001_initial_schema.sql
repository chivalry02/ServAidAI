-- 渠道接入层（Channel Gateway）初始数据库表结构
-- 版本：v1.0
-- 创建日期：2025-11-27

-- 启用 pgvector 扩展
CREATE EXTENSION IF NOT EXISTS vector;

-- ============================================================================
-- 客户表
-- ============================================================================
CREATE TABLE IF NOT EXISTS customers (
    customer_id VARCHAR(64) PRIMARY KEY,
    phone VARCHAR(32),
    email VARCHAR(255),
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    last_active_at TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP NOT NULL DEFAULT NOW()
);

-- 客户表索引
CREATE INDEX IF NOT EXISTS idx_customers_phone ON customers(phone);
CREATE INDEX IF NOT EXISTS idx_customers_email ON customers(email);
CREATE INDEX IF NOT EXISTS idx_customers_last_active_at ON customers(last_active_at);

COMMENT ON TABLE customers IS '客户表，存储统一的客户信息';
COMMENT ON COLUMN customers.customer_id IS '客户唯一标识';
COMMENT ON COLUMN customers.phone IS '客户手机号';
COMMENT ON COLUMN customers.email IS '客户邮箱';
COMMENT ON COLUMN customers.created_at IS '创建时间';
COMMENT ON COLUMN customers.last_active_at IS '最后活跃时间';
COMMENT ON COLUMN customers.updated_at IS '更新时间';

-- ============================================================================
-- 会话表
-- ============================================================================
CREATE TABLE IF NOT EXISTS sessions (
    session_id VARCHAR(64) PRIMARY KEY,
    customer_id VARCHAR(64) NOT NULL,
    channel VARCHAR(32) NOT NULL,
    status VARCHAR(32) DEFAULT 'active',
    metadata JSONB,
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    last_active_at TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP NOT NULL DEFAULT NOW(),
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id) ON DELETE CASCADE
);

-- 会话表索引
CREATE INDEX IF NOT EXISTS idx_sessions_customer_id ON sessions(customer_id);
CREATE INDEX IF NOT EXISTS idx_sessions_channel ON sessions(channel);
CREATE INDEX IF NOT EXISTS idx_sessions_status ON sessions(status);
CREATE INDEX IF NOT EXISTS idx_sessions_last_active_at ON sessions(last_active_at);

COMMENT ON TABLE sessions IS '会话表，存储用户会话信息';
COMMENT ON COLUMN sessions.session_id IS '会话唯一标识';
COMMENT ON COLUMN sessions.customer_id IS '关联的客户ID';
COMMENT ON COLUMN sessions.channel IS '渠道类型（webchat/email/slack）';
COMMENT ON COLUMN sessions.status IS '会话状态（active/closed）';
COMMENT ON COLUMN sessions.metadata IS '会话元数据（JSON格式）';
COMMENT ON COLUMN sessions.created_at IS '创建时间';
COMMENT ON COLUMN sessions.last_active_at IS '最后活跃时间';
COMMENT ON COLUMN sessions.updated_at IS '更新时间';

-- ============================================================================
-- 渠道身份映射表
-- ============================================================================
CREATE TABLE IF NOT EXISTS channel_identities (
    identity_id VARCHAR(64) PRIMARY KEY,
    channel VARCHAR(32) NOT NULL,
    channel_user_id VARCHAR(128) NOT NULL,
    customer_id VARCHAR(64) NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP NOT NULL DEFAULT NOW(),
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id) ON DELETE CASCADE,
    UNIQUE (channel, channel_user_id)
);

-- 渠道身份映射表索引
CREATE INDEX IF NOT EXISTS idx_channel_identities_customer_id ON channel_identities(customer_id);
CREATE INDEX IF NOT EXISTS idx_channel_identities_channel_user ON channel_identities(channel, channel_user_id);

COMMENT ON TABLE channel_identities IS '渠道身份映射表，将不同渠道的用户身份映射到统一的客户ID';
COMMENT ON COLUMN channel_identities.identity_id IS '身份映射唯一标识';
COMMENT ON COLUMN channel_identities.channel IS '渠道类型';
COMMENT ON COLUMN channel_identities.channel_user_id IS '渠道中的用户ID';
COMMENT ON COLUMN channel_identities.customer_id IS '映射到的统一客户ID';
COMMENT ON COLUMN channel_identities.created_at IS '创建时间';
COMMENT ON COLUMN channel_identities.updated_at IS '更新时间';

-- ============================================================================
-- 消息表
-- ============================================================================
CREATE TABLE IF NOT EXISTS messages (
    event_id VARCHAR(64) PRIMARY KEY,
    session_id VARCHAR(64) NOT NULL,
    customer_id VARCHAR(64) NOT NULL,
    channel VARCHAR(32) NOT NULL,
    message_id VARCHAR(128),
    message_type VARCHAR(32) NOT NULL DEFAULT 'text',
    content_hash VARCHAR(64),
    payload JSONB NOT NULL,
    original_payload JSONB,
    pii_detected JSONB,
    nlu_response JSONB,
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    FOREIGN KEY (session_id) REFERENCES sessions(session_id) ON DELETE CASCADE,
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id) ON DELETE CASCADE
);

-- 消息表索引
CREATE INDEX IF NOT EXISTS idx_messages_session_id ON messages(session_id);
CREATE INDEX IF NOT EXISTS idx_messages_customer_id ON messages(customer_id);
CREATE INDEX IF NOT EXISTS idx_messages_channel ON messages(channel);
CREATE INDEX IF NOT EXISTS idx_messages_created_at ON messages(created_at);
CREATE INDEX IF NOT EXISTS idx_messages_content_hash ON messages(content_hash);
CREATE INDEX IF NOT EXISTS idx_messages_message_id ON messages(message_id);
CREATE INDEX IF NOT EXISTS idx_messages_session_created ON messages(session_id, created_at);

COMMENT ON TABLE messages IS '消息表，存储所有渠道的标准化消息';
COMMENT ON COLUMN messages.event_id IS '事件唯一标识（UUID v4）';
COMMENT ON COLUMN messages.session_id IS '关联的会话ID';
COMMENT ON COLUMN messages.customer_id IS '关联的客户ID';
COMMENT ON COLUMN messages.channel IS '渠道类型';
COMMENT ON COLUMN messages.message_id IS '渠道原始消息ID';
COMMENT ON COLUMN messages.message_type IS '消息类型（text/image/voice/file）';
COMMENT ON COLUMN messages.content_hash IS '消息内容哈希，用于去重';
COMMENT ON COLUMN messages.payload IS '标准化后的消息负载（JSON格式）';
COMMENT ON COLUMN messages.original_payload IS '原始消息负载（JSON格式）';
COMMENT ON COLUMN messages.pii_detected IS '检测到的PII信息（JSON格式）';
COMMENT ON COLUMN messages.nlu_response IS 'NLU服务的响应（JSON格式）';
COMMENT ON COLUMN messages.created_at IS '创建时间';

-- ============================================================================
-- 限流记录表
-- ============================================================================
CREATE TABLE IF NOT EXISTS rate_limit_records (
    record_id VARCHAR(64) PRIMARY KEY,
    customer_id VARCHAR(64),
    channel VARCHAR(32) NOT NULL,
    tokens INTEGER NOT NULL DEFAULT 0,
    last_refill_at TIMESTAMP NOT NULL DEFAULT NOW(),
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP NOT NULL DEFAULT NOW()
);

-- 限流记录表索引
CREATE INDEX IF NOT EXISTS idx_rate_limit_customer_channel ON rate_limit_records(customer_id, channel);
CREATE INDEX IF NOT EXISTS idx_rate_limit_last_refill ON rate_limit_records(last_refill_at);

COMMENT ON TABLE rate_limit_records IS '限流记录表，基于Token Bucket算法的限流控制';
COMMENT ON COLUMN rate_limit_records.record_id IS '记录唯一标识';
COMMENT ON COLUMN rate_limit_records.customer_id IS '关联的客户ID';
COMMENT ON COLUMN rate_limit_records.channel IS '渠道类型';
COMMENT ON COLUMN rate_limit_records.tokens IS '当前可用令牌数';
COMMENT ON COLUMN rate_limit_records.last_refill_at IS '最后一次令牌补充时间';
COMMENT ON COLUMN rate_limit_records.created_at IS '创建时间';
COMMENT ON COLUMN rate_limit_records.updated_at IS '更新时间';

-- ============================================================================
-- 审计日志表
-- ============================================================================
CREATE TABLE IF NOT EXISTS audit_logs (
    log_id VARCHAR(64) PRIMARY KEY,
    event_type VARCHAR(64) NOT NULL,
    event_id VARCHAR(64),
    session_id VARCHAR(64),
    customer_id VARCHAR(64),
    channel VARCHAR(32),
    action VARCHAR(128),
    details JSONB,
    created_at TIMESTAMP NOT NULL DEFAULT NOW()
);

-- 审计日志表索引
CREATE INDEX IF NOT EXISTS idx_audit_logs_event_type ON audit_logs(event_type);
CREATE INDEX IF NOT EXISTS idx_audit_logs_event_id ON audit_logs(event_id);
CREATE INDEX IF NOT EXISTS idx_audit_logs_session_id ON audit_logs(session_id);
CREATE INDEX IF NOT EXISTS idx_audit_logs_customer_id ON audit_logs(customer_id);
CREATE INDEX IF NOT EXISTS idx_audit_logs_created_at ON audit_logs(created_at);

COMMENT ON TABLE audit_logs IS '审计日志表，记录所有关键操作用于审计和追溯';
COMMENT ON COLUMN audit_logs.log_id IS '日志唯一标识';
COMMENT ON COLUMN audit_logs.event_type IS '事件类型';
COMMENT ON COLUMN audit_logs.event_id IS '关联的事件ID';
COMMENT ON COLUMN audit_logs.session_id IS '关联的会话ID';
COMMENT ON COLUMN audit_logs.customer_id IS '关联的客户ID';
COMMENT ON COLUMN audit_logs.channel IS '渠道类型';
COMMENT ON COLUMN audit_logs.action IS '操作类型';
COMMENT ON COLUMN audit_logs.details IS '详细信息（JSON格式）';
COMMENT ON COLUMN audit_logs.created_at IS '创建时间';
