# 🤖 FlowLens AI - Agent-Based System Monitoring

## 🎯 What's New: Agent-Based Architecture

FlowLens AI has been transformed from a **hardcoded automation system** into an **intelligent agent** that:

✅ **Detects** system anomalies  
✅ **Asks** for user permission via Telegram  
✅ **Waits** for user response  
✅ **Acts** based on user decision  
✅ **Learns** from ignored anomalies  

---

## 🔄 OLD vs NEW Architecture

### ❌ OLD: Hardcoded Automation
```
Anomaly Detected → Auto-Fix (No Control)
```

### ✅ NEW: Agent-Based Flow
```
Monitoring Engine
    ↓
Anomaly Detected
    ↓
Send Telegram Message (Ask Permission)
    ↓
Wait for User Response (60 seconds)
    ↓
[PERMIT] → Fix issue & log success
[IGNORE] → Log for training data
[STATUS] → Show detailed system report
[TIMEOUT] → No action, log event
```

---

## 🚀 Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Collect System Data (First Time Only)
```bash
python collector\system_logger.py
```
Let it run for 10-15 minutes, then press `Ctrl+C`

### 3. Train ML Model
```bash
python ml\train.py
```

### 4. Run the Agent
```bash
python run.py
```

---

## 📱 How the Agent Works

### When Anomaly is Detected:

1. **System sends you a Telegram message** with:
   - Current CPU, Memory, Disk usage
   - Anomaly severity level (🟡 MODERATE, 🟠 HIGH, 🔴 CRITICAL)
   - Interactive buttons: `PERMIT`, `IGNORE`, `STATUS`

2. **You have 60 seconds to respond:**
   - **✅ PERMIT** - System will fix the issue (kill Chrome, clear temp files)
   - **❌ IGNORE** - System skips this anomaly and logs it for training
   - **📊 STATUS** - Shows detailed system health report
   - **⏰ TIMEOUT** - If no response, system takes no action

3. **System confirms the action taken** via Telegram

---

## 🎮 User Commands

Reply to anomaly alerts with:

| Command | Action |
|---------|--------|
| `PERMIT` | Allow system to fix the issue |
| `IGNORE` | Skip this anomaly, log for training |
| `STATUS` | Get detailed system health report |

---

## 📊 Data Logging & Training

### Anomaly Log
All anomalies and your responses are logged to: `data/anomaly_log.csv`

**Tracked Data:**
- Timestamp
- System metrics (CPU, Memory, Disk, Network)
- Anomaly score
- Your response (PERMIT/IGNORE/TIMEOUT)
- Action taken
- Success status

### Future Training Enhancement
Ignored anomalies can be used to retrain the model:
```python
from engine.anomaly_logger import anomaly_logger

# Get ignored anomalies
ignored = anomaly_logger.get_ignored_anomalies_for_training()

# Get statistics
stats = anomaly_logger.get_anomaly_statistics()
print(stats)
```

---

## 🔧 Configuration

### Telegram Setup
Edit `mobile/telegram_agent.py`:

```python
TOKEN = "YOUR_BOT_TOKEN"
CHAT_ID = "YOUR_CHAT_ID"
```

**Get your credentials:**
1. Message `@BotFather` on Telegram → Create bot → Get token
2. Message `@userinfobot` → Get your chat ID

### Cooldown Period
Edit `engine/monitor.py` to change time between alerts:
```python
COOLDOWN = 120  # seconds (default: 2 minutes)
```

### Response Timeout
Edit `engine/monitor.py` to change wait time:
```python
user_response = wait_for_user_response(action_id, timeout=60)  # seconds
```

---

## 📁 Project Structure

```
flowlens-ai/
├── collector/
│   └── system_logger.py      # Collects system metrics
├── engine/
│   ├── monitor.py            # Main monitoring loop (AGENT)
│   ├── anomaly_detector.py   # ML-based anomaly detection
│   ├── explainer.py          # Generates alert explanations
│   ├── fixer.py              # System fix actions
│   └── anomaly_logger.py     # Logs anomalies & responses (NEW)
├── ml/
│   ├── train.py              # Train ML model
│   └── predict.py            # Make predictions
├── mobile/
│   ├── telegram_agent.py     # Interactive Telegram agent (NEW)
│   └── telegram_bot.py       # Legacy bot (kept for backup)
├── data/
│   ├── system_metrics.csv    # Raw system data
│   └── anomaly_log.csv       # Anomaly events log (NEW)
└── run.py                    # Entry point
```

---

## 🎯 Key Features

### ✅ User Control
- **No more hardcoded automation**
- System asks before taking any action
- You decide what happens

### ✅ Intelligent Logging
- Every anomaly is logged with your response
- Build training data from ignored anomalies
- Track system health over time

### ✅ Detailed Reports
- Severity-based alerts (MODERATE, HIGH, CRITICAL)
- Specific problem identification
- Actionable recommendations

### ✅ Safe Operations
- Timeout protection (60s response window)
- Cooldown period prevents spam (120s)
- All actions logged and confirmed

---

## 🔍 Monitoring Output

### Terminal Shows:
```
🤖 FlowLens AI Agent-Based Monitor Started
✅ System will ask for permission before taking action
✅ Reply via Telegram: PERMIT | IGNORE | STATUS

📊 Status: ANOMALY | CPU: 23.0% | Memory: 88.6% | Disk: 94.1%
⚠️  Anomaly detected! Engaging user...
📱 Action request sent (ID: action_1234567890)
⏳ Waiting for user response (timeout: 60s)...
✅ User responded: PERMIT
✅ User PERMITTED auto-fix
🔧 Killing Chrome processes...
✅ Chrome processes killed successfully
📱 Alert sent successfully via Telegram
📝 Anomaly logged: PERMIT at 2026-04-09 16:05:00
✅ Alert cycle completed (User: PERMIT)
```

### Telegram Shows:
```
🟠 HIGH ANOMALY DETECTED

📊 System Metrics:
• CPU: 23.0%
• Memory: 88.6%
• Disk: 94.1%
• Anomaly Score: -0.1234

🔧 Available Actions:
1. Kill Chrome processes (frees memory)
2. Clear temporary files
3. Both actions above

⏳ Response needed within 60 seconds

[✅ PERMIT] [❌ IGNORE]
[📊 STATUS]
```

---

## 🛠️ Troubleshooting

### Telegram Not Receiving Messages
1. Verify TOKEN and CHAT_ID in `mobile/telegram_agent.py`
2. Check internet connection
3. Ensure bot is not blocked

### System Asks Too Frequently
- Increase `COOLDOWN` in `engine/monitor.py` (default: 120 seconds)

### Model Not Detecting Anomalies
- Retrain with more data: Run logger for 30+ minutes
- Check `data/system_metrics.csv` has enough samples

### Want to See All Errors
- Exception handling is enabled in all modules
- Errors are printed to terminal with full traceback

---

## 📈 Future Enhancements

- [ ] Auto-retrain model with ignored anomalies
- [ ] Web dashboard for real-time monitoring
- [ ] Custom action rules based on user patterns
- [ ] Predictive alerts before anomalies occur
- [ ] Multi-user support

---

## 🎓 How It Works

### Anomaly Detection
Uses **Isolation Forest** algorithm trained on your system's normal behavior. When metrics deviate significantly, it flags an anomaly.

### Agent Decision Flow
1. Collect metrics (CPU, Memory, Disk, Network)
2. Predict if anomalous using ML model
3. If anomaly: Send interactive Telegram message
4. Wait 60 seconds for user response
5. Execute based on response or timeout
6. Log everything for analysis

### Learning from Ignored Anomalies
When you choose `IGNORE`, the system logs that metric combination as "acceptable". Over time, this data can be used to:
- Retrain the model with your preferences
- Reduce false positives
- Understand your usage patterns

---

## ⚡ Performance Tips

1. **Collect at least 100+ data points** before training
2. **Run during normal usage** to capture baseline behavior
3. **Review anomaly log weekly** to understand patterns
4. **Use IGNORE for false positives** to improve model

---

## 📞 Support

If you encounter issues:
1. Check terminal output for error messages
2. Review `data/anomaly_log.csv` for patterns
3. Ensure all dependencies are installed
4. Verify Telegram credentials are correct

---

**Built with ❤️ for intelligent system monitoring**
