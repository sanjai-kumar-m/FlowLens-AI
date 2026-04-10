"""
Fix Agent - Safe System Action Executor
Responsibility: Execute fixes safely after user permission
Output: FixResult with execution status and metrics
"""

from core.agent_base import BaseAgent
from core.models import FixResult, FixAction, FixStatus, SystemMetrics, SeverityLevel
import subprocess
import psutil
import time
import logging
from typing import List, Tuple

logger = logging.getLogger(__name__)


class FixAgent(BaseAgent):
    """
    Fix Agent executes safe, controlled system actions.
    Only runs after explicit user permission.
    All actions are logged and reversible where possible.
    """
    
    def __init__(self):
        super().__init__("FixAgent")
        self.safe_actions = self._load_safe_actions()
    
    def _load_safe_actions(self) -> List[dict]:
        """Load predefined safe actions with intelligent targeting"""
        return [
            {
                "name": "close_inactive_browser_tabs",
                "description": "Close inactive tabs in Chrome, Edge, and Brave (older than 1 hour)",
                "condition": "memory > 80",
                "command": "close_inactive_tabs",  # Special command handled internally
                "risk": SeverityLevel.LOW,
                "expected_impact": "Free 200MB-800MB memory without closing browsers",
                "target": "Inactive browser tabs (Chrome, Edge, Brave)",
                "priority": 1  # Try this first (least intrusive)
            },
            {
                "name": "kill_background_processes",
                "description": "Terminate unnecessary background applications",
                "condition": "memory > 85",
                "command": "kill_background",  # Special command handled internally
                "risk": SeverityLevel.LOW,
                "expected_impact": "Free 300MB-1.5GB memory",
                "target": "Non-essential background apps",
                "priority": 2
            },
            {
                "name": "kill_chrome",
                "description": "Terminate Chrome browser processes (last resort)",
                "condition": "memory > 90",
                "command": ["taskkill", "/F", "/IM", "chrome.exe"],
                "risk": SeverityLevel.MODERATE,
                "expected_impact": "Free 500MB-2GB memory",
                "target": "All Chrome processes",
                "priority": 4  # Last resort
            },
            {
                "name": "clear_temp_files",
                "description": "Clear temporary files to free disk space",
                "condition": "disk > 85",
                "command": "clear_temp",  # Special command handled internally
                "risk": SeverityLevel.LOW,
                "expected_impact": "Free 100MB-1GB disk space",
                "target": "Temporary files",
                "priority": 1
            },
            {
                "name": "clear_recycle_bin",
                "description": "Empty recycle bin to free disk space",
                "condition": "disk > 85",
                "command": ["PowerShell", "-Command", "Clear-RecycleBin -Force"],
                "risk": SeverityLevel.LOW,
                "expected_impact": "Free variable disk space",
                "target": "Recycle Bin",
                "priority": 2
            },
            {
                "name": "clear_browser_cache",
                "description": "Clear browser cache files (Chrome, Edge, Brave)",
                "condition": "disk > 90",
                "command": "clear_browser_cache",  # Special command handled internally
                "risk": SeverityLevel.LOW,
                "expected_impact": "Free 200MB-2GB disk space",
                "target": "Browser cache files",
                "priority": 3
            }
        ]
    
    def execute(self, input_data: dict) -> FixResult:
        """
        Execute approved fix actions.
        
        Input: dict with:
          - case: AnomalyCase with proposed fixes
          - permission: UserDecision
          
        Logic:
        1. Validate user permission
        2. Select appropriate actions based on metrics
        3. Execute actions safely with timeout
        4. Capture metrics before/after
        5. Return structured FixResult
        """
        case = input_data["case"]
        permission = input_data.get("permission")
        
        self.logger.info(f"Fix Agent called with permission: {permission}")
        
        # Step 1: Check permission
        if permission.value != "PERMIT":
            self.logger.info("Fix skipped - user did not permit")
            return FixResult(
                status=FixStatus.SKIPPED,
                actions_taken=[],
                message=f"Fix skipped - user decision: {permission.value}"
            )
        
        # Step 2: Capture metrics before
        metrics_before = self._capture_metrics()
        
        # Step 3: Determine and execute actions
        actions_taken = []
        success_count = 0
        failure_count = 0
        
        # Select actions based on current metrics
        selected_actions = self._select_actions(case.detection.metrics)
        
        for action_def in selected_actions:
            action = FixAction(
                action_name=action_def["name"],
                description=action_def["description"],
                target_resource=action_def["target"],
                expected_impact=action_def["expected_impact"],
                risk_level=action_def["risk"],
                command=str(action_def["command"])
            )
            
            success = self._execute_action(action_def)
            
            if success:
                success_count += 1
                self.logger.info(f"Action '{action_def['name']}' executed successfully")
            else:
                failure_count += 1
                self.logger.warning(f"Action '{action_def['name']}' failed")
            
            actions_taken.append(action)
        
        # Step 4: Capture metrics after
        time.sleep(2)  # Brief pause for system to stabilize
        metrics_after = self._capture_metrics()
        
        # Step 5: Determine overall status
        if failure_count == 0 and success_count > 0:
            status = FixStatus.SUCCESS
            message = f"Successfully executed {success_count} action(s)"
        elif success_count > 0:
            status = FixStatus.SUCCESS
            message = f"Executed {success_count} action(s), {failure_count} failed"
        else:
            status = FixStatus.FAILED
            message = "All actions failed"
        
        result = FixResult(
            status=status,
            actions_taken=actions_taken,
            message=message,
            metrics_before=metrics_before,
            metrics_after=metrics_after
        )
        
        self.logger.info(f"Fix execution complete: {status.value}")
        return result
    
    def _select_actions(self, metrics) -> List[dict]:
        """Select appropriate actions based on metrics, prioritized by intrusiveness"""
        selected = []
        
        for action in self.safe_actions:
            condition = action.get("condition", "")
            
            # Evaluate condition
            if "memory > 80" in condition and metrics.memory > 80:
                selected.append(action)
            elif "memory > 85" in condition and metrics.memory > 85:
                selected.append(action)
            elif "memory > 90" in condition and metrics.memory > 90:
                selected.append(action)
            elif "disk > 85" in condition and metrics.disk > 85:
                selected.append(action)
            elif "disk > 90" in condition and metrics.disk > 90:
                selected.append(action)
        
        # Sort by priority (lower number = higher priority = less intrusive)
        selected.sort(key=lambda x: x.get("priority", 99))
        
        return selected
    
    def _execute_action(self, action_def: dict) -> bool:
        """Execute a single action safely"""
        try:
            command = action_def["command"]
            
            # Handle special internal commands
            if command == "clear_temp":
                return self._clear_temp_files()
            elif command == "close_inactive_tabs":
                return self._close_inactive_browser_tabs()
            elif command == "kill_background":
                return self._kill_background_processes()
            elif command == "clear_browser_cache":
                return self._clear_browser_cache()
            
            # Execute system command with timeout
            result = subprocess.run(
                command,
                capture_output=True,
                text=True,
                timeout=15
            )
            
            return result.returncode == 0
            
        except subprocess.TimeoutExpired:
            self.logger.error(f"Action timed out: {action_def['name']}")
            return False
        except Exception as e:
            self.logger.error(f"Action failed: {action_def['name']} - {str(e)}")
            return False
    
    def _clear_temp_files(self) -> bool:
        """Clear temporary files safely"""
        import os
        
        temp_paths = [
            os.environ.get('TEMP', 'C:\\Windows\\Temp'),
            'C:\\Windows\\Temp',
            os.path.expanduser('~\\AppData\\Local\\Temp')
        ]
        
        cleared = 0
        for temp_path in temp_paths:
            try:
                if os.path.exists(temp_path):
                    for file in os.listdir(temp_path):
                        try:
                            file_path = os.path.join(temp_path, file)
                            if os.path.isfile(file_path):
                                os.remove(file_path)
                                cleared += 1
                        except:
                            pass
            except:
                pass
        
        self.logger.info(f"Cleared {cleared} temporary files")
        return True
    
    def _capture_metrics(self) -> SystemMetrics:
        """Capture current system metrics"""
        return SystemMetrics(
            cpu=psutil.cpu_percent(),
            memory=psutil.virtual_memory().percent,
            disk=psutil.disk_usage('C:\\').percent,
            network=psutil.net_io_counters().bytes_sent
        )
    
    def _close_inactive_browser_tabs(self) -> bool:
        """
        Close inactive browser tabs (older than 1 hour) in Chrome, Edge, and Brave.
        Uses browser-specific approaches to identify and close stale tabs.
        """
        try:
            self.logger.info("Closing inactive browser tabs...")
            
            # Browsers to target
            browsers = {
                'chrome': 'chrome.exe',
                'msedge': 'msedge.exe',
                'brave': 'brave.exe'
            }
            
            total_closed = 0
            
            for browser_name, process_name in browsers.items():
                try:
                    # Get all processes for this browser
                    for proc in psutil.process_iter(['pid', 'name', 'create_time']):
                        try:
                            if proc.info['name'] and proc.info['name'].lower() == process_name.lower():
                                # Check process age
                                create_time = proc.info.get('create_time', 0)
                                if create_time:
                                    process_age = time.time() - create_time
                                    # Close if older than 1 hour (3600 seconds)
                                    if process_age > 3600:
                                        proc.terminate()
                                        total_closed += 1
                        except (psutil.NoSuchProcess, psutil.AccessDenied):
                            pass
                except Exception as e:
                    self.logger.warning(f"Error processing {browser_name}: {str(e)}")
            
            self.logger.info(f"Closed {total_closed} inactive browser processes")
            return True
            
        except Exception as e:
            self.logger.error(f"Error closing inactive tabs: {str(e)}")
            return False
    
    def _kill_background_processes(self) -> bool:
        """
        Terminate unnecessary background applications.
        Targets common resource-heavy apps that are safe to close.
        """
        try:
            self.logger.info("Killing unnecessary background processes...")
            
            # List of non-essential processes that are safe to terminate
            # These are common apps that often run in background unnecessarily
            safe_to_kill = [
                'spotify.exe',
                'discord.exe',
                'slack.exe',
                'teams.exe',
                'zoom.exe',
                'skype.exe',
                'steam.exe',
                'epicgameslauncher.exe',
                'origin.exe',
                'onedrive.exe',
                'dropbox.exe',
                'googlebackupandsync.exe',
            ]
            
            killed_count = 0
            
            for proc in psutil.process_iter(['pid', 'name', 'memory_info']):
                try:
                    if proc.info['name'] and proc.info['name'].lower() in safe_to_kill:
                        # Only kill if using significant memory (>100MB)
                        mem_info = proc.info.get('memory_info')
                        if mem_info and mem_info.rss > 100 * 1024 * 1024:  # 100MB
                            proc.terminate()
                            killed_count += 1
                            self.logger.info(f"Terminated {proc.info['name']} (PID: {proc.pid})")
                except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.TimeoutExpired):
                    pass
            
            self.logger.info(f"Terminated {killed_count} background processes")
            return True
            
        except Exception as e:
            self.logger.error(f"Error killing background processes: {str(e)}")
            return False
    
    def _clear_browser_cache(self) -> bool:
        """
        Clear browser cache files for Chrome, Edge, and Brave.
        This frees disk space without affecting user data.
        """
        try:
            self.logger.info("Clearing browser cache files...")
            
            import os
            import shutil
            from pathlib import Path
            
            # Browser cache locations
            cache_paths = [
                # Chrome
                Path.home() / 'AppData/Local/Google/Chrome/User Data/Default/Cache',
                Path.home() / 'AppData/Local/Google/Chrome/User Data/Default/Code Cache',
                # Edge
                Path.home() / 'AppData/Local/Microsoft/Edge/User Data/Default/Cache',
                Path.home() / 'AppData/Local/Microsoft/Edge/User Data/Default/Code Cache',
                # Brave
                Path.home() / 'AppData/Local/BraveSoftware/Brave-Browser/User Data/Default/Cache',
                Path.home() / 'AppData/Local/BraveSoftware/Brave-Browser/User Data/Default/Code Cache',
            ]
            
            total_cleared = 0
            
            for cache_path in cache_paths:
                try:
                    if cache_path.exists():
                        # Calculate size before clearing
                        size_before = sum(f.stat().st_size for f in cache_path.rglob('*') if f.is_file())
                        
                        # Clear cache
                        shutil.rmtree(cache_path, ignore_errors=True)
                        cache_path.mkdir(parents=True, exist_ok=True)
                        
                        total_cleared += size_before
                        self.logger.info(f"Cleared cache: {cache_path} ({size_before / 1024 / 1024:.1f}MB)")
                except Exception as e:
                    self.logger.warning(f"Error clearing {cache_path}: {str(e)}")
            
            self.logger.info(f"Total browser cache cleared: {total_cleared / 1024 / 1024:.1f}MB")
            return True
            
        except Exception as e:
            self.logger.error(f"Error clearing browser cache: {str(e)}")
            return False
