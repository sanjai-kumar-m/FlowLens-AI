from ml.predict import predict_values
import psutil

print("🔍 Testing Current Predictions\n")

# Test with current metrics
cpu = psutil.cpu_percent()
memory = psutil.virtual_memory().percent
disk = psutil.disk_usage('C:\\').percent
network = psutil.net_io_counters().bytes_sent

print(f"Current Metrics:")
print(f"  CPU: {cpu}%")
print(f"  Memory: {memory}%")
print(f"  Disk: {disk}%")
print(f"  Network: {network}\n")

result = predict_values(cpu, memory, disk, network)
print(f"Prediction Result:")
print(f"  Status: {result['status']}")
print(f"  Score: {result['score']}")
print(f"  Threshold: -0.05\n")

# Test with different scenarios
print("\n📊 Testing Different Scenarios:")

test_cases = [
    ("Low Usage", 10, 50, 50, 1000000),
    ("Medium Usage", 30, 65, 70, 50000000),
    ("High Memory", 20, 85, 80, 30000000),
    ("High CPU", 80, 60, 70, 40000000),
    ("Critical", 90, 95, 95, 80000000),
]

for name, c, m, d, n in test_cases:
    r = predict_values(c, m, d, n)
    print(f"\n{name} (CPU:{c}%, Mem:{m}%, Disk:{d}%):")
    print(f"  Status: {r['status']}, Score: {r['score']:.4f}")
