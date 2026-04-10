from ml.predict import predict_values
import traceback

def predict(cpu, memory, disk, network):
    """
    Predict if current metrics are anomalous
    Returns: dict with 'status' and 'score' keys
    """
    try:
        result = predict_values(cpu, memory, disk, network)
        return result  # Return full dict, not just status
    except KeyError as e:
        print(f"❌ Error accessing prediction result: Missing key {str(e)}")
        return {"status": "ERROR", "score": 0.0}
    except Exception as e:
        print(f"❌ Error in anomaly detector: {type(e).__name__} - {str(e)}")
        traceback.print_exc()
        return {"status": "ERROR", "score": 0.0}