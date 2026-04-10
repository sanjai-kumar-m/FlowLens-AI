import csv
import os
import time
from datetime import datetime

class AnomalyLogger:
    """Log anomalies and user responses for training and analysis"""
    
    def __init__(self):
        self.anomaly_log_file = "data/anomaly_log.csv"
        self._ensure_file_exists()
    
    def _ensure_file_exists(self):
        """Create log file with headers if it doesn't exist"""
        os.makedirs("data", exist_ok=True)
        
        if not os.path.exists(self.anomaly_log_file):
            with open(self.anomaly_log_file, "w", newline="") as f:
                writer = csv.writer(f)
                writer.writerow([
                    "timestamp",
                    "cpu",
                    "memory", 
                    "disk",
                    "network",
                    "anomaly_score",
                    "user_response",
                    "action_taken",
                    "success"
                ])
    
    def log_anomaly(self, cpu, memory, disk, network, score, user_response, action_taken, success):
        """
        Log an anomaly event with user response
        
        Args:
            cpu: CPU usage percentage
            memory: Memory usage percentage
            disk: Disk usage percentage
            network: Network bytes sent
            score: Anomaly detection score
            user_response: PERMIT, IGNORE, or TIMEOUT
            action_taken: Description of action taken
            success: Boolean indicating if action was successful
        """
        try:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            with open(self.anomaly_log_file, "a", newline="") as f:
                writer = csv.writer(f)
                writer.writerow([
                    timestamp,
                    cpu,
                    memory,
                    disk,
                    network,
                    f"{score:.4f}",
                    user_response,
                    action_taken,
                    success
                ])
            
            print(f"📝 Anomaly logged: {user_response} at {timestamp}")
            
        except Exception as e:
            print(f"⚠️  Error logging anomaly: {str(e)}")
    
    def get_anomaly_statistics(self):
        """Get statistics about anomalies and user responses"""
        try:
            if not os.path.exists(self.anomaly_log_file):
                return {"error": "No anomaly log found"}
            
            import pandas as pd
            df = pd.read_csv(self.anomaly_log_file)
            
            stats = {
                "total_anomalies": len(df),
                "permit_count": len(df[df['user_response'] == 'PERMIT']),
                "ignore_count": len(df[df['user_response'] == 'IGNORE']),
                "timeout_count": len(df[df['user_response'] == 'TIMEOUT']),
                "success_rate": len(df[df['success'] == True]) / len(df) * 100 if len(df) > 0 else 0
            }
            
            return stats
            
        except Exception as e:
            return {"error": str(e)}
    
    def get_ignored_anomalies_for_training(self):
        """Get ignored anomalies that can be used to improve training"""
        try:
            if not os.path.exists(self.anomaly_log_file):
                return []
            
            import pandas as pd
            df = pd.read_csv(self.anomaly_log_file)
            
            # Get ignored anomalies
            ignored = df[df['user_response'] == 'IGNORE'][['cpu', 'memory', 'disk', 'network']]
            
            return ignored.to_dict('records')
            
        except Exception as e:
            print(f"⚠️  Error getting ignored anomalies: {str(e)}")
            return []


# Global instance
anomaly_logger = AnomalyLogger()
