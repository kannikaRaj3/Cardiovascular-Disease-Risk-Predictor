import subprocess
import time
import requests
import sys
import os

PYTHON_PATH = r"C:\Users\dell\AppData\Local\Programs\Python\Python311\python.exe"
API_URL = "http://127.0.0.1:5000/api/predict"

# 13 clinical parameters
# Healthy Profile (Low Risk)
HEALTHY_PATIENT = {
    "age": 35,
    "sex": 0,          # Female
    "cp": 1,           # Typical Angina (low risk predictor relative to others, or normal)
    "trestbps": 115,   # Healthy BP
    "chol": 180,       # Desirable cholesterol
    "fbs": 0,          # Normal sugar
    "restecg": 0,      # Normal ECG
    "thalach": 160,    # High heart rate capacity
    "exang": 0,        # No angina
    "oldpeak": 0.0,    # No depression
    "slope": 1,        # Upsloping (benign)
    "ca": 0,           # No vessels colored
    "thal": 3          # Normal
}

# Unhealthy Profile (High Risk)
UNHEALTHY_PATIENT = {
    "age": 67,
    "sex": 1,          # Male
    "cp": 4,           # Asymptomatic (classic indicator of silent risk/ischemia in this dataset)
    "trestbps": 160,   # Stage 2 Hypertension
    "chol": 286,       # High Cholesterol
    "fbs": 1,          # High sugar
    "restecg": 2,      # Ventricular Hypertrophy
    "thalach": 108,    # Low max heart rate
    "exang": 1,        # Exercise angina
    "oldpeak": 1.5,    # ST depression
    "slope": 2,        # Flat ST slope
    "ca": 3,           # 3 major vessels blocked
    "thal": 7          # Reversible defect
}

# Out of range test inputs
INVALID_PATIENT = {
    "age": 150,        # Out of bounds (1-120)
    "sex": 3,          # Allowed [0, 1]
    "cp": 0,           # Allowed [1, 2, 3, 4]
    "trestbps": 40,    # Out of bounds (50-250)
    "chol": 700,       # Out of bounds (80-600)
    "fbs": 0,
    "restecg": 0,
    "thalach": 140,
    "exang": 0,
    "oldpeak": -1.0,   # Out of bounds (0-10)
    "slope": 1,
    "ca": 0,
    "thal": 5.0        # Allowed [3.0, 6.0, 7.0]
}

def run_tests():
    print("Starting Flask application as a background subprocess...")
    server_process = subprocess.Popen(
        [PYTHON_PATH, "app.py"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        cwd=os.getcwd()
    )
    
    # Wait for the server to start up
    print("Waiting 3 seconds for server startup...")
    time.sleep(3)
    
    # Run a warm-up request to eliminate cold start overhead
    print("Running a warm-up request to initialize Flask modules...")
    try:
        requests.post(API_URL, json=HEALTHY_PATIENT)
        print("Warm-up complete.")
    except Exception as e:
        print(f"Warm-up failed: {e}")
        
    tests_failed = 0
    
    try:
        # Test 1: Healthy Patient prediction
        print("\n--- Running Test 1: Healthy Patient (Expected: Low Risk, negative prediction) ---")
        start_time = time.time()
        response = requests.post(API_URL, json=HEALTHY_PATIENT)
        latency = time.time() - start_time
        
        print(f"Status Code: {response.status_code}")
        print(f"Response Time: {latency:.4f} seconds")
        
        if response.status_code != 200:
            print("FAILED: Expected 200 OK response.")
            tests_failed += 1
        else:
            data = response.json()
            print("API Response:")
            print(f"  Status: {data.get('status')}")
            print(f"  Prediction: {data.get('prediction')} (0 = Negative)")
            print(f"  Risk Probability: {data.get('risk_probability') * 100:.2f}%")
            print(f"  Risk Category: {data.get('risk_category')}")
            print(f"  Flagged Risk Factors: {len(data.get('risk_factors', []))}")
            
            if data.get('prediction') != 0:
                print("WARNING/FAILED: Expected prediction 0 for healthy patient.")
                tests_failed += 1
            if latency >= 2.0:
                print("FAILED: Latency exceeded 2-second response threshold limit.")
                tests_failed += 1
                
        # Test 2: Unhealthy Patient prediction
        print("\n--- Running Test 2: Unhealthy Patient (Expected: High Risk, positive prediction) ---")
        start_time = time.time()
        response = requests.post(API_URL, json=UNHEALTHY_PATIENT)
        latency = time.time() - start_time
        
        print(f"Status Code: {response.status_code}")
        print(f"Response Time: {latency:.4f} seconds")
        
        if response.status_code != 200:
            print("FAILED: Expected 200 OK response.")
            tests_failed += 1
        else:
            data = response.json()
            print("API Response:")
            print(f"  Status: {data.get('status')}")
            print(f"  Prediction: {data.get('prediction')} (1 = Positive)")
            print(f"  Risk Probability: {data.get('risk_probability') * 100:.2f}%")
            print(f"  Risk Category: {data.get('risk_category')}")
            print(f"  Flagged Risk Factors: {len(data.get('risk_factors', []))}")
            
            if data.get('prediction') != 1:
                print("WARNING/FAILED: Expected prediction 1 for unhealthy patient.")
                tests_failed += 1
            if latency >= 2.0:
                print("FAILED: Latency exceeded 2-second response threshold limit.")
                tests_failed += 1
                
        # Test 3: Validation failure detection
        print("\n--- Running Test 3: Invalid Input Boundaries (Expected: 400 Bad Request) ---")
        response = requests.post(API_URL, json=INVALID_PATIENT)
        print(f"Status Code: {response.status_code}")
        
        if response.status_code != 400:
            print("FAILED: Expected 400 Bad Request for out-of-range parameters.")
            tests_failed += 1
        else:
            data = response.json()
            print("API Error Response:")
            print(f"  Status: {data.get('status')}")
            print(f"  Message: {data.get('message')}")
            print("  Identified Parameter Errors:")
            for field, err in data.get('errors', {}).items():
                print(f"    - {field}: {err}")
                
            # Verify we captured errors for fields
            expected_failed_fields = ["age", "sex", "cp", "trestbps", "chol", "oldpeak", "thal"]
            for field in expected_failed_fields:
                if field not in data.get('errors', {}):
                    print(f"FAILED: Expected validation error on field: {field}")
                    tests_failed += 1
                    
        # Test 4: Missing field validation
        print("\n--- Running Test 4: Missing Parameters (Expected: 400 Bad Request) ---")
        incomplete_patient = HEALTHY_PATIENT.copy()
        del incomplete_patient["age"]
        del incomplete_patient["chol"]
        
        response = requests.post(API_URL, json=incomplete_patient)
        print(f"Status Code: {response.status_code}")
        
        if response.status_code != 400:
            print("FAILED: Expected 400 Bad Request for incomplete parameters.")
            tests_failed += 1
        else:
            data = response.json()
            print("API Error Response (Missing fields):")
            print(f"  Status: {data.get('status')}")
            for field, err in data.get('errors', {}).items():
                print(f"    - {field}: {err}")
            
            if "age" not in data.get('errors', {}) or "chol" not in data.get('errors', {}):
                print("FAILED: Expected missing errors for age and chol.")
                tests_failed += 1
                
    finally:
        print("\nTerminating Flask application server process...")
        server_process.terminate()
        try:
            server_process.wait(timeout=5)
            print("Flask server process terminated cleanly.")
        except subprocess.TimeoutExpired:
            server_process.kill()
            print("Flask server process forcefully killed.")
            
    print("\n--- Verification Summary ---")
    if tests_failed == 0:
        print("ALL TESTS PASSED SUCCESSFULLY! The application meets accuracy and performance limits.")
        sys.exit(0)
    else:
        print(f"FAILED: {tests_failed} test verifications failed.")
        sys.exit(1)

if __name__ == "__main__":
    run_tests()
