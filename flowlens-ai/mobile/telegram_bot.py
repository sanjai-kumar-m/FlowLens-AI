import requests
import traceback

TOKEN = "8636438147:AAE1Q7lTUJQ3juQiGBRt3Dd2Rms6_ISJG48"
CHAT_ID = "6599311626"

def send_alert(message):
    try:
        # Check if token is configured
        if TOKEN == "YOUR_TOKEN" or not TOKEN:
            print("⚠️  Telegram not configured - Please set your bot token in mobile/telegram_bot.py")
            return False
        
        if CHAT_ID == "YOUR_CHAT_ID" or not CHAT_ID:
            print("⚠️  Telegram Chat ID not configured - Please set your chat ID in mobile/telegram_bot.py")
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
            print(f"⚠️  Telegram API error: {response.status_code} - {response.text}")
            return False
            
    except requests.exceptions.Timeout:
        print("⚠️  Telegram request timed out (network issue)")
        return False
    except requests.exceptions.ConnectionError:
        print("⚠️  Cannot connect to Telegram (check internet connection)")
        return False
    except requests.exceptions.RequestException as e:
        print(f"⚠️  Telegram request failed: {str(e)}")
        return False
    except Exception as e:
        print(f"❌ Unexpected error sending Telegram alert: {type(e).__name__} - {str(e)}")
        traceback.print_exc()
        return False