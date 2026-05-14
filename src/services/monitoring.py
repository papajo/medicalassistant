"""Monitoring and observability service."""

import time
import logging
from typing import Dict, List, Optional
from datetime import datetime, timedelta
from dataclasses import dataclass, field
import uuid

logger = logging.getLogger(__name__)


@dataclass
class Metric:
    """Metric data point."""
    name: str
    value: float
    timestamp: datetime
    tags: Dict[str, str] = field(default_factory=dict)


@dataclass
class Alert:
    """Alert configuration."""
    name: str
    metric: str
    condition: str  # "gt", "lt", "eq"
    threshold: float
    severity: str   # "critical", "warning", "info"
    enabled: bool = True


@dataclass
class HealthCheckResult:
    """Health check result."""
    component: str
    status: str  # "healthy", "degraded", "unhealthy"
    latency_ms: Optional[float] = None
    message: Optional[str] = None
    timestamp: datetime = field(default_factory=datetime.now)


class MonitoringService:
    """Monitoring and observability service."""

    def __init__(self):
        self._metrics: List[Metric] = []
        self._alerts: Dict[str, Alert] = {}
        self._health_checks: Dict[str, HealthCheckResult] = {}
        self._alert_history: List[Dict] = []

    def record_metric(self, name: str, value: float, tags: Optional[Dict] = None):
        """Record a metric value."""
        metric = Metric(
            name=name,
            value=value,
            timestamp=datetime.now(),
            tags=tags or {}
        )
        self._metrics.append(metric)
        
        # Check alerts
        self._check_alerts(name, value)

    def get_metrics(
        self,
        name: Optional[str] = None,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
        limit: int = 100
    ) -> List[Dict]:
        """Query metrics."""
        results = self._metrics
        
        if name:
            results = [m for m in results if m.name == name]
        
        if start_time:
            results = [m for m in results if m.timestamp >= start_time]
        
        if end_time:
            results = [m for m in results if m.timestamp <= end_time]
        
        return [
            {
                "name": m.name,
                "value": m.value,
                "timestamp": m.timestamp.isoformat(),
                "tags": m.tags
            }
            for m in results[-limit:]
        ]

    def register_alert(self, alert: Alert):
        """Register an alert."""
        self._alerts[alert.name] = alert
        logger.info(f"Registered alert: {alert.name} ({alert.severity})")

    def _check_alerts(self, metric_name: str, value: float):
        """Check if metric triggers any alerts."""
        for name, alert in self._alerts.items():
            if not alert.enabled:
                continue
            
            if alert.metric != metric_name:
                continue
            
            triggered = False
            if alert.condition == "gt" and value > alert.threshold:
                triggered = True
            elif alert.condition == "lt" and value < alert.threshold:
                triggered = True
            elif alert.condition == "eq" and value == alert.threshold:
                triggered = True
            
            if triggered:
                self._trigger_alert(alert, value)

    def _trigger_alert(self, alert: Alert, value: float):
        """Trigger an alert."""
        alert_event = {
            "alert_name": alert.name,
            "metric": alert.metric,
            "value": value,
            "threshold": alert.threshold,
            "severity": alert.severity,
            "timestamp": datetime.now().isoformat()
        }
        self._alert_history.append(alert_event)
        logger.warning(f"ALERT [{alert.severity}]: {alert.name} - {alert.metric}={value} (threshold: {alert.threshold})")

    def get_alerts(self, limit: int = 50) -> List[Dict]:
        """Get alert history."""
        return self._alert_history[-limit:]

    def run_health_check(
        self,
        component: str,
        check_func
    ) -> HealthCheckResult:
        """Run a health check."""
        start = time.time()
        
        try:
            result = check_func()
            latency = (time.time() - start) * 1000
            
            if result:
                status = "healthy"
            else:
                status = "degraded"
            
            health_result = HealthCheckResult(
                component=component,
                status=status,
                latency_ms=latency
            )
            
        except Exception as e:
            latency = (time.time() - start) * 1000
            health_result = HealthCheckResult(
                component=component,
                status="unhealthy",
                latency_ms=latency,
                message=str(e)
            )
        
        self._health_checks[component] = health_result
        return health_result

    def get_health_status(self) -> Dict:
        """Get overall health status."""
        if not self._health_checks:
            return {"status": "unknown", "components": {}}
        
        statuses = [h.status for h in self._health_checks.values()]
        
        if all(s == "healthy" for s in statuses):
            overall = "healthy"
        elif any(s == "unhealthy" for s in statuses):
            overall = "unhealthy"
        else:
            overall = "degraded"
        
        return {
            "status": overall,
            "timestamp": datetime.now().isoformat(),
            "components": {
                name: {
                    "status": h.status,
                    "latency_ms": h.latency_ms,
                    "message": h.message
                }
                for name, h in self._health_checks.items()
            }
        }

    def get_statistics(self) -> Dict:
        """Get aggregated statistics."""
        if not self._metrics:
            return {"total_metrics": 0}
        
        # Group by name
        by_name: Dict[str, List[float]] = {}
        for m in self._metrics:
            if m.name not in by_name:
                by_name[m.name] = []
            by_name[m.name].append(m.value)
        
        stats = {"total_metrics": len(self._metrics)}
        
        for name, values in by_name.items():
            stats[name] = {
                "count": len(values),
                "min": min(values),
                "max": max(values),
                "avg": sum(values) / len(values),
                "latest": values[-1]
            }
        
        return stats


# Default alert configurations
DEFAULT_ALERTS = [
    Alert(
        name="api_availability",
        metric="api.availability",
        condition="lt",
        threshold=99.5,
        severity="critical"
    ),
    Alert(
        name="p95_latency",
        metric="api.latency.p95",
        condition="gt",
        threshold=30000,  # 30 seconds
        severity="warning"
    ),
    Alert(
        name="error_rate",
        metric="api.error_rate",
        condition="gt",
        threshold=0.05,  # 5%
        severity="critical"
    ),
    Alert(
        name="bedrock_cost",
        metric="cost.bedrock",
        condition="gt",
        threshold=100.0,
        severity="warning"
    ),
]


# Global monitoring service
monitoring_service = MonitoringService()

# Register default alerts
for alert in DEFAULT_ALERTS:
    monitoring_service.register_alert(alert)
