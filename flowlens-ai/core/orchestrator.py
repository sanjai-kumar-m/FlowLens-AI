"""
FlowLens AI - Multi-Agent Orchestrator
Responsibility: Coordinate all agents in the production pipeline
Pipeline: Detection → Explanation → Root Cause → Decision → Fix
"""

import psutil
import time
import logging
from datetime import datetime
from typing import Optional

from core.models import (
    SystemMetrics, AnomalyCase, UserDecision, FixStatus
)
from agents.detection_agent import DetectionAgent
from agents.explanation_agent import ExplanationAgent
from agents.root_cause_agent import RootCauseAgent
from agents.fix_agent import FixAgent
from agents.decision_manager import DecisionManager
from engine.anomaly_logger import anomaly_logger

logger = logging.getLogger(__name__)


class FlowLensOrchestrator:
    """
    Production-grade multi-agent orchestrator.
    Coordinates the complete anomaly detection and resolution pipeline.
    """
    
    def __init__(self):
        # Initialize all agents
        self.detection_agent = DetectionAgent()
        self.explanation_agent = ExplanationAgent()
        self.root_cause_agent = RootCauseAgent()
        self.decision_manager = DecisionManager(response_timeout=60)
        self.fix_agent = FixAgent()
        
        self.last_alert_time = 0
        self.cooldown_period = 120  # seconds
        
        logger.info("FlowLens AI Orchestrator initialized")
    
    def run_monitoring_cycle(self):
        """
        Execute one complete monitoring cycle.
        
        Pipeline:
        1. Collect system metrics
        2. Detection Agent → Check for anomaly
        3. If anomaly detected:
           a. Explanation Agent → What happened
           b. Root Cause Agent → Why it happened
           c. Decision Manager → Ask user permission
           d. Fix Agent → Execute fix (if permitted)
           e. Log everything for learning
        """
        try:
            # Step 1: Collect metrics
            metrics = self._collect_metrics()
            logger.info(f"Metrics collected: CPU={metrics.cpu}%, Memory={metrics.memory}%, Disk={metrics.disk}%")
            
            # Step 2: Detection Agent
            detection_result = self.detection_agent.run(metrics)
            
            if not detection_result["success"]:
                logger.error(f"Detection failed: {detection_result['error']}")
                return
            
            detection = detection_result["result"]
            print(f"📊 Status: {detection.status.value} | CPU: {metrics.cpu}% | Memory: {metrics.memory}% | Disk: {metrics.disk}%")
            
            # Step 3: If anomaly, engage full pipeline
            if detection.is_anomaly:
                now = time.time()
                
                # Check cooldown
                if now - self.last_alert_time > self.cooldown_period:
                    self._handle_anomaly(detection, metrics)
                else:
                    logger.info("In cooldown period, skipping anomaly handling")
            
        except Exception as e:
            logger.error(f"Monitoring cycle failed: {str(e)}")
            print(f"❌ Error in monitoring cycle: {str(e)}")
    
    def _collect_metrics(self) -> SystemMetrics:
        """Collect current system metrics"""
        return SystemMetrics(
            cpu=psutil.cpu_percent(),
            memory=psutil.virtual_memory().percent,
            disk=psutil.disk_usage('C:\\').percent,
            network=psutil.net_io_counters().bytes_sent
        )
    
    def _handle_anomaly(self, detection, metrics):
        """Handle detected anomaly through full agent pipeline"""
        print(f"\n⚠️  Anomaly detected! Engaging multi-agent pipeline...")
        
        try:
            # Create anomaly case
            case_id = f"case_{int(time.time())}"
            case = AnomalyCase(
                case_id=case_id,
                timestamp=datetime.now(),
                detection=detection
            )
            
            # Step A: Explanation Agent
            print("🤖 Agent 2/5: Explanation Agent analyzing...")
            explanation_result = self.explanation_agent.run(detection)
            
            if explanation_result["success"]:
                case.explanation = explanation_result["result"]
                print(f"✅ Explanation: {case.explanation.problem}")
            else:
                logger.warning(f"Explanation failed: {explanation_result['error']}")
            
            # Step B: Root Cause Agent
            print("🤖 Agent 3/5: Root Cause Agent investigating...")
            root_cause_input = {
                "detection": detection,
                "explanation": case.explanation
            }
            root_cause_result = self.root_cause_agent.run(root_cause_input)
            
            if root_cause_result["success"]:
                case.root_cause = root_cause_result["result"]
                print(f"✅ Root Cause: {case.root_cause.cause}")
            else:
                logger.warning(f"Root cause analysis failed: {root_cause_result['error']}")
            
            # Step C: Generate proposed fixes
            case.proposed_fixes = self._generate_proposed_fixes(metrics)
            
            # Step D: Decision Manager (Ask user)
            print("🤖 Agent 4/5: Decision Manager requesting permission...")
            decision_result = self.decision_manager.run({"case": case})
            # Note: decision_result is the actual UserDecision, not wrapped in dict
            
            # The decision_manager.run returns UserDecision directly due to our implementation
            # We need to handle this properly
            case.user_decision = decision_result if isinstance(decision_result, UserDecision) else UserDecision.TIMEOUT
            
            print(f"✅ User Decision: {case.user_decision.value}")
            
            # Step E: Fix Agent (if permitted)
            print("🤖 Agent 5/5: Fix Agent executing...")
            fix_input = {
                "case": case,
                "permission": case.user_decision
            }
            fix_result = self.fix_agent.run(fix_input)
            
            if fix_result["success"]:
                case.fix_result = fix_result["result"]
                print(f"✅ Fix Status: {case.fix_result.status.value}")
                print(f"   Message: {case.fix_result.message}")
            else:
                logger.warning(f"Fix execution failed: {fix_result['error']}")
            
            # Step F: Log everything for learning
            self._log_anomaly_case(case, metrics)
            
            # Step G: Send confirmation
            self.decision_manager.send_confirmation(case)
            
            # Update cooldown
            self.last_alert_time = time.time()
            
            print(f"✅ Alert cycle completed (User: {case.user_decision.value})\n")
            
        except Exception as e:
            logger.error(f"Anomaly handling failed: {str(e)}")
            print(f"❌ Error handling anomaly: {str(e)}")
    
    def _generate_proposed_fixes(self, metrics) -> list:
        """Generate proposed fix actions based on metrics"""
        from core.models import FixAction, SeverityLevel
        
        fixes = []
        
        if metrics.memory > 85:
            fixes.append(FixAction(
                action_name="kill_chrome",
                description="Terminate Chrome processes to free memory",
                target_resource="Chrome browser",
                expected_impact="Free 500MB-2GB memory",
                risk_level=SeverityLevel.LOW
            ))
        
        if metrics.disk > 90:
            fixes.append(FixAction(
                action_name="clear_temp_files",
                description="Clear temporary files to free disk space",
                target_resource="Temp directories",
                expected_impact="Free 100MB-1GB disk space",
                risk_level=SeverityLevel.LOW
            ))
        
        return fixes
    
    def _log_anomaly_case(self, case: AnomalyCase, metrics: SystemMetrics):
        """Log anomaly case for learning"""
        try:
            anomaly_logger.log_anomaly(
                cpu=metrics.cpu,
                memory=metrics.memory,
                disk=metrics.disk,
                network=metrics.network,
                score=case.detection.confidence,
                user_response=case.user_decision.value,
                action_taken=case.fix_result.message if case.fix_result else "No action",
                success=case.fix_result.status.value if case.fix_result else "SKIPPED"
            )
        except Exception as e:
            logger.error(f"Failed to log anomaly case: {str(e)}")
