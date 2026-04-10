import joblib
import os
import pandas as pd
import traceback

MODEL_PATH = os.path.join("ml", "model.pkl")

try:
    if not os.path.exists(MODEL_PATH):
        raise FileNotFoundError(f"Model file not found at {MODEL_PATH}. Please run ml/train.py first.")
    
    model = joblib.load(MODEL_PATH)
    print("✅ ML model loaded successfully")
except FileNotFoundError as e:
    print(f"❌ Model file error: {str(e)}")
    raise
except Exception as e:
    print(f"❌ Error loading ML model: {type(e).__name__} - {str(e)}")
    traceback.print_exc()
    raise


def predict_values(cpu, memory, disk, network):
    try:
        data = pd.DataFrame(
            [[cpu, memory, disk, network]],
            columns=["cpu", "memory", "disk", "network"]
        )

        result = model.predict(data)[0]
        score = model.decision_function(data)[0]

        # ✅ IMPROVED: Use adaptive threshold based on severity
        # Only flag as ANOMALY if:
        # 1. Model says it's anomalous AND
        # 2. Score is significantly below threshold OR
        # 3. Resource usage is critically high
        
        is_model_anomaly = (result == -1)
        is_significant_deviation = (score < -0.12)  # More strict threshold
        is_critical_usage = (memory > 92 or disk > 97 or cpu > 92)  # Very high thresholds
        
        # Flag as ANOMALY only if truly problematic
        if is_model_anomaly and (is_significant_deviation or is_critical_usage):
            return {"status": "ANOMALY", "score": float(score)}
        else:
            return {"status": "NORMAL", "score": float(score)}
            
    except ValueError as e:
        print(f"❌ Prediction error - Feature mismatch: {str(e)}")
        print(f"   Expected features: {model.feature_names_in_ if hasattr(model, 'feature_names_in_') else 'unknown'}")
        return {"status": "ERROR", "score": 0.0}
    except Exception as e:
        print(f"❌ Unexpected error during prediction: {type(e).__name__} - {str(e)}")
        traceback.print_exc()
        return {"status": "ERROR", "score": 0.0}