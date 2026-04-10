"""
FlowLens AI - Structured Data Models
All agents communicate through these deterministic data structures
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any
from datetime import datetime
from enum import Enum


class AnomalyStatus(Enum):
    NORMAL = "NORMAL"
    ANOMALY = "ANOMALY"
    ERROR = "ERROR"


class SeverityLevel(Enum):
    LOW = "LOW"
    MODERATE = "MODERATE"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


class UserDecision(Enum):
    PERMIT = "PERMIT"
    IGNORE = "IGNORE"
    TIMEOUT = "TIMEOUT"
    UNKNOWN = "UNKNOWN"


class FixStatus(Enum):
    SUCCESS = "SUCCESS"
    FAILED = "FAILED"
    SKIPPED = "SKIPPED"
    PENDING = "PENDING"


@dataclass
class SystemMetrics:
    """Raw system metrics at a point in time"""
    cpu: float
    memory: float
    disk: float
    network: float
    timestamp: datetime = field(default_factory=datetime.now)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "cpu": self.cpu,
            "memory": self.memory,
            "disk": self.disk,
            "network": self.network,
            "timestamp": self.timestamp.isoformat()
        }


@dataclass
class DetectionResult:
    """Output from Detection Agent"""
    is_anomaly: bool
    confidence: float  # -1.0 to 1.0 (lower = more anomalous)
    status: AnomalyStatus
    severity: SeverityLevel
    metrics: SystemMetrics
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "is_anomaly": self.is_anomaly,
            "confidence": self.confidence,
            "status": self.status.value,
            "severity": self.severity.value,
            "metrics": self.metrics.to_dict()
        }


@dataclass
class Explanation:
    """Output from Explanation Agent - Rule-based, deterministic"""
    problem: str
    impact: str
    affected_resources: List[str]
    evidence: Dict[str, Any]  # Metric values that support this explanation
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "problem": self.problem,
            "impact": self.impact,
            "affected_resources": self.affected_resources,
            "evidence": self.evidence
        }


@dataclass
class RootCause:
    """Output from Root Cause Agent - Logical inference with evidence"""
    cause: str
    reasoning: str  # Step-by-step logical reasoning
    contributing_factors: List[str]
    confidence: float  # 0.0 to 1.0
    evidence_chain: List[str]  # Chain of evidence supporting this conclusion
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "cause": self.cause,
            "reasoning": self.reasoning,
            "contributing_factors": self.contributing_factors,
            "confidence": self.confidence,
            "evidence_chain": self.evidence_chain
        }


@dataclass
class FixAction:
    """Proposed or executed fix action"""
    action_name: str
    description: str
    target_resource: str
    expected_impact: str
    risk_level: SeverityLevel
    command: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "action_name": self.action_name,
            "description": self.description,
            "target_resource": self.target_resource,
            "expected_impact": self.expected_impact,
            "risk_level": self.risk_level.value,
            "command": self.command
        }


@dataclass
class FixResult:
    """Output from Fix Agent"""
    status: FixStatus
    actions_taken: List[FixAction]
    message: str
    metrics_before: Optional[SystemMetrics] = None
    metrics_after: Optional[SystemMetrics] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "status": self.status.value,
            "actions_taken": [a.to_dict() for a in self.actions_taken],
            "message": self.message,
            "metrics_before": self.metrics_before.to_dict() if self.metrics_before else None,
            "metrics_after": self.metrics_after.to_dict() if self.metrics_after else None
        }


@dataclass
class AnomalyCase:
    """Complete anomaly case for decision and learning"""
    case_id: str
    timestamp: datetime
    detection: DetectionResult
    explanation: Optional[Explanation] = None
    root_cause: Optional[RootCause] = None
    proposed_fixes: List[FixAction] = field(default_factory=list)
    user_decision: UserDecision = UserDecision.UNKNOWN
    fix_result: Optional[FixResult] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "case_id": self.case_id,
            "timestamp": self.timestamp.isoformat(),
            "detection": self.detection.to_dict() if self.detection else None,
            "explanation": self.explanation.to_dict() if self.explanation else None,
            "root_cause": self.root_cause.to_dict() if self.root_cause else None,
            "proposed_fixes": [f.to_dict() for f in self.proposed_fixes],
            "user_decision": self.user_decision.value,
            "fix_result": self.fix_result.to_dict() if self.fix_result else None
        }
