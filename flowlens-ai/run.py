"""
FlowLens AI - Production Multi-Agent System
Entry point for the intelligent platform
"""

import threading
import sys
import traceback
import logging
from collector.system_logger import system_logger
from core.orchestrator import FlowLensOrchestrator

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('flowlens.log')
    ]
)

def main():
    try:
        print("="*70)
        print("🚀 FlowLens AI - Production Multi-Agent System")
        print("="*70)
        print("\n📋 Architecture:")
        print("   Detection Agent → Explanation Agent → Root Cause Agent")
        print("   → Decision Manager → Fix Agent")
        print("\n✅ Features:")
        print("   • Multi-agent reasoning pipeline")
        print("   • Deterministic, explainable decisions")
        print("   • User-in-the-loop control")
        print("   • Continuous learning from ignored cases")
        print("="*70)
        print()
        
        # Start system logger in background
        logger_thread = threading.Thread(target=system_logger, daemon=True)
        logger_thread.start()
        print("✅ System logger started")
        
        # Initialize orchestrator
        orchestrator = FlowLensOrchestrator()
        print("✅ Multi-agent orchestrator initialized")
        print("\n🎯 System is now monitoring. You will receive Telegram alerts for anomalies.")
        print("   Reply: PERMIT | IGNORE | STATUS")
        print("="*70)
        print()
        
        # Run monitoring loop
        while True:
            try:
                orchestrator.run_monitoring_cycle()
                import time
                time.sleep(3)
            except KeyboardInterrupt:
                print("\n⚠️  Monitoring stopped by user")
                break
            except Exception as e:
                print(f"❌ Error in monitoring cycle: {str(e)}")
                traceback.print_exc()
                import time
                time.sleep(5)
        
    except KeyboardInterrupt:
        print("\n⚠️  FlowLens AI stopped by user")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ CRITICAL ERROR in FlowLens AI:")
        print(f"   Error Type: {type(e).__name__}")
        print(f"   Error Message: {str(e)}")
        print(f"\n📋 Full Traceback:")
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()