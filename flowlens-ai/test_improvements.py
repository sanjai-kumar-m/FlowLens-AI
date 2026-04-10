"""
Test the improved hybrid severity calculation and smart fix actions
"""

from agents.detection_agent import DetectionAgent
from core.models import SystemMetrics
import logging

logging.basicConfig(level=logging.INFO)

def test_hybrid_severity():
    print("="*70)
    print("🧪 Testing Hybrid Severity Calculation")
    print("="*70)
    
    detector = DetectionAgent()
    
    test_cases = [
        {
            "name": "Case 1: CPU Normal, Memory High, Disk High",
            "metrics": SystemMetrics(cpu=25, memory=88, disk=92, network=50000000),
            "expected": "Should be HIGH or MODERATE (not LOW)"
        },
        {
            "name": "Case 2: All Resources Normal",
            "metrics": SystemMetrics(cpu=30, memory=60, disk=70, network=40000000),
            "expected": "Should be LOW"
        },
        {
            "name": "Case 3: All Resources High",
            "metrics": SystemMetrics(cpu=85, memory=90, disk=92, network=80000000),
            "expected": "Should be CRITICAL (compound pressure)"
        },
        {
            "name": "Case 4: Only Memory High",
            "metrics": SystemMetrics(cpu=20, memory=92, disk=75, network=30000000),
            "expected": "Should be HIGH"
        },
        {
            "name": "Case 5: Only Disk High",
            "metrics": SystemMetrics(cpu=15, memory=65, disk=91, network=40000000),
            "expected": "Should be MODERATE or HIGH"
        },
        {
            "name": "Case 6: Critical Memory",
            "metrics": SystemMetrics(cpu=40, memory=98, disk=85, network=60000000),
            "expected": "Should be CRITICAL"
        },
    ]
    
    for i, test in enumerate(test_cases, 1):
        print(f"\n{test['name']}")
        print(f"   CPU: {test['metrics'].cpu}%, Memory: {test['metrics'].memory}%, Disk: {test['metrics'].disk}%")
        
        result = detector.execute(test['metrics'])
        
        print(f"   ✅ Severity: {result.severity.value}")
        print(f"   📊 Expected: {test['expected']}")

def test_smart_fix_actions():
    print("\n" + "="*70)
    print("🔧 Testing Smart Fix Actions Selection")
    print("="*70)
    
    from agents.fix_agent import FixAgent
    
    fixer = FixAgent()
    
    scenarios = [
        {
            "name": "Scenario 1: Memory at 82% (moderate)",
            "metrics": SystemMetrics(cpu=30, memory=82, disk=75, network=50000000),
            "expected_actions": ["close_inactive_browser_tabs"]
        },
        {
            "name": "Scenario 2: Memory at 87% (high)",
            "metrics": SystemMetrics(cpu=40, memory=87, disk=80, network=60000000),
            "expected_actions": ["close_inactive_browser_tabs", "kill_background_processes"]
        },
        {
            "name": "Scenario 3: Memory at 92% (critical)",
            "metrics": SystemMetrics(cpu=50, memory=92, disk=85, network=70000000),
            "expected_actions": ["close_inactive_browser_tabs", "kill_background_processes", "kill_chrome"]
        },
        {
            "name": "Scenario 4: Disk at 88%",
            "metrics": SystemMetrics(cpu=25, memory=70, disk=88, network=40000000),
            "expected_actions": ["clear_temp_files", "clear_recycle_bin"]
        },
        {
            "name": "Scenario 5: Both Memory and Disk High",
            "metrics": SystemMetrics(cpu=35, memory=86, disk=91, network=55000000),
            "expected_actions": ["close_inactive_browser_tabs", "kill_background_processes", "clear_temp_files", "clear_recycle_bin", "clear_browser_cache"]
        },
    ]
    
    for scenario in scenarios:
        print(f"\n{scenario['name']}")
        print(f"   CPU: {scenario['metrics'].cpu}%, Memory: {scenario['metrics'].memory}%, Disk: {scenario['metrics'].disk}%")
        
        actions = fixer._select_actions(scenario['metrics'])
        
        print(f"   ✅ Selected Actions ({len(actions)}):")
        for action in actions:
            print(f"      • {action['name']} (Priority: {action['priority']})")
            print(f"        {action['description']}")
        
        print(f"   📊 Expected: {', '.join(scenario['expected_actions'])}")

if __name__ == "__main__":
    test_hybrid_severity()
    test_smart_fix_actions()
    
    print("\n" + "="*70)
    print("✅ Tests complete!")
    print("="*70)
