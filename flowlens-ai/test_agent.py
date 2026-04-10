"""
Test script to demonstrate agent-based functionality
Run this to see how the system works without starting full monitoring
"""

from mobile.telegram_agent import send_action_request, send_status_update
from engine.anomaly_detector import predict
from engine.fixer import fix_with_permission
from engine.anomaly_logger import anomaly_logger
import psutil

def test_agent_flow():
    print("="*60)
    print("🧪 FlowLens AI Agent Flow Test")
    print("="*60)
    
    # Step 1: Collect current metrics
    print("\n📊 Step 1: Collecting system metrics...")
    cpu = psutil.cpu_percent()
    memory = psutil.virtual_memory().percent
    disk = psutil.disk_usage('C:\\').percent
    network = psutil.net_io_counters().bytes_sent
    
    print(f"   CPU: {cpu}%")
    print(f"   Memory: {memory}%")
    print(f"   Disk: {disk}%")
    print(f"   Network: {network} bytes")
    
    # Step 2: Check for anomaly
    print("\n🔍 Step 2: Checking for anomalies...")
    result = predict(cpu, memory, disk, network)
    status = result.get('status', 'ERROR')
    score = result.get('score', 0.0)
    
    print(f"   Status: {status}")
    print(f"   Anomaly Score: {score:.4f}")
    
    if status == 'ANOMALY':
        print("\n⚠️  Anomaly detected!")
        
        # Step 3: Send action request
        print("\n📱 Step 3: Sending action request to Telegram...")
        action_id = send_action_request(cpu, memory, disk, score)
        
        if action_id:
            print(f"   ✅ Action request sent (ID: {action_id})")
            print("   ⏳ Check your Telegram for the interactive message")
            print("\n   You should see buttons:")
            print("   - ✅ PERMIT")
            print("   - ❌ IGNORE")
            print("   - 📊 STATUS")
        else:
            print("   ⚠️  Telegram not configured, showing demo mode")
            
            # Demo: Show what would happen
            print("\n🎮 Demo: Simulating user responses...")
            print("\nOption 1: PERMIT")
            success, msg = fix_with_permission('PERMIT', cpu, memory, disk)
            print(f"   Result: {msg}")
            
            print("\nOption 2: IGNORE")
            success, msg = fix_with_permission('IGNORE', cpu, memory, disk)
            print(f"   Result: {msg}")
            
            # Log demo
            anomaly_logger.log_anomaly(
                cpu, memory, disk, network, score,
                'DEMO', 'Test run', True
            )
    
    elif status == 'NORMAL':
        print("\n✅ System is running normally")
        print("   No action needed")
    
    # Step 4: Show statistics
    print("\n📈 Step 4: Anomaly Statistics")
    stats = anomaly_logger.get_anomaly_statistics()
    if 'error' not in stats:
        print(f"   Total anomalies: {stats.get('total_anomalies', 0)}")
        print(f"   Permitted: {stats.get('permit_count', 0)}")
        print(f"   Ignored: {stats.get('ignore_count', 0)}")
        print(f"   Timeouts: {stats.get('timeout_count', 0)}")
        print(f"   Success rate: {stats.get('success_rate', 0):.1f}%")
    else:
        print(f"   {stats['error']}")
    
    print("\n" + "="*60)
    print("✅ Test complete!")
    print("="*60)
    print("\n💡 To run the full agent:")
    print("   python run.py")
    print("\n📱 Then interact via Telegram buttons")

if __name__ == "__main__":
    test_agent_flow()
