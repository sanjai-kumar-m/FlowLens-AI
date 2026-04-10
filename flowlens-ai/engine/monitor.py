import psutil
import time
import traceback

from engine.anomaly_detector import predict
from engine.explainer import explain
from engine.fixer import fix_with_permission
from engine.anomaly_logger import anomaly_logger
from mobile.telegram_agent import (
    send_action_request,
    wait_for_user_response,
    send_status_update,
    send_confirmation
)

last_alert_time = 0
COOLDOWN = 120  # Increased to 2 minutes to give user time to respond

def start_monitor():
    global last_alert_time
    
    print("="*60)
    print("🤖 FlowLens AI Agent-Based Monitor Started")
    print("="*60)
    print("✅ System will ask for permission before taking action")
    print("✅ Reply via Telegram: PERMIT | IGNORE | STATUS")
    print("="*60)
    print()
    
    while True:
        try:
            # Collect system metrics
            cpu = psutil.cpu_percent()
            memory = psutil.virtual_memory().percent
            disk = psutil.disk_usage('C:\\').percent
            network = psutil.net_io_counters().bytes_sent

            # Predict anomaly
            status_result = predict(cpu, memory, disk, network)
            
            # Handle both dict and string returns (defensive coding)
            if isinstance(status_result, dict):
                status = status_result.get('status', 'ERROR')
                score = status_result.get('score', 0.0)
            elif isinstance(status_result, str):
                # Fallback for backward compatibility
                status = status_result
                score = 0.0
            else:
                status = 'ERROR'
                score = 0.0
                print(f"⚠️  Unexpected prediction result type: {type(status_result)}")

            print(f"📊 Status: {status} | CPU: {cpu}% | Memory: {memory}% | Disk: {disk}%")

            if status == "ANOMALY":
                now = time.time()

                # Check cooldown to avoid spam
                if now - last_alert_time > COOLDOWN:
                    print("\n⚠️  Anomaly detected! Engaging user...")

                    try:
                        # Send action request to user
                        action_id = send_action_request(cpu, memory, disk, score)
                        
                        # Wait for user response
                        user_response = wait_for_user_response(action_id, timeout=60)
                        
                        if user_response == 'STATUS':
                            # User wants status - send it and wait again
                            send_status_update(cpu, memory, disk)
                            user_response = wait_for_user_response(action_id, timeout=60)
                        
                        # Execute based on user response
                        if user_response in ['PERMIT', 'IGNORE', 'TIMEOUT']:
                            success, message = fix_with_permission(
                                user_response, cpu, memory, disk
                            )
                            
                            # Log the anomaly and response
                            anomaly_logger.log_anomaly(
                                cpu=cpu,
                                memory=memory,
                                disk=disk,
                                network=network,
                                score=score,
                                user_response=user_response,
                                action_taken=message,
                                success=success
                            )
                            
                            # Send confirmation
                            send_confirmation(message)
                            
                            last_alert_time = now
                            print(f"✅ Alert cycle completed (User: {user_response})\n")
                        else:
                            print(f"⚠️  Unknown response: {user_response}\n")
                        
                    except Exception as e:
                        print(f"❌ Error during anomaly handling: {type(e).__name__} - {str(e)}")
                        traceback.print_exc()
                        
            time.sleep(3)
            
        except psutil.Error as e:
            print(f"⚠️  PSUtil error while monitoring: {str(e)}")
            time.sleep(5)
        except Exception as e:
            print(f"\n❌ Unexpected error in monitor: {type(e).__name__} - {str(e)}")
            print(f"   Details: {str(e)}")
            traceback.print_exc()
            time.sleep(5)