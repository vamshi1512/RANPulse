from __future__ import annotations

from enum import Enum


class UserRole(str, Enum):
    ADMIN = "admin"
    OPERATOR = "operator"
    OBSERVER = "observer"


class NodeEnvironment(str, Enum):
    PRODUCTION = "production"
    STAGING = "staging"
    LAB = "lab"


class NodeStatus(str, Enum):
    HEALTHY = "healthy"
    DEGRADED = "degraded"
    UNHEALTHY = "unhealthy"
    OFFLINE = "offline"


class NodePriority(str, Enum):
    CRITICAL = "critical"
    HIGH = "high"
    STANDARD = "standard"


class IncidentSeverity(str, Enum):
    WARNING = "warning"
    HIGH = "high"
    CRITICAL = "critical"


class IncidentStatus(str, Enum):
    OPEN = "open"
    ACKNOWLEDGED = "acknowledged"
    RESOLVED = "resolved"


class IncidentType(str, Enum):
    CONGESTION = "congestion"
    UNHEALTHY_NODE = "unhealthy_node"
    LATENCY_THRESHOLD = "latency_threshold"
    PACKET_LOSS_SPIKE = "packet_loss_spike"
    SCALE_FAILURE = "scale_failure"


class ActionType(str, Enum):
    SCALE_UP = "scale_up"
    SCALE_DOWN = "scale_down"
    REBALANCE = "rebalance"
    FAILOVER = "failover"
    POLICY_UPDATE = "policy_update"
    SCENARIO_START = "scenario_start"


class ActionOutcome(str, Enum):
    SUCCESS = "success"
    FAILED = "failed"
    SIMULATED = "simulated"


class ScenarioRunStatus(str, Enum):
    READY = "ready"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
