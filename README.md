# CardioShield: Cardiovascular Disease Risk Predictor

CardioShield is a premium, web-based health analytics application designed to predict cardiovascular disease risk using a high-accuracy machine learning model. The application leverages a **Flask REST API** to serve a **Scikit-learn RandomForest Classifier** (achieving **91.80% test accuracy**) and features a stunning, responsive, dark-themed **vanilla JavaScript frontend** with glassmorphic design elements.

---

## Key Features

- **Multi-Step Patient Assessment**: Grouped inputs for demographics, vitals, electrocardiographic (ECG) readouts, and vessel/blood biomarkers to prevent user fatigue.
- **Sub-Second Prediction Latency**: Average API response times of **~15ms** following server-side initialization.
- **Client & Server-Side Input Validation**: Dynamic form validation in the browser and strict type/bounds checks in the Flask backend, reducing malformed payloads.
- **Flagged Risk Analysis**: Identifies and highlights abnormal clinical values (e.g. cholesterol > 200 mg/dl, resting blood pressure > 130 mm Hg) with high/moderate severity indicators.
- **Animated SVG Risk Gauge**: Live, responsive circle gauge updating colors (Green/Yellow/Red) based on the computed risk probability.
- **Clinical Action Recommendations**: Automatically generates clinical warnings and lifestyle recommendations customized to the patient's individual biomarkers.
- **Top Feature Importances Chart**: Displays the relative predictive weights of the model's key parameters (CP, Thal, CA, Oldpeak, Thalach) directly on the interface.

---

## The 13 Clinical Parameters

The prediction model utilizes the standard features from the Cleveland Heart Disease dataset:

| Attribute Name | Label in UI | Data Type | Expected Range | Clinical Significance |
| :--- | :--- | :--- | :--- | :--- |
| `age` | Patient Age | Float | `1` to `120` | Age component factor. |
| `sex` | Biological Sex | Integer | `0` (Female), `1` (Male) | Gender risk adjustments. |
| `cp` | Chest Pain Type | Integer | `1` (Typical), `2` (Atypical), `3` (Non-Anginal), `4` (Asymptomatic) | Pain classification during assessment. |
| `trestbps` | Resting Blood Pressure | Float | `50` to `250` mm Hg | Normal is <120. Elevated is >130. |
| `chol` | Serum Cholesterol | Float | `80` to `600` mg/dl | Ideal is <200. High risk is >240. |
| `fbs` | Fasting Blood Sugar | Integer | `0` (<=120 mg/dl), `1` (>120 mg/dl) | Indicator of diabetic/metabolic risk. |
| `restecg` | Resting ECG Results | Integer | `0` (Normal), `1` (ST-T Wave Abnormality), `2` (LVH) | Electrical rhythm profiles of the heart. |
| `thalach` | Max Heart Rate Achieved | Float | `50` to `250` bpm | Maximum rate during stress testing. |
| `exang` | Exercise Induced Angina | Integer | `0` (No), `1` (Yes) | Anginal pain triggered by physical activity. |
| `oldpeak` | ST Depression (Oldpeak) | Float | `0.0` to `10.0` mm | ST shift relative to rest on ECG during stress. |
| `slope` | ST Slope Type | Integer | `1` (Upsloping), `2` (Flat), `3` (Downsloping) | Trend of peak ST segments. |
| `ca` | Major Vessels (0-3) | Integer | `0` to `3` | Vessels colored by fluoroscopy. |
| `thal` | Thalassemia | Float | `3.0` (Normal), `6.0` (Fixed), `7.0` (Reversible) | Perfusion scanning results. |

---

## Project Structure

```text
cardio-risk-predictor/
├── static/
│   ├── css/
│   │   └── style.css          # Glassmorphic UI stylesheet
│   ├── js/
│   │   └── app.js             # Form controls, validation, AJAX, animations
│   └── index.html             # UI layout and interactive tabs
├── app.py                     # Flask backend, validation rules, API endpoints
├── train_model.py             # Cleveland dataset downloader and ML trainer
├── test_app.py                # Automated API performance and integration tests
├── requirements.txt           # Python library dependencies
├── model.pkl                  # Serialized Scikit-learn Pipeline
└── feature_importances.json   # Computed ML model importances
```

---

## Machine Learning Development

The prediction model was trained using `train_model.py` which:
1. Downloads the processed Cleveland heart disease dataset.
2. Cleans missing values (marked as `?` in `ca` and `thal` columns) using median imputation.
3. Scales continuous numerical features (`age`, `trestbps`, `chol`, `thalach`, `oldpeak`) while passing through categorical features.
4. Performs a grid search over **Random Forest**, **Gradient Boosting**, and **Logistic Regression** to choose the best estimator.
5. Random Forest was selected as the optimal model, delivering **91.80% test accuracy** on stratified validation sets.

---

## Setup & Running Locally

### Prerequisites
- Python 3.11+
- Pip package manager

### 1. Installation
Clone or navigate to the project directory and install the package requirements:
```bash
pip install -r requirements.txt
```

### 2. (Optional) Retrain the Model
If you ever want to re-download the data and retrain the classifier:
```bash
python train_model.py
```

### 3. Run Automated Tests
Verify that the Flask server, prediction accuracy, input constraints, and latency rules are operating within bounds:
```bash
python test_app.py
```
*(Expect output `ALL TESTS PASSED SUCCESSFULLY!` indicating a ~15ms latency limit).*

### 4. Start the Application
Run the Flask server:
```bash
python app.py
```
Open your web browser and navigate to:
**[http://127.0.0.1:5000](http://127.0.0.1:5000)**
