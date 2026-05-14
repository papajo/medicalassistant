"""Security utilities for API authentication and authorization."""

import os
import hashlib
import secrets
import uuid
from datetime import datetime, timedelta
from typing import Optional, Dict, List
from dataclasses import dataclass, field
import logging

logger = logging.getLogger(__name__)


@dataclass
class APIKey:
    """API Key model."""
    key_id: str
    key_hash: str
    name: str
    scopes: List[str]
    created_at: datetime
    expires_at: Optional[datetime] = None
    is_active: bool = True
    last_used: Optional[datetime] = None


class SecurityManager:
    """Manages API keys, authentication, and rate limiting."""

    def __init__(self):
        self._api_keys: Dict[str, APIKey] = {}
        self._rate_limits: Dict[str, Dict] = {}

    def generate_api_key(self, name: str, scopes: List[str], days_valid: int = 90) -> tuple[str, str]:
        """
        Generate a new API key.
        
        Returns:
            (plain_key, key_id) - Plain key for user, key_id for reference
        """
        # Generate random key
        plain_key = f"mdp_key_{secrets.token_urlsafe(32)}"
        
        # Generate key ID
        key_id = f"key_{uuid.uuid4().hex[:12]}"
        
        # Hash the key for storage
        key_hash = hashlib.sha256(plain_key.encode()).hexdigest()
        
        # Calculate expiration
        expires_at = datetime.now() + timedelta(days=days_valid) if days_valid else None
        
        # Store the key
        self._api_keys[key_id] = APIKey(
            key_id=key_id,
            key_hash=key_hash,
            name=name,
            scopes=scopes,
            created_at=datetime.now(),
            expires_at=expires_at
        )
        
        logger.info(f"Generated API key: {key_id} for {name}")
        
        return plain_key, key_id

    def verify_api_key(self, plain_key: str) -> Optional[str]:
        """
        Verify an API key and return key_id if valid.
        
        Args:
            plain_key: The plain API key to verify
            
        Returns:
            key_id if valid, None otherwise
        """
        # Hash the provided key
        key_hash = hashlib.sha256(plain_key.encode()).hexdigest()
        
        # Find matching key
        for key_id, api_key in self._api_keys.items():
            if api_key.key_hash == key_hash:
                # Check if active
                if not api_key.is_active:
                    logger.warning(f"Inactive key used: {key_id}")
                    return None
                
                # Check expiration
                if api_key.expires_at and api_key.expires_at < datetime.now():
                    logger.warning(f"Expired key used: {key_id}")
                    return None
                
                # Update last used
                api_key.last_used = datetime.now()
                
                logger.info(f"Valid key authenticated: {key_id}")
                return key_id
        
        return None

    def revoke_api_key(self, key_id: str) -> bool:
        """Revoke an API key."""
        if key_id in self._api_keys:
            self._api_keys[key_id].is_active = False
            logger.info(f"Revoked API key: {key_id}")
            return True
        return False

    def get_key_info(self, key_id: str) -> Optional[Dict]:
        """Get key information (without the key)."""
        if key_id not in self._api_keys:
            return None
        
        key = self._api_keys[key_id]
        return {
            "key_id": key.key_id,
            "name": key.name,
            "scopes": key.scopes,
            "created_at": key.created_at.isoformat(),
            "expires_at": key.expires_at.isoformat() if key.expires_at else None,
            "is_active": key.is_active,
            "last_used": key.last_used.isoformat() if key.last_used else None
        }

    def check_rate_limit(self, key_id: str, limit: int = 100, window_seconds: int = 60) -> bool:
        """
        Check if request is within rate limit.
        
        Args:
            key_id: The key to check
            limit: Maximum requests per window
            window_seconds: Time window in seconds
            
        Returns:
            True if within limit, False if exceeded
        """
        now = datetime.now()
        
        if key_id not in self._rate_limits:
            self._rate_limits[key_id] = {"count": 1, "window_start": now}
            return True
        
        rate_data = self._rate_limits[key_id]
        
        # Check if window has expired
        elapsed = (now - rate_data["window_start"]).total_seconds()
        
        if elapsed > window_seconds:
            # Reset window
            rate_data["count"] = 1
            rate_data["window_start"] = now
            return True
        
        # Check limit
        if rate_data["count"] >= limit:
            logger.warning(f"Rate limit exceeded for key: {key_id}")
            return False
        
        # Increment count
        rate_data["count"] += 1
        return True

    def has_scope(self, key_id: str, required_scope: str) -> bool:
        """Check if key has required scope."""
        if key_id not in self._api_keys:
            return False
        
        key = self._api_keys[key_id]
        return required_scope in key.scopes or "admin" in key.scopes


# Global security manager
security_manager = SecurityManager()


# HIPAA Compliance Utilities

class AuditLogger:
    """Immutable audit logging for HIPAA compliance."""

    def __init__(self):
        self._logs: List[Dict] = []

    def log_event(
        self,
        event_type: str,
        user_id: Optional[str] = None,
        resource_type: Optional[str] = None,
        resource_id: Optional[str] = None,
        action: str = "unknown",
        result: str = "unknown",
        ip_address: Optional[str] = None,
        metadata: Optional[Dict] = None
    ):
        """Log an audit event (immutable - cannot be modified after creation)."""
        # Create immutable log entry
        log_entry = {
            # Immutable fields
            "event_id": uuid.uuid4().hex[:16],
            "timestamp": datetime.now().isoformat(),
            "event_type": event_type,
            
            # Request context
            "user_id": user_id,
            "resource_type": resource_type,
            "resource_id": resource_id,
            "action": action,
            "result": result,
            "ip_address": ip_address,
            
            # Additional metadata (frozen at creation)
            "metadata": metadata or {}
        }
        
        # Store (in production, use append-only storage)
        self._logs.append(log_entry)
        
        logger.info(f"Audit: {event_type} - {action} - {result}")

    def get_logs(
        self,
        user_id: Optional[str] = None,
        resource_type: Optional[str] = None,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
        limit: int = 100
    ) -> List[Dict]:
        """Query audit logs with filters."""
        results = self._logs
        
        if user_id:
            results = [l for l in results if l.get("user_id") == user_id]
        
        if resource_type:
            results = [l for l in results if l.get("resource_type") == resource_type]
        
        if start_time:
            start_iso = start_time.isoformat()
            results = [l for l in results if l.get("timestamp", "") >= start_iso]
        
        if end_time:
            end_iso = end_time.isoformat()
            results = [l for l in results if l.get("timestamp", "") <= end_iso]
        
        return results[-limit:]

    def export_logs(self, start_time: Optional[datetime] = None) -> List[Dict]:
        """Export logs for compliance reporting."""
        if start_time:
            start_iso = start_time.isoformat()
            return [l for l in self._logs if l.get("timestamp", "") >= start_iso]
        return self._logs.copy()


# Global audit logger
audit_logger = AuditLogger()


# Security configuration

@dataclass
class SecurityConfig:
    """Security configuration settings."""
    rate_limit_requests: int = 100
    rate_limit_window_seconds: int = 60
    api_key_validity_days: int = 90
    require_https: bool = True
    allowed_ip_ranges: List[str] = field(default_factory=list)
    enable_audit_logging: bool = True
    session_timeout_minutes: int = 30


# Default security config
security_config = SecurityConfig()
