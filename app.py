import os
import json
import numpy as np
import pandas as pd
import joblib
from flask import Flask, request, jsonify, send_from_directory

app = Flask(__name__, static_folder="static", static_url_path="")

# Load the trained model and feature importances
MODEL_PATH = "model.pkl"
IMPORTANCES_PATH = "feature_importances.json"

if not os.path.exists(MODEL_PATH):
    raise FileNotFoundError(f"Model file {MODEL_PATH} not found. Run train_model.py first.")

model = joblib.load(MODEL_PATH)

feature_importances = {}
if os.path.exists(IMPORTANCES_PATH):
    with open(IMPORTANCES_PATH, "r") as f:
        feature_importances = json.load(f)

# Define expected features and validation rules
VALIDATION_RULES = {
    "age": {"type": float, "min": 1.0, "max": 120.0, "desc": "Age in years (1 - 120)"},
    "sex": {"type": int, "allowed": [0, 1], "desc": "Sex (0 = Female, 1 = Male)"},
    "cp": {"type": int, "allowed": [1, 2, 3, 4], "desc": "Chest Pain Type (1 = Typical Angina, 2 = Atypical Angina, 3 = Non-Anginal, 4 = Asymptomatic)"},
    "trestbps": {"type": float, "min": 50.0, "max": 250.0, "desc": "Resting Blood Pressure in mm Hg (50 - 250)"},
    "chol": {"type": float, "min": 80.0, "max": 600.0, "desc": "Serum Cholesterol in mg/dl (80 - 600)"},
    "fbs": {"type": int, "allowed": [0, 1], "desc": "Fasting Blood Sugar > 120 mg/dl (0 = No, 1 = Yes)"},
    "restecg": {"type": int, "allowed": [0, 1, 2], "desc": "Resting ECG Results (0 = Normal, 1 = ST-T Wave Abnormality, 2 = Left Ventricular Hypertrophy)"},
    "thalach": {"type": float, "min": 50.0, "max": 250.0, "desc": "Maximum Heart Rate Achieved (50 - 250)"},
    "exang": {"type": int, "allowed": [0, 1], "desc": "Exercise Induced Angina (0 = No, 1 = Yes)"},
    "oldpeak": {"type": float, "min": 0.0, "max": 10.0, "desc": "ST Depression Induced by Exercise (0 - 10)"},
    "slope": {"type": int, "allowed": [1, 2, 3], "desc": "Slope of the Peak Exercise ST Segment (1 = Upsloping, 2 = Flat, 3 = Downsloping)"},
    "ca": {"type": int, "allowed": [0, 1, 2, 3], "desc": "Number of Major Vessels Colored by Fluoroscopy (0 - 3)"},
    "thal": {"type": float, "allowed": [3.0, 6.0, 7.0], "desc": "Thalassemia Type (3 = Normal, 6 = Fixed Defect, 7 = Reversible Defect)"}
}

FEATURE_ORDER = [
    "age", "sex", "cp", "trestbps", "chol", "fbs", "restecg", 
    "thalach", "exang", "oldpeak", "slope", "ca", "thal"
]

@app.route("/")
def index():
    """Serve the index.html page from the static directory."""
    return app.send_static_file("index.html")

@app.route("/api/predict", methods=["POST"])
def predict():
    """
    Predict cardiovascular disease risk.
    Expects JSON containing all 13 features.
    """
    if not request.is_json:
        return jsonify({"error": "Request must be JSON"}), 400
    
    data = request.get_json()
    errors = {}
    validated_data = {}
    
    # Validate each field
    for field, rule in VALIDATION_RULES.items():
        if field not in data:
            errors[field] = f"Missing field. Expected: {rule['desc']}"
            continue
            
        val = data[field]
        
        # Check type and convert
        try:
            val = rule["type"](val)
        except (ValueError, TypeError):
            errors[field] = f"Invalid type. Expected numeric. Description: {rule['desc']}"
            continue
            
        # Check bounds/allowed values
        if "min" in rule and val < rule["min"]:
            errors[field] = f"Value is too low. Minimum: {rule['min']}. Description: {rule['desc']}"
        elif "max" in rule and val > rule["max"]:
            errors[field] = f"Value is too high. Maximum: {rule['max']}. Description: {rule['desc']}"
        elif "allowed" in rule and val not in rule["allowed"]:
            # Float handling for thal (allow e.g. 3 or 3.0)
            if rule["type"] == float:
                if not any(np.isclose(val, allowed_val) for allowed_val in rule["allowed"]):
                    errors[field] = f"Invalid value. Allowed: {rule['allowed']}. Description: {rule['desc']}"
            else:
                errors[field] = f"Invalid value. Allowed: {rule['allowed']}. Description: {rule['desc']}"
                
        if field not in errors:
            validated_data[field] = val

    if errors:
        return jsonify({
            "status": "error",
            "message": "Validation failed on input parameters.",
            "errors": errors
        }), 400
        
    # Format validated data as a DataFrame for prediction
    # Ensure correct feature order
    input_df = pd.DataFrame([validated_data])[FEATURE_ORDER]
    
    try:
        # Run model prediction
        risk_probability = model.predict_proba(input_df)[0][1]
        prediction = int(model.predict(input_df)[0])
        
        # Classify risk category
        if risk_probability < 0.35:
            risk_category = "Low"
        elif risk_probability < 0.70:
            risk_category = "Moderate"
        else:
            risk_category = "High"
            
        # Clinical risk factors summary
        risk_factors = []
        if validated_data["trestbps"] > 130:
            risk_factors.append({
                "parameter": "trestbps",
                "label": "Elevated Resting Blood Pressure",
                "value": f"{validated_data['trestbps']} mm Hg",
                "threshold": "> 130 mm Hg",
                "severity": "moderate" if validated_data["trestbps"] <= 140 else "high"
            })
            
        if validated_data["chol"] > 200:
            risk_factors.append({
                "parameter": "chol",
                "label": "High Serum Cholesterol",
                "value": f"{validated_data['chol']} mg/dl",
                "threshold": "> 200 mg/dl",
                "severity": "moderate" if validated_data["chol"] <= 240 else "high"
            })
            
        if validated_data["fbs"] == 1:
            risk_factors.append({
                "parameter": "fbs",
                "label": "High Fasting Blood Sugar",
                "value": "> 120 mg/dl",
                "threshold": "<= 120 mg/dl",
                "severity": "moderate"
            })
            
        if validated_data["oldpeak"] > 1.0:
            risk_factors.append({
                "parameter": "oldpeak",
                "label": "Exercise-Induced ST Depression",
                "value": str(validated_data["oldpeak"]),
                "threshold": "<= 1.0",
                "severity": "moderate" if validated_data["oldpeak"] <= 2.0 else "high"
            })
            
        if validated_data["thalach"] < 100:
            risk_factors.append({
                "parameter": "thalach",
                "label": "Low Maximum Heart Rate",
                "value": str(validated_data["thalach"]),
                "threshold": "> 100 bpm",
                "severity": "high"
            })
            
        if validated_data["exang"] == 1:
            risk_factors.append({
                "parameter": "exang",
                "label": "Exercise-Induced Angina",
                "value": "Yes",
                "threshold": "No",
                "severity": "high"
            })
            
        if validated_data["ca"] > 0:
            risk_factors.append({
                "parameter": "ca",
                "label": "Major Vessels Colored by Fluoroscopy",
                "value": str(validated_data["ca"]),
                "threshold": "0",
                "severity": "moderate" if validated_data["ca"] == 1 else "high"
            })
            
        if validated_data["thal"] in [6.0, 7.0]:
            thal_label = "Fixed Defect" if validated_data["thal"] == 6.0 else "Reversible Defect"
            risk_factors.append({
                "parameter": "thal",
                "label": f"Thalassemia ({thal_label})",
                "value": thal_label,
                "threshold": "Normal",
                "severity": "high"
            })
            
        return jsonify({
            "status": "success",
            "prediction": prediction,
            "risk_probability": round(float(risk_probability), 4),
            "risk_category": risk_category,
            "risk_factors": risk_factors,
            "feature_importance": feature_importances
        })
        
    except Exception as e:
        return jsonify({
            "status": "error",
            "message": f"Inference failed: {str(e)}"
        }), 500

if __name__ == "__main__":
    # Ensure static directories exist
    os.makedirs(os.path.join("static", "css"), exist_ok=True)
    os.makedirs(os.path.join("static", "js"), exist_ok=True)
    
    print("Starting Flask web server on port 5000...")
    app.run(host="127.0.0.1", port=5000, debug=True)
