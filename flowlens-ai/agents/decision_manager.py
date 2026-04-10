"""
Decision Manager - User Approval Workflow
Responsibility: Handle user permission requests and decisions
Output: UserDecision and communication with user
"""

from core.agent_base import BaseAgent
from core.models import (
    UserDecision, AnomalyCase, DetectionResult, Explanation, 
    RootCause, FixAction, SeverityLevel
)
from mobile.telegram_agent import (
    send_action_request,
    wait_for_user_response,
    send_confirmation
)
import time
import logging

logger = logging.getLogger(__name__)


class DecisionManager(BaseAgent):
    """
    Decision Manager handles the complete user approval workflow.
    Manages communication, waits for response, and records decisions.
    """
    
    def __init__(self, response_timeout: int = 60):
        super().__init__("DecisionManager")
        self.response_timeout = response_timeout
    
    def execute(self, input_data: dict) -> UserDecision:
        """
        Manage user decision workflow.
        
        Input: dict with:
          - case: AnomalyCase (with detection, explanation, root_cause, proposed_fixes)
          
        Logic:
        1. Format decision request with all context
        2. Send to user via Telegram
        3. Wait for response (with timeout)
        4. Process response
        5. Return UserDecision
        """
        case = input_data["case"]
        
        self.logger.info(f"Initiating decision workflow for case {case.case_id}")
        
        # Step 1: Send permission request to user
        action_id = self._send_permission_request(case)
        
        if not action_id:
            self.logger.warning("Failed to send permission request")
            return UserDecision.TIMEOUT
        
        # Step 2: Wait for user response
        user_response = self._wait_for_response(action_id, case)
        
        # Step 3: Process and return decision
        self.logger.info(f"User decision: {user_response.value}")
        return user_response
    
    def _send_permission_request(self, case: AnomalyCase) -> str:
        """Send formatted permission request to user"""
        try:
            detection = case.detection
            metrics = detection.metrics
            
            # Build detailed message
            message = self._build_decision_message(case)
            
            # Send via Telegram with interactive buttons
            action_id = send_action_request(
                cpu=metrics.cpu,
                memory=metrics.memory,
                disk=metrics.disk,
                anomaly_score=detection.confidence
            )
            
            if action_id:
                # Send detailed explanation as follow-up
                self._send_detailed_explanation(case)
            
            return action_id
            
        except Exception as e:
            self.logger.error(f"Failed to send permission request: {str(e)}")
            return None
    
    def _build_decision_message(self, case: AnomalyCase) -> str:
        """Build clear decision request message"""
        detection = case.detection
        metrics = detection.metrics
        
        severity_emoji = {
            SeverityLevel.CRITICAL: "🔴",
            SeverityLevel.HIGH: "🟠",
            SeverityLevel.MODERATE: "🟡",
            SeverityLevel.LOW: "🟢"
        }
        
        emoji = severity_emoji.get(detection.severity, "⚪")
        
        message = f"""
{emoji} {detection.severity.value} ANOMALY DETECTED

📊 System Metrics:
• CPU: {metrics.cpu}%
• Memory: {metrics.memory}%
• Disk: {metrics.disk}%
• Confidence: {detection.confidence:.4f}

⏳ Response needed within {self.response_timeout} seconds

Reply with:
• PERMIT - Allow system to fix
• IGNORE - Skip this time
• STATUS - Show detailed analysis
"""
        return message
    
    def _send_detailed_explanation(self, case: AnomalyCase):
        """Send detailed analysis to user"""
        try:
            parts = []
            
            # Add explanation if available
            if case.explanation:
                parts.append(f"📋 Problem:\n{case.explanation.problem}")
                parts.append(f"💥 Impact:\n{case.explanation.impact}")
            
            # Add root cause if available
            if case.root_cause:
                parts.append(f"🔍 Root Cause:\n{case.root_cause.cause}")
                parts.append(f"📝 Reasoning:\n{case.root_cause.reasoning}")
            
            # Add proposed fixes
            if case.proposed_fixes:
                fix_list = "\n".join([f"• {f.action_name}: {f.description}" for f in case.proposed_fixes])
                parts.append(f"🔧 Proposed Actions:\n{fix_list}")
            
            detailed_msg = "\n\n".join(parts)
            
            # Send as follow-up message
            from mobile.telegram_agent import send_alert
            send_alert(detailed_msg)
            
        except Exception as e:
            self.logger.error(f"Failed to send detailed explanation: {str(e)}")
    
    def _wait_for_response(self, action_id: str, case: AnomalyCase) -> UserDecision:
        """Wait for user response with timeout"""
        try:
            response_str = wait_for_user_response(action_id, timeout=self.response_timeout)
            
            # Convert string response to UserDecision enum
            decision_map = {
                'PERMIT': UserDecision.PERMIT,
                'IGNORE': UserDecision.IGNORE,
                'STATUS': UserDecision.PERMIT,  # STATUS followed by permit
                'TIMEOUT': UserDecision.TIMEOUT
            }
            
            decision = decision_map.get(response_str, UserDecision.UNKNOWN)
            
            # If user asked for STATUS, send it and wait again
            if response_str == 'STATUS':
                self._send_status_report(case)
                response_str = wait_for_user_response(action_id, timeout=self.response_timeout)
                decision = decision_map.get(response_str, UserDecision.UNKNOWN)
            
            return decision
            
        except Exception as e:
            self.logger.error(f"Error waiting for response: {str(e)}")
            return UserDecision.TIMEOUT
    
    def _send_status_report(self, case: AnomalyCase):
        """Send detailed status report"""
        try:
            report = f"""
📊 DETAILED STATUS REPORT

Detection:
• Status: {case.detection.status.value}
• Severity: {case.detection.severity.value}
• Confidence: {case.detection.confidence:.4f}

Explanation:
{case.explanation.problem if case.explanation else 'N/A'}

Root Cause:
{case.root_cause.cause if case.root_cause else 'N/A'}

Recommended Actions:
{chr(10).join([f'• {f.action_name}' for f in case.proposed_fixes])}
"""
            from mobile.telegram_agent import send_alert
            send_alert(report)
        except Exception as e:
            self.logger.error(f"Failed to send status report: {str(e)}")
    
    def send_confirmation(self, case: AnomalyCase):
        """Send confirmation of action taken"""
        try:
            if case.fix_result:
                message = f"""
✅ ACTION COMPLETED

Decision: {case.user_decision.value}
Status: {case.fix_result.status.value}
Message: {case.fix_result.message}

The system will continue monitoring.
You'll be notified if another anomaly is detected.
"""
                send_confirmation(message)
        except Exception as e:
            self.logger.error(f"Failed to send confirmation: {str(e)}")
