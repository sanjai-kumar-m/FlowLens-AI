"""
Detection Agent - ML-based Anomaly Detection
Responsibility: Detect anomalies using trained ML models
Output: DetectionResult with confidence score and severity
"""

from core.agent_base import BaseAgent
from core.models import (
    DetectionResult, SystemMetrics, AnomalyStatus, SeverityLevel
)
from ml.predict import predict_values
import logging

logger = logging.getLogger(__name__)


class DetectionAgent(BaseAgent):
    """
    Detection Agent uses Isolation Forest ML model to detect anomalies.
    Deterministic output based on model prediction and adaptive thresholds.
    """
    
    def __init__(self):
        super().__init__("DetectionAgent")
        
        # Adaptive thresholds (can be tuned based on system behavior)
        self.anomaly_score_threshold = -0.12
        self.critical_memory_threshold = 92.0
        self.critical_disk_threshold = 97.0
        self.critical_cpu_threshold = 92.0
    
    def execute(self, input_data: SystemMetrics) -> DetectionResult:
        """
        Detect anomaly using ML model and rule-based thresholds.
        
        Logic:
        1. Get ML prediction score
        2. Check if model flags as anomaly
        3. Apply adaptive threshold logic
        4. Determine severity level
        5. Return structured DetectionResult
        """
        self.logger.info(f"Analyzing metrics: CPU={input_data.cpu}%, Memory={input_data.memory}%, Disk={input_data.disk}%")
        
        # Step 1: Get ML prediction
        prediction = predict_values(
            input_data.cpu,
            input_data.memory,
            input_data.disk,
            input_data.network
        )
        
        score = prediction["score"]
        model_says_anomaly = (prediction["status"] == "ANOMALY")
        
        # Step 2: Apply deterministic threshold logic
        is_significant_deviation = score < self.anomaly_score_threshold
        is_critical_usage = (
            input_data.memory > self.critical_memory_threshold or
            input_data.disk > self.critical_disk_threshold or
            input_data.cpu > self.critical_cpu_threshold
        )
        
        # Step 3: Final anomaly decision (both conditions must be met)
        is_anomaly = model_says_anomaly and (is_significant_deviation or is_critical_usage)
        
        # Step 4: Determine severity level (deterministic rules)
        severity = self._calculate_severity(
            input_data.cpu,
            input_data.memory,
            input_data.disk,
            score
        )
        
        # Step 5: Create DetectionResult
        status = AnomalyStatus.ANOMALY if is_anomaly else AnomalyStatus.NORMAL
        
        result = DetectionResult(
            is_anomaly=is_anomaly,
            confidence=score,
            status=status,
            severity=severity,
            metrics=input_data
        )
        
        self.logger.info(f"Detection result: {status.value}, severity={severity.value}, score={score:.4f}")
        return result
    
    def _calculate_severity(
        self,
        cpu: float,
        memory: float,
        disk: float,
        score: float
    ) -> SeverityLevel:
        """
        Calculate severity level using HYBRID logic.
        
        Hybrid Approach:
        1. Weighted scoring system (not just max threshold)
        2. Considers COMBINED impact of multiple metrics
        3. Detects resource pressure patterns
        4. Accounts for compound degradation
        
        Logic Flow:
        - Calculate weighted severity score
        - Check for compound resource pressure
        - Apply escalation rules for critical thresholds
        - Return appropriate severity level
        """
        
        # Step 1: Calculate individual metric severity scores (0-100)
        cpu_score = self._metric_severity_score(cpu, thresholds=(70, 85, 95))
        memory_score = self._metric_severity_score(memory, thresholds=(75, 85, 92))
        disk_score = self._metric_severity_score(disk, thresholds=(80, 88, 95))
        
        # Step 2: Calculate weighted composite score
        # Memory has highest weight (most impactful), then disk, then CPU
        weighted_score = (
            memory_score * 0.45 +  # Memory: 45% weight
            disk_score * 0.35 +    # Disk: 35% weight
            cpu_score * 0.20       # CPU: 20% weight
        )
        
        # Step 3: Check for compound resource pressure
        # Multiple elevated metrics = higher severity than single metric
        elevated_count = sum([
            memory_score > 50,
            disk_score > 50,
            cpu_score > 50
        ])
        
        # Apply compound pressure multiplier
        if elevated_count >= 3:
            # All three resources under pressure - escalate
            weighted_score = min(100, weighted_score * 1.3)
        elif elevated_count >= 2:
            # Two resources under pressure - moderate escalation
            weighted_score = min(100, weighted_score * 1.15)
        
        # Step 4: Apply ML anomaly score influence
        # More negative score = more anomalous = higher severity
        if score < -0.15:
            weighted_score = min(100, weighted_score * 1.2)
        elif score < -0.12:
            weighted_score = min(100, weighted_score * 1.1)
        
        # Step 5: Critical threshold overrides (immediate escalation)
        if memory > 97 or disk > 98:
            return SeverityLevel.CRITICAL
        
        # Step 6: Determine severity from weighted score
        if weighted_score >= 75:
            return SeverityLevel.CRITICAL
        elif weighted_score >= 55:
            return SeverityLevel.HIGH
        elif weighted_score >= 35:
            return SeverityLevel.MODERATE
        else:
            return SeverityLevel.LOW
    
    def _metric_severity_score(self, value: float, thresholds: tuple) -> float:
        """
        Convert metric value to severity score (0-100).
        
        Args:
            value: Current metric value (0-100)
            thresholds: (low, medium, high) threshold tuple
        
        Returns:
            Severity score from 0 (normal) to 100 (critical)
        """
        low_thresh, med_thresh, high_thresh = thresholds
        
        if value >= high_thresh:
            # Critical range: 76-100
            return 76 + min(24, (value - high_thresh) / (100 - high_thresh) * 24)
        elif value >= med_thresh:
            # High range: 51-75
            return 51 + (value - med_thresh) / (high_thresh - med_thresh) * 24
        elif value >= low_thresh:
            # Moderate range: 26-50
            return 26 + (value - low_thresh) / (med_thresh - low_thresh) * 24
        else:
            # Normal range: 0-25
            return max(0, (value / low_thresh) * 25)
