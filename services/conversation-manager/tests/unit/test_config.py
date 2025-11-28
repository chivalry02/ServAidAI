"""配置管理单元测试"""

import pytest
from conversation_manager.core.config import Settings, get_settings


def test_settings_default_values():
    """测试配置默认值"""
    settings = Settings(
        DATABASE_URL="postgresql://test:test@localhost/test",
        DEEPSEEK_API_BASE="http://localhost:8000",
        DEEPSEEK_API_KEY="test-key"
    )
    
    assert settings.APP_NAME == "conversation-manager"
    assert settings.APP_VERSION == "1.0.0"
    assert settings.MAX_CONTEXT_MESSAGES == 20
    assert settings.SUMMARY_THRESHOLD == 15
    assert settings.SESSION_TIMEOUT_MINUTES == 30


def test_settings_custom_values():
    """测试自定义配置值"""
    settings = Settings(
        DATABASE_URL="postgresql://custom:custom@localhost/custom",
        DEEPSEEK_API_BASE="http://custom:9000",
        DEEPSEEK_API_KEY="custom-key",
        MAX_CONTEXT_MESSAGES=30,
        SESSION_TIMEOUT_MINUTES=60
    )
    
    assert settings.MAX_CONTEXT_MESSAGES == 30
    assert settings.SESSION_TIMEOUT_MINUTES == 60
