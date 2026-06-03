// CardioShield Frontend Controller

document.addEventListener("DOMContentLoaded", () => {
    // DOM Elements
    const form = document.getElementById("predictor-form");
    const tabs = document.querySelectorAll(".tab-btn");
    const tabContents = document.querySelectorAll(".tab-content");
    const btnNext = document.getElementById("btn-next-tab");
    const btnPrev = document.getElementById("btn-prev");
    const btnSubmit = document.getElementById("btn-submit");
    const btnReset = document.getElementById("btn-reset");

    const awaitingContainer = document.getElementById("awaiting-container");
    const loadingContainer = document.getElementById("loading-container");
    const resultsContainer = document.getElementById("results-container");

    const gaugeFill = document.getElementById("gauge-fill-arc");
    const riskScoreVal = document.getElementById("risk-score-value");
    const riskCatVal = document.getElementById("risk-category-value");
    const predOutcome = document.getElementById("pred-outcome");
    const predDesc = document.getElementById("pred-desc");
    const factorsList = document.getElementById("factors-list");
    const noFactorsMsg = document.getElementById("no-factors-msg");
    const recommendationsList = document.getElementById("recommendations-list");
    const importanceBars = document.getElementById("importance-bars");
    const timestampReport = document.getElementById("timestamp-report");

    // Human-readable names for feature importance
    const featureLabels = {
        "cp": "Chest Pain Profile",
        "thal": "Myocardial Perfusion (Thal)",
        "ca": "Major Vessels Colored",
        "oldpeak": "Exercise ST Depression",
        "thalach": "Max Heart Rate Achieved",
        "exang": "Exercise Induced Angina",
        "age": "Age Component",
        "chol": "Serum Cholesterol",
        "slope": "Peak ST Segment Slope",
        "trestbps": "Resting Blood Pressure",
        "sex": "Biological Sex",
        "restecg": "Resting ECG Profile",
        "fbs": "Fasting Blood Sugar"
    };

    // Tab Flow Navigation Control
    const tabOrder = ["tab-demographics", "tab-clinical", "tab-tests"];
    let currentTabIdx = 0;

    function showTab(index) {
        currentTabIdx = index;
        const targetTabId = tabOrder[index];

        // Update tab buttons
        tabs.forEach(tab => {
            if (tab.getAttribute("data-tab") === targetTabId) {
                tab.classList.add("active");
            } else {
                tab.classList.remove("active");
            }
        });

        // Update tab content displays
        tabContents.forEach(content => {
            if (content.id === targetTabId) {
                content.classList.add("active");
            } else {
                content.classList.remove("active");
            }
        });

        // Update buttons state
        if (index === 0) {
            btnPrev.style.display = "none";
        } else {
            btnPrev.style.display = "flex";
        }

        if (index === tabOrder.length - 1) {
            btnNext.style.display = "none";
            btnSubmit.style.display = "flex";
        } else {
            btnNext.style.display = "flex";
            btnSubmit.style.display = "none";
        }
    }

    // Event listener for tab headers clicking
    tabs.forEach((tab, index) => {
        tab.addEventListener("click", () => {
            // Before switching tabs, validate fields in the current tab
            if (index > currentTabIdx) {
                // If skipping ahead, validate all tabs in between
                for (let i = currentTabIdx; i < index; i++) {
                    if (!validateTab(i)) {
                        return; // Prevent switching if current tab is invalid
                    }
                }
            }
            showTab(index);
        });
    });

    btnNext.addEventListener("click", () => {
        if (validateTab(currentTabIdx)) {
            showTab(currentTabIdx + 1);
        }
    });

    btnPrev.addEventListener("click", () => {
        showTab(currentTabIdx - 1);
    });

    // Validation Rules & Error Display
    const validationRules = {
        age: { required: true, min: 1, max: 120, msg: "Please enter a valid age between 1 and 120." },
        sex: { required: true, msg: "Please select biological sex." },
        trestbps: { required: true, min: 50, max: 250, msg: "Please enter resting blood pressure between 50 and 250 mm Hg." },
        chol: { required: true, min: 80, max: 600, msg: "Please enter cholesterol levels between 80 and 600 mg/dl." },
        cp: { required: true, msg: "Please select chest pain type." },
        restecg: { required: true, msg: "Please select resting ECG results." },
        thalach: { required: true, min: 50, max: 250, msg: "Please enter maximum heart rate between 50 and 250 bpm." },
        slope: { required: true, msg: "Please select ST slope." },
        oldpeak: { required: true, min: 0, max: 10, msg: "Please enter ST depression between 0.0 and 10.0 mm." },
        ca: { required: true, msg: "Please select number of major vessels." },
        thal: { required: true, msg: "Please select thalassemia scan profile." }
    };

    function validateField(fieldId) {
        const input = document.getElementById(fieldId);
        const rule = validationRules[fieldId];
        const errorSpan = document.getElementById(`err-${fieldId}`);
        if (!input || !rule) return true;

        let val = input.value.trim();
        let isValid = true;
        let errorMsg = "";

        if (rule.required && val === "") {
            isValid = false;
            errorMsg = rule.msg;
        } else if (val !== "") {
            const numericVal = parseFloat(val);
            if (rule.min !== undefined && numericVal < rule.min) {
                isValid = false;
                errorMsg = rule.msg;
            }
            if (rule.max !== undefined && numericVal > rule.max) {
                isValid = false;
                errorMsg = rule.msg;
            }
        }

        if (errorSpan) {
            if (!isValid) {
                errorSpan.textContent = errorMsg;
                input.classList.add("input-error");
            } else {
                errorSpan.textContent = "";
                input.classList.remove("input-error");
            }
        }

        return isValid;
    }

    function validateTab(index) {
        let isTabValid = true;
        const tabId = tabOrder[index];
        const fields = document.getElementById(tabId).querySelectorAll("input, select");

        // Validate each input field in the specific tab content area
        fields.forEach(field => {
            if (field.name && validationRules[field.name]) {
                const isValid = validateField(field.name);
                if (!isValid) {
                    isTabValid = false;
                }
            }
        });

        return isTabValid;
    }

    // Add live blur validation to fields
    Object.keys(validationRules).forEach(fieldId => {
        const input = document.getElementById(fieldId);
        if (input) {
            input.addEventListener("blur", () => validateField(fieldId));
            input.addEventListener("input", () => {
                const errorSpan = document.getElementById(`err-${fieldId}`);
                if (errorSpan && errorSpan.textContent !== "") {
                    validateField(fieldId);
                }
            });
        }
    });

    // Form Submission Handler
    form.addEventListener("submit", (e) => {
        e.preventDefault();

        // Final validation check across all inputs
        let isFormValid = true;
        for (let i = 0; i < tabOrder.length; i++) {
            if (!validateTab(i)) {
                isFormValid = false;
                showTab(i); // Navigate to the tab that contains the error
                break;
            }
        }

        if (!isFormValid) return;

        // Collect and build request payload
        const formData = new FormData(form);
        const payload = {};

        // Parse text values into integers/floats based on validation types
        Object.keys(validationRules).forEach(key => {
            const rule = validationRules[key];
            const val = formData.get(key);
            if (rule.min !== undefined) {
                payload[key] = parseFloat(val);
            } else {
                payload[key] = parseInt(val, 10);
            }
        });

        // Fasting blood sugar (radio check)
        const fbsVal = document.querySelector('input[name="fbs"]:checked').value;
        payload["fbs"] = parseInt(fbsVal, 10);

        // Exercise induced angina (radio check)
        const exangVal = document.querySelector('input[name="exang"]:checked').value;
        payload["exang"] = parseInt(exangVal, 10);

        // Trigger loading screen
        awaitingContainer.classList.add("hidden");
        resultsContainer.classList.add("hidden");
        loadingContainer.classList.remove("hidden");

        // Send POST to Flask REST API
        const startTime = Date.now();
        fetch("/api/predict", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(payload)
        })
        .then(response => {
            if (!response.ok) {
                return response.json().then(errData => {
                    throw new Error(errData.message || "Diagnostic API call failed.");
                });
            }
            return response.json();
        })
        .then(data => {
            const latency = ((Date.now() - startTime) / 1000).toFixed(2);
            console.log(`Diagnostic engine resolved in ${latency}s.`);

            // Display result panel
            setTimeout(() => {
                loadingContainer.classList.add("hidden");
                resultsContainer.classList.remove("hidden");
                renderReport(data, payload);
            }, 800); // Small artificial delay (800ms) for premium feeling
        })
        .catch(err => {
            console.error("API error:", err);
            loadingContainer.classList.add("hidden");
            awaitingContainer.classList.remove("hidden");
            alert(`Analytical Error: ${err.message}`);
        });
    });

    // Render Risk Assessment Report
    function renderReport(data, inputs) {
        // 1. Set timestamp
        const now = new Date();
        timestampReport.textContent = `Generated: ${now.toLocaleDateString()} ${now.toLocaleTimeString()}`;

        // 2. Animate Risk Gauge
        const riskPct = data.risk_probability * 100;
        riskScoreVal.textContent = `${riskPct.toFixed(1)}%`;
        riskCatVal.textContent = `${data.risk_category} Risk`;

        // SVGGauge calculation: Dasharray = 251.2
        // Dashoffset = Dasharray - (Dasharray * Pct / 100)
        const dashOffset = 251.2 - (251.2 * data.risk_probability);
        gaugeFill.style.strokeDashoffset = dashOffset;

        // Set Gauge colors dynamically based on category
        let colorTheme = "var(--accent-color)";
        let textClass = "";

        if (data.risk_category === "Low") {
            colorTheme = "var(--success-color)";
            gaugeFill.style.stroke = "var(--success-color)";
            riskScoreVal.style.color = "var(--success-color)";
            riskCatVal.style.color = "var(--success-color)";
        } else if (data.risk_category === "Moderate") {
            colorTheme = "var(--warning-color)";
            gaugeFill.style.stroke = "var(--warning-color)";
            riskScoreVal.style.color = "var(--warning-color)";
            riskCatVal.style.color = "var(--warning-color)";
        } else {
            colorTheme = "var(--danger-color)";
            gaugeFill.style.stroke = "var(--danger-color)";
            riskScoreVal.style.color = "var(--danger-color)";
            riskCatVal.style.color = "var(--danger-color)";
        }

        // 3. Prediction Outcomes
        if (data.prediction === 1) {
            predOutcome.textContent = "Positive Indicators";
            predOutcome.style.color = "var(--danger-color)";
            predDesc.textContent = "Higher likelihood of coronary disease.";
            document.getElementById("card-prediction").style.borderLeft = "3px solid var(--danger-color)";
        } else {
            predOutcome.textContent = "Negative Profile";
            predOutcome.style.color = "var(--success-color)";
            predDesc.textContent = "No standard cardiovascular markers detected.";
            document.getElementById("card-prediction").style.borderLeft = "3px solid var(--success-color)";
        }

        // 4. Clinical Findings / Flagged Factors
        factorsList.innerHTML = "";
        if (data.risk_factors && data.risk_factors.length > 0) {
            noFactorsMsg.classList.add("hidden");
            data.risk_factors.forEach(factor => {
                const item = document.createElement("div");
                item.className = `factor-item severity-${factor.severity || 'moderate'}`;
                
                item.innerHTML = `
                    <div class="factor-info">
                        <span class="factor-name">${factor.label}</span>
                        <span class="factor-details">Standard limit: ${factor.threshold}</span>
                    </div>
                    <span class="factor-val">${factor.value}</span>
                `;
                factorsList.appendChild(item);
            });
        } else {
            noFactorsMsg.classList.remove("hidden");
        }

        // 5. Dynamic recommendations based on metrics and risk
        recommendationsList.innerHTML = "";
        const recs = compileRecommendations(data, inputs);
        recs.forEach(rec => {
            const li = document.createElement("li");
            li.textContent = rec;
            recommendationsList.appendChild(li);
        });

        // 6. Draw Feature Importances
        importanceBars.innerHTML = "";
        if (data.feature_importance) {
            // Convert json importances to sorted array
            const sortedFeats = Object.entries(data.feature_importance)
                .sort((a, b) => b[1] - a[1])
                .slice(0, 5); // Display top 5

            // Max value for scaling widths
            const maxVal = sortedFeats[0][1];

            sortedFeats.forEach(([feat, weight]) => {
                const pct = ((weight / maxVal) * 100).toFixed(0);
                const humanName = featureLabels[feat] || feat;
                
                const row = document.createElement("div");
                row.className = "feat-bar-row";
                row.innerHTML = `
                    <div class="feat-bar-labels">
                        <span class="feat-name">${humanName}</span>
                        <span class="feat-pct">${(weight * 100).toFixed(1)}%</span>
                    </div>
                    <div class="feat-bar-bg">
                        <div class="feat-bar-fill" style="width: 0%"></div>
                    </div>
                `;
                importanceBars.appendChild(row);

                // Animate bars slightly later to allow visual entry transition
                setTimeout(() => {
                    row.querySelector(".feat-bar-fill").style.width = `${pct}%`;
                }, 100);
            });
        }
    }

    // Clinical Logic Rules for Recommendations
    function compileRecommendations(data, inputs) {
        const recs = [];
        const riskPct = data.risk_probability * 100;

        // Base risk recomendation
        if (riskPct >= 70) {
            recs.push("(Critical) Immediate consultation with a cardiologist is recommended to schedule clinical screenings (e.g. stress test, angiogram).");
        } else if (riskPct >= 35) {
            recs.push("Recommend scheduling a comprehensive cardiac workup and reviewing diagnostic metrics with a healthcare provider.");
        } else {
            recs.push("Continue routine physiological tracking and annual health physicals.");
        }

        // Vitals rules
        if (inputs.trestbps > 140) {
            recs.push("Elevated blood pressure: Advise low-sodium diet, regular aerobic exercise (150 mins/week), and potentially discuss medical management.");
        } else if (inputs.trestbps > 120) {
            recs.push("Prehypertension blood pressure range: Lifestyle modifications including dietary changes and stress reduction recommended.");
        }

        if (inputs.chol > 240) {
            recs.push("High serum cholesterol: Advise reduced intake of saturated/trans fats, high fiber diet, and clinical lipid panel follow-up.");
        } else if (inputs.chol > 200) {
            recs.push("Borderline high cholesterol: Recommend incorporating plant sterols, healthy omega-3 fats, and active cardiovascular routine.");
        }

        if (inputs.fbs === 1) {
            recs.push("High fasting blood glucose: Recommend monitoring HbA1c levels and assessing insulin resistance or metabolic profile.");
        }

        // Cardiac values rules
        if (inputs.oldpeak > 1.5) {
            recs.push("Significant ST depression observed: Indicates potential myocardial ischemia (oxygen starvation) during exercise exertion.");
        }

        if (inputs.ca > 0) {
            recs.push(`Coronary angiography indicators: Obstruction identified in ${inputs.ca} major vessel(s). Cardiovascular monitoring recommended.`);
        }

        if (inputs.thal === 7) {
            recs.push("Myocardial perfusion scan suggests reversible defect (ischemia). Exercises should be monitored under clinical supervision.");
        } else if (inputs.thal === 6) {
            recs.push("Myocardial perfusion scan suggests fixed defect (stable scar tissue). Clinical review of cardiac capacity required.");
        }

        // General wellness fallbacks
        if (recs.length < 3) {
            recs.push("Maintain a heart-healthy diet focusing on leafy greens, whole grains, lean proteins, and polyunsaturated fats.");
            recs.push("Engage in consistent moderate-intensity cardiovascular exercise to strengthen cardiac muscle wall compliance.");
        }

        return recs;
    }

    // Reset UI state
    btnReset.addEventListener("click", () => {
        form.reset();
        
        // Remove error states from form
        const errorSpans = document.querySelectorAll(".error-msg");
        errorSpans.forEach(span => span.textContent = "");
        const errorInputs = document.querySelectorAll(".input-error");
        errorInputs.forEach(input => input.classList.remove("input-error"));

        // Set gauge back to empty
        gaugeFill.style.strokeDashoffset = 251.2;

        // Reset containers
        resultsContainer.classList.add("hidden");
        loadingContainer.classList.add("hidden");
        awaitingContainer.classList.remove("hidden");

        // Go to demographics tab
        showTab(0);
    });

    // Initialize first tab
    showTab(0);
});
