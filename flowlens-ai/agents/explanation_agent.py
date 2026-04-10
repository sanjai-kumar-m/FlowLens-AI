"""
Explanation Agent - Rule-based Anomaly Explanation
Responsibility: Map metrics to specific problems with evidence
Output: Explanation with problem, impact, and supporting evidence
"""

from core.agent_base import BaseAgent
from core.models import Explanation, DetectionResult, SeverityLevel
from typing import List, Dict, Any
import logging

logger = logging.getLogger(__name__)


# Deterministic rule mappings
PROBLEM_RULES = {
    "memory": {
        "critical": {
            "threshold": 95,
            "problem": "Critical memory exhaustion",
            "impact": "System instability, application crashes, potential data loss"
        },
        "high": {
            "threshold": 90,
            "problem": "High memory consumption",
            "impact": "Reduced system performance, application slowdown"
        },
        "moderate": {
            "threshold": 85,
            "problem": "Elevated memory usage",
            "impact": "Minor performance degradation"
        }
    },
    "cpu": {
        "critical": {
            "threshold": 95,
            "problem": "CPU saturation",
            "impact": "System unresponsive, process timeouts, potential freeze"
        },
        "high": {
            "threshold": 90,
            "problem": "High CPU utilization",
            "impact": "Slow application response, increased latency"
        },
        "moderate": {
            "threshold": 80,
            "problem": "Elevated CPU usage",
            "impact": "Slight performance impact"
        }
    },
    "disk": {
        "critical": {
            "threshold": 98,
            "problem": "Critical disk space exhaustion",
            "impact": "System failure, unable to write data, potential corruption"
        },
        "high": {
            "threshold": 95,
            "problem": "Very low disk space",
            "impact": "Limited file operations, potential system errors"
        },
        "moderate": {
            "threshold": 90,
            "problem": "Low disk space",
            "impact": "Storage constraints, limited operations"
        }
    }
}


class ExplanationAgent(BaseAgent):
    """
    Explanation Agent uses rule-based mapping to explain anomalies.
    Deterministic: Same metrics always produce same explanation.
    """
    
    def __init__(self):
        super().__init__("ExplanationAgent")
    
    def execute(self, input_data: DetectionResult) -> Explanation:
        """
        Generate explanation based on detected anomaly.
        
        Logic:
        1. Extract metrics from detection result
        2. Apply rule-based mapping to identify problems
        3. Collect evidence (actual metric values)
        4. Determine affected resources
        5. Return structured Explanation
        """
        self.logger.info(f"Generating explanation for {input_data.status.value} anomaly")
        
        metrics = input_data.metrics
        problems = []
        impacts = []
        affected_resources = []
        evidence = {}
        
        # Step 1: Analyze each metric against deterministic rules
        self._analyze_metric(
            "memory", metrics.memory, input_data.severity,
            problems, impacts, affected_resources, evidence
        )
        
        self._analyze_metric(
            "cpu", metrics.cpu, input_data.severity,
            problems, impacts, affected_resources, evidence
        )
        
        self._analyze_metric(
            "disk", metrics.disk, input_data.severity,
            problems, impacts, affected_resources, evidence
        )
        
        # Step 2: Build explanation strings
        problem_text = self._build_problem_statement(problems, input_data.severity)
        impact_text = self._build_impact_statement(impacts, input_data.severity)
        
        # Step 3: Add detection confidence as evidence
        evidence["anomaly_score"] = input_data.confidence
        evidence["severity_level"] = input_data.severity.value
        
        explanation = Explanation(
            problem=problem_text,
            impact=impact_text,
            affected_resources=affected_resources,
            evidence=evidence
        )
        
        self.logger.info(f"Explanation generated: {len(problems)} problems identified")
        return explanation
    
    def _analyze_metric(
        self,
        metric_name: str,
        value: float,
        severity: SeverityLevel,
        problems: List[str],
        impacts: List[str],
        affected_resources: List[str],
        evidence: Dict[str, Any]
    ):
        """Analyze a single metric against rule thresholds"""
        
        rules = PROBLEM_RULES.get(metric_name, {})
        
        # Determine which threshold level applies
        if value >= rules.get("critical", {}).get("threshold", 999):
            level = "critical"
        elif value >= rules.get("high", {}).get("threshold", 999):
            level = "high"
        elif value >= rules.get("moderate", {}).get("threshold", 999):
            level = "moderate"
        else:
            return  # Below threshold, no problem
        
        rule = rules[level]
        
        # Add to problems and impacts
        problems.append(f"{rule['problem']} ({value:.1f}%)")
        impacts.append(rule['impact'])
        
        # Add to affected resources
        resource_map = {
            "memory": "RAM/Memory",
            "cpu": "CPU/Processor",
            "disk": "Disk/Storage"
        }
        affected_resources.append(resource_map.get(metric_name, metric_name))
        
        # Add evidence
        evidence[f"{metric_name}_usage"] = value
        evidence[f"{metric_name}_threshold"] = rule["threshold"]
        evidence[f"{metric_name}_severity"] = level
    
    def _build_problem_statement(self, problems: List[str], severity: SeverityLevel) -> str:
        """Build clear problem statement"""
        if not problems:
            return "Anomalous system behavior detected"
        
        severity_prefix = {
            SeverityLevel.CRITICAL: "🔴 CRITICAL: ",
            SeverityLevel.HIGH: "🟠 HIGH: ",
            SeverityLevel.MODERATE: "🟡 MODERATE: ",
            SeverityLevel.LOW: "🟢 LOW: "
        }
        
        prefix = severity_prefix.get(severity, "")
        return prefix + "; ".join(problems)
    
    def _build_impact_statement(self, impacts: List[str], severity: SeverityLevel) -> str:
        """Build impact statement"""
        if not impacts:
            return "Potential system performance impact"
        
        return "Combined impact: " + "; ".join(impacts)
