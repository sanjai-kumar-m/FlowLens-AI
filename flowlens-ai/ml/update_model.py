"""
Update the ML model with recent system data
This helps the model learn your current system's normal behavior
"""

import pandas as pd
from sklearn.ensemble import IsolationForest
import joblib
import os
from datetime import datetime

def update_model():
    print("="*60)
    print("🔄 FlowLens AI Model Update")
    print("="*60)
    
    data_path = "data/system_metrics.csv"
    
    # Load existing data
    if not os.path.exists(data_path):
        print("❌ No data file found. Run the system logger first.")
        return
    
    data = pd.read_csv(data_path)
    print(f"\n📊 Loaded {len(data)} data points")
    
    # Use only recent data (last 500 samples) for better accuracy
    recent_data = data.tail(500)
    print(f"📅 Using last 500 samples for training")
    print(f"\nData Statistics:")
    print(recent_data.describe())
    
    # Train new model with less contamination (fewer false positives)
    print(f"\n🤖 Training new Isolation Forest model...")
    print(f"   Contamination: 0.03 (was 0.05)")
    
    model = IsolationForest(
        contamination=0.03,  # Reduced from 0.05 to flag fewer anomalies
        random_state=42,
        n_estimators=100
    )
    model.fit(recent_data)
    
    # Save model
    model_path = "ml/model.pkl"
    
    # Backup old model
    if os.path.exists(model_path):
        backup_path = f"ml/model_backup_{int(datetime.now().timestamp())}.pkl"
        os.rename(model_path, backup_path)
        print(f"💾 Backed up old model to {backup_path}")
    
    joblib.dump(model, model_path)
    
    print(f"\n✅ Model updated successfully!")
    print(f"📁 Saved to: {model_path}")
    print(f"📊 Trained on {len(recent_data)} recent samples")
    print(f"🎯 Contamination rate: 3% (expects 3% of data to be anomalous)")
    
    # Test the new model
    print(f"\n🧪 Testing new model with sample data...")
    
    test_cases = [
        ("Your Current Usage", recent_data.iloc[-1]),
        ("Low Usage", pd.Series({"cpu": 15, "memory": 65, "disk": 87, "network": 50000000})),
        ("High Usage", pd.Series({"cpu": 50, "memory": 85, "disk": 93, "network": 80000000})),
    ]
    
    for name, sample in test_cases:
        test_df = pd.DataFrame([sample])
        prediction = model.predict(test_df)[0]
        score = model.decision_function(test_df)[0]
        status = "ANOMALY" if prediction == -1 else "NORMAL"
        print(f"   {name}: {status} (score: {score:.4f})")
    
    print(f"\n✨ Model update complete!")
    print(f"💡 Restart FlowLens AI to use the new model")

if __name__ == "__main__":
    update_model()
