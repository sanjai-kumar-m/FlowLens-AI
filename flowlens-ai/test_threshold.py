from ml.predict import predict_values

print("Testing threshold logic:\n")

# Test current usage
result = predict_values(25, 87, 95, 80000000)
print(f"Current-like (CPU:25, Mem:87, Disk:95):")
print(f"  Score: {result['score']:.4f}")
print(f"  Status: {result['status']}")
print(f"  Is score < -0.10? {result['score'] < -0.10}")
print(f"  Is critical (mem>90 or disk>95 or cpu>90)? {87 > 90 or 95 > 95 or 25 > 90}")
print()

# Test truly critical
result2 = predict_values(92, 96, 97, 90000000)
print(f"Truly Critical (CPU:92, Mem:96, Disk:97):")
print(f"  Score: {result2['score']:.4f}")
print(f"  Status: {result2['status']}")
print(f"  Is critical? {96 > 90 or 97 > 95 or 92 > 90}")
