import requests
import time
import json
import os
import traceback

TOKEN = "8636438147:AAE1Q7lTUJQ3juQiGBRt3Dd2Rms6_ISJG48"
CHAT_ID = "6599311626"

# Store pending actions
PENDING_ACTIONS = {}

def send_alert(message):
    """Send simple alert message"""
    try:
        if TOKEN == "YOUR_TOKEN" or not TOKEN:
            print("⚠️  Telegram not configured")
            return False
        
        if CHAT_ID == "YOUR_CHAT_ID" or not CHAT_ID:
            print("⚠️  Telegram Chat ID not configured")
            return False
        
        url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"

        payload = {
            "chat_id": CHAT_ID,
            "text": message,
            "parse_mode": "HTML"
        }

        response = requests.post(url, json=payload, timeout=5)
        
        if response.status_code == 200:
            print("📱 Alert sent successfully via Telegram")
            return True
        else:
            print(f"⚠️  Telegram API error: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Error sending alert: {str(e)}")
        return False


def send_action_request(cpu, memory, disk, anomaly_score):
    """
    Send interactive message to user asking for permission to fix
    Returns action_id to track user response
    """
    try:
        if TOKEN == "YOUR_TOKEN" or not TOKEN or CHAT_ID == "YOUR_CHAT_ID" or not CHAT_ID:
            print("⚠️  Telegram not configured - using fallback mode")
            print("📝 Configure your token and chat_id in mobile/telegram_agent.py")
            return None
        
        action_id = f"action_{int(time.time())}"
        
        # Determine severity
        severity = "🟡 MODERATE"
        if memory > 90 or cpu > 90 or disk > 95:
            severity = "🔴 CRITICAL"
        elif memory > 80 or cpu > 80 or disk > 85:
            severity = "🟠 HIGH"
        
        message = f"""
{severity} ANOMALY DETECTED

📊 System Metrics:
• CPU: {cpu}%
• Memory: {memory}%
• Disk: {disk}%
• Anomaly Score: {anomaly_score:.4f}

🔧 Available Actions:
1. Kill Chrome processes (frees memory)
2. Clear temporary files
3. Both actions above

⏳ Response needed within 60 seconds

Reply with:
• PERMIT - Allow auto-fix
• IGNORE - Skip this time
• STATUS - Show system status
"""
        
        # Send message with inline keyboard
        url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
        
        keyboard = {
            "inline_keyboard": [
                [
                    {"text": "✅ PERMIT", "callback_data": f"{action_id}:PERMIT"},
                    {"text": "❌ IGNORE", "callback_data": f"{action_id}:IGNORE"}
                ],
                [
                    {"text": "📊 STATUS", "callback_data": f"{action_id}:STATUS"}
                ]
            ]
        }
        
        payload = {
            "chat_id": CHAT_ID,
            "text": message,
            "parse_mode": "HTML",
            "reply_markup": json.dumps(keyboard)
        }
        
        response = requests.post(url, json=payload, timeout=5)
        
        if response.status_code == 200:
            print(f"📱 Action request sent (ID: {action_id})")
            
            # Store pending action
            PENDING_ACTIONS[action_id] = {
                "cpu": cpu,
                "memory": memory,
                "disk": disk,
                "score": anomaly_score,
                "timestamp": time.time(),
                "status": "pending"
            }
            
            return action_id
        else:
            print(f"⚠️  Failed to send action request: {response.status_code}")
            return None
            
    except Exception as e:
        print(f"❌ Error sending action request: {type(e).__name__} - {str(e)}")
        traceback.print_exc()
        return None


def wait_for_user_response(action_id, timeout=60):
    """
    Wait for user response via Telegram
    Returns: 'PERMIT', 'IGNORE', 'STATUS', or 'TIMEOUT'
    """
    try:
        if not action_id:
            return 'TIMEOUT'
        
        print(f"⏳ Waiting for user response (timeout: {timeout}s)...")
        
        start_time = time.time()
        last_update_id = get_last_update_id()
        
        while time.time() - start_time < timeout:
            # Check for updates
            updates = get_telegram_updates(last_update_id)
            
            if updates:
                for update in updates:
                    last_update_id = update['update_id'] + 1
                    
                    # Check if it's a callback query
                    if 'callback_query' in update:
                        callback_data = update['callback_query'].get('data', '')
                        
                        if callback_data.startswith(action_id):
                            action = callback_data.split(':')[1]
                            
                            # Answer callback query
                            answer_callback(update['callback_query']['id'])
                            
                            # Update action status
                            if action_id in PENDING_ACTIONS:
                                PENDING_ACTIONS[action_id]['status'] = action
                            
                            print(f"✅ User responded: {action}")
                            return action
            
            time.sleep(2)
        
        print("⏰ Timeout - no user response")
        return 'TIMEOUT'
        
    except Exception as e:
        print(f"❌ Error waiting for response: {str(e)}")
        return 'TIMEOUT'


def get_last_update_id():
    """Get the latest update ID from Telegram"""
    try:
        url = f"https://api.telegram.org/bot{TOKEN}/getUpdates"
        response = requests.get(url, timeout=5)
        
        if response.status_code == 200:
            updates = response.json().get('result', [])
            if updates:
                return updates[-1]['update_id']
        return 0
    except:
        return 0


def get_telegram_updates(offset=0):
    """Get new updates from Telegram"""
    try:
        url = f"https://api.telegram.org/bot{TOKEN}/getUpdates"
        params = {
            'offset': offset,
            'timeout': 3
        }
        
        response = requests.get(url, params=params, timeout=5)
        
        if response.status_code == 200:
            return response.json().get('result', [])
        return []
    except:
        return []


def answer_callback(callback_query_id):
    """Answer callback query to remove loading state"""
    try:
        url = f"https://api.telegram.org/bot{TOKEN}/answerCallbackQuery"
        payload = {
            'callback_query_id': callback_query_id
        }
        requests.post(url, json=payload, timeout=3)
    except:
        pass


def send_status_update(cpu, memory, disk):
    """Send detailed status update to user"""
    try:
        message = f"""
📊 SYSTEM STATUS REPORT

Current Metrics:
• CPU Usage: {cpu}%
• Memory Usage: {memory}%
• Disk Usage: {disk}%

System Health:
• CPU: {'⚠️ HIGH' if cpu > 80 else '✅ Normal'}
• Memory: {'⚠️ CRITICAL' if memory > 85 else '⚠️ HIGH' if memory > 70 else '✅ Normal'}
• Disk: {'🔴 CRITICAL' if disk > 90 else '⚠️ HIGH' if disk > 80 else '✅ Normal'}

Recommendation:
{get_recommendation(cpu, memory, disk)}
"""
        send_alert(message)
    except Exception as e:
        print(f"❌ Error sending status: {str(e)}")


def get_recommendation(cpu, memory, disk):
    """Get recommendation based on current metrics"""
    recommendations = []
    
    if cpu > 90:
        recommendations.append("🔴 Close CPU-intensive applications immediately")
    elif cpu > 70:
        recommendations.append("🟡 Consider closing some applications")
    
    if memory > 90:
        recommendations.append("🔴 Critical memory - Close browsers/IDEs or restart")
    elif memory > 70:
        recommendations.append("🟡 Free up memory by closing unused apps")
    
    if disk > 95:
        recommendations.append("🔴 Disk almost full - Delete files immediately")
    elif disk > 80:
        recommendations.append("🟡 Clean up temporary files")
    
    if not recommendations:
        recommendations.append("✅ System is running normally")
    
    return "\n".join(recommendations)


def send_confirmation(action_taken):
    """Send confirmation message after action is taken"""
    message = f"""
✅ ACTION COMPLETED

Action taken: {action_taken}

The system will continue monitoring.
You'll be notified if another anomaly is detected.
"""
    send_alert(message)
