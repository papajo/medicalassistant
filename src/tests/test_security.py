"""Tests for security utilities."""

import pytest
from datetime import datetime, timedelta


class TestSecurityManager:
    """Tests for SecurityManager."""

    @pytest.fixture
    def manager(self):
        from src.utils.security import SecurityManager
        return SecurityManager()

    def test_generate_api_key(self, manager):
        """Test API key generation."""
        plain_key, key_id = manager.generate_api_key("test-user", ["read", "write"])
        
        assert plain_key.startswith("mdp_key_")
        assert key_id.startswith("key_")
        assert len(key_id) > 10  # key_ + at least 10 chars

    def test_verify_valid_key(self, manager):
        """Test verification of valid key."""
        plain_key, key_id = manager.generate_api_key("test-user", ["read"])
        
        verified_id = manager.verify_api_key(plain_key)
        
        assert verified_id == key_id

    def test_verify_invalid_key(self, manager):
        """Test verification of invalid key."""
        result = manager.verify_api_key("mdp_key_invalid123")
        
        assert result is None

    def test_revoke_api_key(self, manager):
        """Test revoking an API key."""
        plain_key, key_id = manager.generate_api_key("test-user", ["read"])
        
        result = manager.revoke_api_key(key_id)
        
        assert result is True
        
        verified = manager.verify_api_key(plain_key)
        assert verified is None

    def test_get_key_info(self, manager):
        """Test getting key information."""
        plain_key, key_id = manager.generate_api_key("test-user", ["read", "write"])
        
        info = manager.get_key_info(key_id)
        
        assert info is not None
        assert info["key_id"] == key_id
        assert info["name"] == "test-user"
        assert "read" in info["scopes"]
        assert info["is_active"] is True


class TestRateLimiting:
    """Tests for rate limiting."""

    @pytest.fixture
    def manager(self):
        from src.utils.security import SecurityManager
        return SecurityManager()

    def test_rate_limit_allows_first_requests(self, manager):
        """Test rate limit allows requests within limit."""
        key_id = "test_key"
        
        result = manager.check_rate_limit(key_id, limit=5, window_seconds=60)
        
        assert result is True

    def test_rate_limit_blocks_over_limit(self, manager):
        """Test rate limit blocks after exceeding."""
        key_id = "test_key"
        
        for _ in range(5):
            manager.check_rate_limit(key_id, limit=5, window_seconds=60)
        
        result = manager.check_rate_limit(key_id, limit=5, window_seconds=60)
        
        assert result is False


class TestScopeValidation:
    """Tests for scope validation."""

    @pytest.fixture
    def manager(self):
        from src.utils.security import SecurityManager
        return SecurityManager()

    def test_has_scope_exact_match(self, manager):
        """Test scope check with exact match."""
        plain_key, key_id = manager.generate_api_key("user", ["read", "write"])
        
        has_read = manager.has_scope(key_id, "read")
        
        assert has_read is True

    def test_has_scope_admin_override(self, manager):
        """Test admin scope grants all access."""
        plain_key, key_id = manager.generate_api_key("admin", ["admin"])
        
        has_read = manager.has_scope(key_id, "read")
        has_write = manager.has_scope(key_id, "write")
        
        assert has_read is True
        assert has_write is True


class TestAuditLogger:
    """Tests for audit logging."""

    @pytest.fixture
    def logger(self):
        from src.utils.security import AuditLogger
        return AuditLogger()

    def test_log_event(self, logger):
        """Test logging an event."""
        logger.log_event(
            event_type="api_access",
            user_id="user123",
            action="read",
            result="success"
        )
        
        logs = logger.get_logs()
        
        assert len(logs) == 1
        assert logs[0]["event_type"] == "api_access"
        assert logs[0]["user_id"] == "user123"

    def test_log_has_required_fields(self, logger):
        """Test log entry has required fields."""
        logger.log_event(event_type="test", action="action")
        
        logs = logger.get_logs()
        log = logs[0]
        
        assert "event_id" in log
        assert "timestamp" in log
        assert "event_type" in log

    def test_query_logs_by_user(self, logger):
        """Test querying logs by user."""
        logger.log_event("api_access", user_id="user1", action="read")
        logger.log_event("api_access", user_id="user2", action="write")
        logger.log_event("api_access", user_id="user1", action="delete")
        
        user1_logs = logger.get_logs(user_id="user1")
        
        assert len(user1_logs) == 2
