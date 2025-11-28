-- 对话与会话管理数据库初始化脚本
-- 版本: 1.0.0
-- 创建日期: 2025-01-20

-- 创建扩展
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- 1. 会话表 (sessions)
CREATE TABLE IF NOT EXISTS sessions (
    session_id VARCHAR(64) PRIMARY KEY,
    customer_id VARCHAR(64) NOT NULL,
    channel VARCHAR(32) NOT NULL,
    status VARCHAR(32) NOT NULL DEFAULT 'NEW',
    language VARCHAR(16),
    route_queue VARCHAR(64),
    priority VARCHAR(16) DEFAULT 'medium',
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    last_active_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    closed_at TIMESTAMP,
    metadata JSONB
);

-- 会话表索引
CREATE INDEX IF NOT EXISTS idx_sessions_customer ON sessions(customer_id);
CREATE INDEX IF NOT EXISTS idx_sessions_status ON sessions(status);
CREATE INDEX IF NOT EXISTS idx_sessions_created_at ON sessions(created_at);
CREATE INDEX IF NOT EXISTS idx_sessions_last_active ON sessions(last_active_at);
CREATE INDEX IF NOT EXISTS idx_sessions_customer_channel ON sessions(customer_id, channel);

-- 2. 消息表 (messages)
CREATE TABLE IF NOT EXISTS messages (
    message_id VARCHAR(64) PRIMARY KEY,
    session_id VARCHAR(64) NOT NULL,
    sender_type VARCHAR(16) NOT NULL,
    payload_type VARCHAR(16) NOT NULL DEFAULT 'text',
    text TEXT,
    attachments JSONB,
    nlu_result JSONB,
    timestamp TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_session FOREIGN KEY (session_id) REFERENCES sessions(session_id) ON DELETE CASCADE
);

-- 消息表索引
CREATE INDEX IF NOT EXISTS idx_messages_session ON messages(session_id);
CREATE INDEX IF NOT EXISTS idx_messages_timestamp ON messages(timestamp);
CREATE INDEX IF NOT EXISTS idx_messages_session_timestamp ON messages(session_id, timestamp);

-- 3. 上下文摘要表 (context_summaries)
CREATE TABLE IF NOT EXISTS context_summaries (
    summary_id VARCHAR(64) PRIMARY KEY,
    session_id VARCHAR(64) NOT NULL,
    summary_text TEXT NOT NULL,
    message_range_start INT NOT NULL,
    message_range_end INT NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_summary_session FOREIGN KEY (session_id) REFERENCES sessions(session_id) ON DELETE CASCADE
);

-- 上下文摘要表索引
CREATE INDEX IF NOT EXISTS idx_summaries_session ON context_summaries(session_id);
CREATE INDEX IF NOT EXISTS idx_summaries_created_at ON context_summaries(created_at);

-- 4. 会话快照表 (session_snapshots)
CREATE TABLE IF NOT EXISTS session_snapshots (
    snapshot_id VARCHAR(64) PRIMARY KEY,
    session_id VARCHAR(64) NOT NULL,
    snapshot_data JSONB NOT NULL,
    format VARCHAR(16) NOT NULL DEFAULT 'json',
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    created_by VARCHAR(64),
    CONSTRAINT fk_snapshot_session FOREIGN KEY (session_id) REFERENCES sessions(session_id) ON DELETE CASCADE
);

-- 会话快照表索引
CREATE INDEX IF NOT EXISTS idx_snapshots_session ON session_snapshots(session_id);
CREATE INDEX IF NOT EXISTS idx_snapshots_created_at ON session_snapshots(created_at);

-- 5. 会话状态历史表 (session_state_history)
CREATE TABLE IF NOT EXISTS session_state_history (
    history_id BIGSERIAL PRIMARY KEY,
    session_id VARCHAR(64) NOT NULL,
    old_status VARCHAR(32),
    new_status VARCHAR(32) NOT NULL,
    changed_by VARCHAR(64),
    reason TEXT,
    metadata JSONB,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_history_session FOREIGN KEY (session_id) REFERENCES sessions(session_id) ON DELETE CASCADE
);

-- 会话状态历史表索引
CREATE INDEX IF NOT EXISTS idx_state_history_session ON session_state_history(session_id);
CREATE INDEX IF NOT EXISTS idx_state_history_created_at ON session_state_history(created_at);
CREATE INDEX IF NOT EXISTS idx_state_history_status ON session_state_history(new_status);

-- 完成提示
DO $$
BEGIN
    RAISE NOTICE '数据库表创建完成!';
    RAISE NOTICE '已创建表: sessions, messages, context_summaries, session_snapshots, session_state_history';
END $$;
