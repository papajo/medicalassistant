"""Tests for monitoring service."""

import pytest
from datetime import datetime, timedelta


class TestMonitoringService:
    """Tests for MonitoringService."""

    @pytest.fixture
    def service(self):
        from src.services.monitoring import MonitoringService
        return MonitoringService()

    def test_record_metric(self, service):
        """Test recording a metric."""
        service.record_metric("test.metric", 1.0, {"env": "test"})
        
        metrics = service.get_metrics(name="test.metric")
        
        assert len(metrics) == 1
        assert metrics[0]["name"] == "test.metric"
        assert metrics[0]["value"] == 1.0

    def test_record_multiple_metrics(self, service):
        """Test recording multiple metrics."""
        for i in range(5):
            service.record_metric("test.counter", float(i))
        
        metrics = service.get_metrics(name="test.counter")
        
        assert len(metrics) == 5

    def test_get_metrics_with_time_filter(self, service):
        """Test filtering metrics by time."""
        service.record_metric("test.metric", 1.0)
        
        # Filter to past (should include)
        past = datetime.now() - timedelta(hours=1)
        metrics = service.get_metrics(start_time=past)
        
        assert len(metrics) >= 1

    def test_get_statistics(self, service):
        """Test getting statistics."""
        for i in range(10):
            service.record_metric("test.value", float(i))
        
        stats = service.get_statistics()
        
        assert "test.value" in stats
        assert stats["test.value"]["count"] == 10
        assert stats["test.value"]["min"] == 0.0
        assert stats["test.value"]["max"] == 9.0


class TestAlerting:
    """Tests for alerting system."""

    @pytest.fixture
    def service(self):
        from src.services.monitoring import MonitoringService, Alert
        return MonitoringService()

    def test_register_alert(self, service):
        """Test registering an alert."""
        from src.services.monitoring import Alert
        
        alert = Alert(
            name="test_alert",
            metric="test.metric",
            condition="gt",
            threshold=10.0,
            severity="warning"
        )
        
        service.register_alert(alert)
        
        assert "test_alert" in service._alerts

    def test_alert_triggers(self, service):
        """Test alert triggers on threshold."""
        from src.services.monitoring import Alert
        
        alert = Alert(
            name="high_value",
            metric="test.value",
            condition="gt",
            threshold=5.0,
            severity="warning"
        )
        service.register_alert(alert)
        
        # Trigger the alert
        service.record_metric("test.value", 10.0)
        
        alerts = service.get_alerts()
        
        assert len(alerts) >= 1
        assert any(a["alert_name"] == "high_value" for a in alerts)


class TestHealthChecks:
    """Tests for health checks."""

    @pytest.fixture
    def service(self):
        from src.services.monitoring import MonitoringService
        return MonitoringService()

    def test_run_health_check_success(self, service):
        """Test successful health check."""
        result = service.run_health_check("test_component", lambda: True)
        
        assert result.status == "healthy"
        assert result.component == "test_component"
        assert result.latency_ms is not None

    def test_run_health_check_failure(self, service):
        """Test failed health check."""
        result = service.run_health_check(
            "test_component", 
            lambda: (_ for _ in ()).throw(Exception("Test error"))
        )
        
        assert result.status == "unhealthy"
        assert result.message is not None

    def test_get_health_status(self, service):
        """Test getting overall health status."""
        service.run_health_check("component1", lambda: True)
        service.run_health_check("component2", lambda: True)
        
        status = service.get_health_status()
        
        assert status["status"] == "healthy"
        assert "component1" in status["components"]
        assert "component2" in status["components"]


class TestDefaultAlerts:
    """Tests for default alert configurations."""

    def test_default_alerts_registered(self):
        """Test default alerts are registered."""
        from src.services.monitoring import monitoring_service
        
        alert_names = list(monitoring_service._alerts.keys())
        
        assert "api_availability" in alert_names
        assert "p95_latency" in alert_names
        assert "error_rate" in alert_names
        assert "bedrock_cost" in alert_names
