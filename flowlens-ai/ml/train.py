import pandas as pd
from sklearn.ensemble import IsolationForest
import joblib
import os
import traceback

def train_model():
    try:
        data_path = "data/system_metrics.csv"
        
        # Check if data file exists
        if not os.path.exists(data_path):
            raise FileNotFoundError(f"Data file not found: {data_path}. Please run system_logger.py first.")
        
        print(f"📊 Loading data from {data_path}...")
        data = pd.read_csv(data_path)
        
        # Validate data
        if data.empty:
            raise ValueError("Data file is empty. Please collect more system metrics.")
        
        if len(data) < 10:
            print(f"⚠️  Warning: Only {len(data)} data points. Recommend at least 100 for better accuracy.")
        
        print(f"✅ Loaded {len(data)} data points")
        print(f"📋 Columns: {list(data.columns)}")
        
        # Train model
        print("🤖 Training Isolation Forest model...")
        model = IsolationForest(contamination=0.05, random_state=42)
        model.fit(data)
        
        # Save model
        model_path = "ml/model.pkl"
        os.makedirs("ml", exist_ok=True)
        joblib.dump(model, model_path)
        
        print(f"✅ Model trained successfully and saved to {model_path}")
        print(f"📊 Model trained on {len(data)} samples with features: {list(data.columns)}")
        
    except FileNotFoundError as e:
        print(f"❌ File error: {str(e)}")
        traceback.print_exc()
        raise
    except pd.errors.EmptyDataError:
        print("❌ Data file is empty or corrupted")
        print("   Solution: Run 'python collector/system_logger.py' for 10-15 minutes first")
        traceback.print_exc()
        raise
    except ValueError as e:
        print(f"❌ Data validation error: {str(e)}")
        traceback.print_exc()
        raise
    except Exception as e:
        print(f"❌ Unexpected error during training: {type(e).__name__} - {str(e)}")
        traceback.print_exc()
        raise

if __name__ == "__main__":
    train_model()