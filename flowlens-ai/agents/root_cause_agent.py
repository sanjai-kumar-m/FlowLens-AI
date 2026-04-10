"""
Root Cause Agent - Logical Inference Engine
Responsibility: Identify exact root cause using logical reasoning
Output: RootCause with reasoning chain and evidence
"""

from core.agent_base import BaseAgent
from core.models import RootCause, DetectionResult, Explanation, SeverityLevel
from typing import List
import logging

logger = logging.getLogger(__name__)


class RootCauseAgent(BaseAgent):
    """
    Root Cause Agent uses logical inference to determine exact cause.
    Uses correlation analysis, threshold reasoning, and system dependencies.
    Deterministic: Same inputs always produce same root cause.
    """
    
    def __init__(self):
        super().__init__("RootCauseAgent")
        
        # Known cause patterns with logical conditions
        self.cause_patterns = self._load_cause_patterns()
    
    def _load_cause_patterns(self) -> List[dict]:
        """Load deterministic cause patterns"""
        return [
            {
                "name": "Memory Leak",
                "conditions": {
                    "memory_min": 90,
                    "cpu_max": 70
                },
                "cause": "Probable memory leak in application(s)",
                "reasoning": "High memory usage without corresponding CPU activity suggests memory is being allocated but not freed",
                "factors": ["Long-running processes", "Application memory management issue"],
                "confidence": 0.85
            },
            {
                "name": "Resource Overload",
                "conditions": {
                    "memory_min": 85,
                    "cpu_min": 80
                },
                "cause": "System resource overload from heavy workloads",
                "reasoning": "Both CPU and memory are elevated, indicating active heavy processing",
                "factors": ["Multiple resource-intensive applications", "Heavy computational tasks"],
                "confidence": 0.90
            },
            {
                "name": "Disk Space Crisis",
                "conditions": {
                    "disk_min": 95
                },
                "cause": "Critical disk space exhaustion",
                "reasoning": "Disk usage above critical threshold limits system operations",
                "factors": ["Large file accumulation", "Log files not rotated", "Temporary files not cleaned"],
                "confidence": 0.95
            },
            {
                "name": "CPU Bottleneck",
                "conditions": {
                    "cpu_min": 90,
                    "memory_max": 80
                },
                "cause": "CPU processing bottleneck",
                "reasoning": "High CPU with normal memory indicates compute-intensive operations",
                "factors": ["Single-threaded heavy process", "Inefficient algorithm execution"],
                "confidence": 0.88
            },
            {
                "name": "Normal High Usage",
                "conditions": {
                    "memory_min": 80,
                    "memory_max": 90,
                    "cpu_max": 75,
                    "disk_max": 95
                },
                "cause": "Normal elevated system usage during active workload",
                "reasoning": "Metrics are elevated but within operational parameters for active usage",
                "factors": ["Normal application usage", "Expected workload pattern"],
                "confidence": 0.70
            }
        ]
    
    def execute(self, input_data: dict) -> RootCause:
        """
        Determine root cause using logical inference.
        
        Input: dict with 'detection' (DetectionResult) and 'explanation' (Explanation)
        Logic:
        1. Extract metrics and context
        2. Match against known cause patterns
        3. Build evidence chain
        4. Calculate confidence
        5. Return structured RootCause
        """
        detection = input_data["detection"]
        explanation = input_data.get("explanation")
        
        self.logger.info("Performing root cause analysis")
        
        metrics = detection.metrics
        
        # Step 1: Find matching cause pattern
        matched_pattern = self._match_pattern(metrics)
        
        # Step 2: Build evidence chain
        evidence_chain = self._build_evidence_chain(metrics, matched_pattern, detection)
        
        # Step 3: Calculate confidence based on evidence
        confidence = self._calculate_confidence(metrics, matched_pattern)
        
        # Step 4: Determine contributing factors
        factors = self._get_contributing_factors(metrics, matched_pattern)
        
        root_cause = RootCause(
            cause=matched_pattern["cause"],
            reasoning=matched_pattern["reasoning"],
            contributing_factors=factors,
            confidence=confidence,
            evidence_chain=evidence_chain
        )
        
        self.logger.info(f"Root cause identified: {matched_pattern['name']} (confidence: {confidence:.2f})")
        return root_cause
    
    def _match_pattern(self, metrics) -> dict:
        """Match metrics to most likely cause pattern"""
        best_match = None
        best_score = -1
        
        for pattern in self.cause_patterns:
            score = self._score_pattern(pattern, metrics)
            if score > best_score:
                best_score = score
                best_match = pattern
        
        return best_match or self.cause_patterns[-1]  # Fallback to last pattern
    
    def _score_pattern(self, pattern: dict, metrics) -> float:
        """Score how well a pattern matches current metrics"""
        conditions = pattern.get("conditions", {})
        score = 0.0
        matches = 0
        total = len(conditions)
        
        if total == 0:
            return 0.0
        
        # Check each condition
        if "memory_min" in conditions:
            if metrics.memory >= conditions["memory_min"]:
                matches += 1
            elif metrics.memory < conditions["memory_min"] - 10:
                return 0.0  # Way below, not a match
        
        if "memory_max" in conditions:
            if metrics.memory <= conditions["memory_max"]:
                matches += 1
            else:
                return 0.0
        
        if "cpu_min" in conditions:
            if metrics.cpu >= conditions["cpu_min"]:
                matches += 1
            elif metrics.cpu < conditions["cpu_min"] - 10:
                return 0.0
        
        if "cpu_max" in conditions:
            if metrics.cpu <= conditions["cpu_max"]:
                matches += 1
            else:
                return 0.0
        
        if "disk_min" in conditions:
            if metrics.disk >= conditions["disk_min"]:
                matches += 1
            elif metrics.disk < conditions["disk_min"] - 5:
                return 0.0
        
        if "disk_max" in conditions:
            if metrics.disk <= conditions["disk_max"]:
                matches += 1
            else:
                return 0.0
        
        score = matches / total
        return score
    
    def _build_evidence_chain(self, metrics, pattern: dict, detection) -> List[str]:
        """Build logical chain of evidence"""
        chain = []
        
        chain.append(f"Detection: ML model flagged anomaly with score {detection.confidence:.4f}")
        chain.append(f"Memory: {metrics.memory:.1f}% (threshold: {pattern['conditions'].get('memory_min', 'N/A')}%)")
        chain.append(f"CPU: {metrics.cpu:.1f}% (threshold: {pattern['conditions'].get('cpu_min', 'N/A')}%)")
        chain.append(f"Disk: {metrics.disk:.1f}% (threshold: {pattern['conditions'].get('disk_min', 'N/A')}%)")
        chain.append(f"Pattern matched: {pattern['name']}")
        chain.append(f"Logical reasoning: {pattern['reasoning']}")
        
        return chain
    
    def _calculate_confidence(self, metrics, pattern: dict) -> float:
        """Calculate confidence score based on evidence strength"""
        base_confidence = pattern.get("confidence", 0.5)
        
        # Adjust based on severity
        if metrics.memory > 95 or metrics.disk > 98 or metrics.cpu > 95:
            base_confidence = min(1.0, base_confidence + 0.1)
        
        return round(base_confidence, 2)
    
    def _get_contributing_factors(self, metrics, pattern: dict) -> List[str]:
        """Get contributing factors based on pattern"""
        return pattern.get("factors", ["Unknown factors"])
