import pytest
from fastapi.testclient import TestClient
from unittest.mock import AsyncMock, patch
from channel_gateway.main import app
from channel_gateway.models.domain import Channel

client = TestClient(app)

@pytest.fixture
def mock_api_key():
    return {"X-API-Key": "test-key"}

@pytest.fixture
def mock_components():
    with patch("channel_gateway.api.v1.routes.normalizer") as mock_norm, \
         patch("channel_gateway.api.v1.routes.deduplicator") as mock_dedup, \
         patch("channel_gateway.api.v1.routes.pii_masker") as mock_pii, \
         patch("channel_gateway.api.v1.routes.rate_limiter") as mock_rate, \
         patch("channel_gateway.api.v1.routes.identity_mapper") as mock_id, \
         patch("channel_gateway.api.v1.routes.nlu_client") as mock_nlu, \
         patch("channel_gateway.api.v1.routes.message_service") as mock_msg, \
         patch("channel_gateway.core.security.settings") as mock_settings:
        
        # Mock API Key validation
        mock_settings.API_KEYS = ["test-key"]
        mock_settings.API_KEY_HEADER = "X-API-Key"
        
        # Mock Normalizer
        mock_norm.normalize = AsyncMock()
        mock_norm.extract_identifiers.return_value = {"phone": "13800138000"}
        
        # Mock Identity Mapper
        mock_id.map_identity = AsyncMock(return_value="cust_123")
        mock_id.get_customer_by_channel_identity = AsyncMock(return_value=None)
        
        # Mock Rate Limiter
        mock_rate.check_rate_limit = AsyncMock(return_value=True)
        
        # Mock Deduplicator
        mock_dedup.is_duplicate = AsyncMock(return_value=(False, None))
        mock_dedup.mark_as_processed = AsyncMock()
        
        # Mock PII Masker
        mock_pii.mask_message.return_value = ("masked message", {})
        
        # Mock NLU Client
        mock_nlu.call_nlu = AsyncMock(return_value={"reply": "Hello", "confidence": 0.9})
        
        # Mock Message Service
        mock_msg.save_message = AsyncMock()
        mock_msg.get_message = AsyncMock(return_value={
            "event_id": "evt_123",
            "session_id": "sess_123",
            "customer_id": "cust_123",
            "channel": "webchat",
            "timestamp": "2023-01-01T00:00:00",
            "message_type": "text",
            "payload": {"text": "hello"},
            "created_at": "2023-01-01T00:00:00"
        })
        mock_msg.get_session_messages = AsyncMock(return_value=[])
        
        yield {
            "normalizer": mock_norm,
            "deduplicator": mock_dedup,
            "pii_masker": mock_pii,
            "rate_limiter": mock_rate,
            "identity_mapper": mock_id,
            "nlu_client": mock_nlu,
            "message_service": mock_msg
        }

def test_receive_message(mock_components, mock_api_key):
    payload = {
        "session_id": "sess_123",
        "user_id": "user_123",
        "message": "hello",
        "timestamp": "2023-01-01T00:00:00"
    }
    
    # Mock normalizer return value needs to be set on the instance
    from channel_gateway.models.domain import StandardMessage, MessageType
    mock_components["normalizer"].normalize.return_value = StandardMessage(
        event_id="evt_123",
        session_id="sess_123",
        customer_id="cust_123",
        channel=Channel.WEBCHAT,
        message_type=MessageType.TEXT,
        payload={"text": "hello"},
        created_at="2023-01-01T00:00:00"
    )

    response = client.post(
        "/api/v1/channels/webchat/messages",
        json=payload,
        headers=mock_api_key
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert data["reply"] == "Hello"

def test_get_message(mock_components, mock_api_key):
    response = client.get(
        "/api/v1/messages/evt_123",
        headers=mock_api_key
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["event_id"] == "evt_123"

def test_identity_map(mock_components, mock_api_key):
    payload = {
        "channel": "webchat",
        "user_id": "user_123",
        "identifiers": {"phone": "13800138000"}
    }
    
    response = client.post(
        "/api/v1/identity/map",
        json=payload,
        headers=mock_api_key
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["customer_id"] == "cust_123"
    assert data["created"] is True
