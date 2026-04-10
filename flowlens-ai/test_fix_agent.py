"""
FlowLens AI - Fix Agent Demonstration Test
This test simulates an anomaly scenario and demonstrates the intelligent fix capabilities
"""

from core.models import SystemMetrics, AnomalyCase, DetectionResult, AnomalyStatus, SeverityLevel, UserDecision
from agents.fix_agent import FixAgent
from datetime import datetime

def test_fix_agent():
    print("="*80)
    print("🚀 FlowLens AI - Intelligent Fix Agent Demonstration")
    print("="*80)
    
    print("\n📋 SCENARIO: System experiencing high resource usage")
    print("-"*80)
    
    # Simulate high memory and disk usage to trigger anomaly
    print("\n📊 Step 1: Current System Metrics")
    print("-"*80)
    metrics = SystemMetrics(
        cpu=45.0,
        memory=92.5,  # High memory to trigger fixes
        disk=91.2,    # High disk to trigger disk cleanup
        network=65000000
    )
    
    print(f"   ⚙️  CPU Usage:     {metrics.cpu}%")
    print(f"   💾 Memory Usage:   {metrics.memory}%  ⚠️  CRITICAL")
    print(f"   💿 Disk Usage:     {metrics.disk}%   ⚠️  HIGH")
    print(f"   🌐 Network:        {metrics.network / 1000000:.1f} MB")
    
    # Create detection result (simulating anomaly detected)
    detection = DetectionResult(
        is_anomaly=True,
        confidence=-0.15,
        status=AnomalyStatus.ANOMALY,
        severity=SeverityLevel.HIGH,
        metrics=metrics
    )
    
    # Create anomaly case
    case = AnomalyCase(
        case_id="DEMO_001",
        timestamp=datetime.now(),
        detection=detection,
        user_decision=UserDecision.PERMIT  # Simulate user giving permission
    )
    
    # Initialize Fix Agent
    print("\n\n🤖 Step 2: AI Analysis & Action Planning")
    print("-"*80)
    fix_agent = FixAgent()
    
    # Select actions based on metrics
    selected_actions = fix_agent._select_actions(metrics)
    
    print(f"\n   ✅ Anomaly Detected: {detection.status.value}")
    print(f"   🎯 Severity Level: {detection.severity.value}")
    print(f"   📝 AI Confidence: {abs(detection.confidence) * 100:.1f}%")
    print(f"\n   🔧 Proposed Fix Actions ({len(selected_actions)} actions identified):")
    print()
    
    for i, action in enumerate(selected_actions, 1):
        risk_emoji = "🟢" if action['risk_level'].value == "LOW" else "🟡"
        print(f"   {i}. {risk_emoji} {action['name']}")
        print(f"      📝 {action['description']}")
        print(f"      🎯 Target: {action['target_resource']}")
        print(f"      📊 Expected Impact: {action['expected_impact']}")
        print(f"      ⚡ Priority: {action['priority']} (Lower = Less Intrusive)")
        print()
    
    # Execute fixes with permission
    print("\n\n⚡ Step 3: Executing Fixes (User Permission: PERMIT)")
    print("-"*80)
    
    fix_input = {
        "case": case,
        "permission": UserDecision.PERMIT
    }
    
    result = fix_agent.run(fix_input)
    
    if result["success"]:
        fix_result = result["result"]
        
        print(f"\n   ✅ Fix Execution Status: {fix_result.status.value}")
        print(f"   📋 Message: {fix_result.message}")
        print(f"   🔧 Total Actions: {len(fix_result.actions_taken)}")
        
        if fix_result.metrics_before and fix_result.metrics_after:
            print(f"\n\n📊 Step 4: Results & Impact Analysis")
            print("-"*80)
            
            print(f"\n   📈 Before Fix:")
            print(f"      • CPU: {fix_result.metrics_before.cpu}%")
            print(f"      • Memory: {fix_result.metrics_before.memory}%")
            print(f"      • Disk: {fix_result.metrics_before.disk}%")
            
            print(f"\n   📉 After Fix:")
            print(f"      • CPU: {fix_result.metrics_after.cpu}%")
            print(f"      • Memory: {fix_result.metrics_after.memory}%")
            print(f"      • Disk: {fix_result.metrics_after.disk}%")
            
            # Calculate improvements
            mem_diff = fix_result.metrics_before.memory - fix_result.metrics_after.memory
            disk_diff = fix_result.metrics_before.disk - fix_result.metrics_after.disk
            
            print(f"\n   ✨ Improvements Achieved:")
            print(f"      ✅ Memory Freed: {mem_diff:.1f}%")
            print(f"      ✅ Disk Freed: {disk_diff:.1f}%")
            
            if mem_diff > 5:
                print(f"      🎉 Significant memory improvement!")
            if disk_diff > 0.5:
                print(f"      🎉 Noticeable disk space recovered!")
    else:
        print(f"\n   ❌ Fix execution failed: {result['error']}")
    
    print("\n\n" + "="*80)
    print("✅ DEMONSTRATION COMPLETE")
    print("="*80)
    print("\n🎯 Key Features Demonstrated:")
    print("   1. ✅ Intelligent anomaly detection")
    print("   2. ✅ Multi-action fix planning")
    print("   3. ✅ Priority-based execution (least intrusive first)")
    print("   4. ✅ User permission workflow")
    print("   5. ✅ Safe, controlled system actions")
    print("   6. ✅ Measurable impact tracking")
    print("   7. ✅ Detailed logging and reporting")
    print("="*80)

if __name__ == "__main__":
    test_fix_agent()
