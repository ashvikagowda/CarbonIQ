# 🌿 CarbonIQ – AI-Based Carbon Footprint Optimiser

**Track. Analyse. Reduce.**

CarbonIQ is an AI-powered sustainability platform designed to estimate carbon emissions, identify waste materials using computer vision, and forecast energy consumption to recommend potential energy-saving strategies.

The platform combines Machine Learning, Computer Vision and environmental data to support smarter sustainability decisions.

---

## ✨ Key Features

### 🌍 1. Carbon Footprint Calculator
- Calculates estimated emissions from electricity consumption, transportation and food activities.
- Uses a CSV-based emission-factor database.
- Displays emission estimates, emission factors, reference years and sources.
- Supports electricity, petrol, diesel, rice and vegetables.
- Waste emission factors can be added when treatment-specific data is available.

### ♻️ 2. AI-Based Waste Detection
- Uses a custom-trained YOLO11 object detection model.
- Identifies waste materials from uploaded images.
- Displays detected waste categories and confidence scores.
- Uses a trained model based on the TACO waste dataset.

### ⚡ 3. Energy Forecasting and Optimisation
- Uses a Random Forest Regression model to forecast electricity consumption.
- Generates a 30-day energy forecast.
- Compares different energy-saving scenarios:
  - LED Lighting
  - HVAC Scheduling
  - Standby Power Control
  - Combined Optimisation
- Estimates potential energy savings and avoided carbon emissions.
- Generates CSV and JSON reports.

**Note:** When historical energy data is unavailable, the application uses clearly labelled simulated demonstration data. Optimisation percentages are illustrative assumptions, not guaranteed real-world savings.

---

## 🛠️ Technology Stack

| Component | Technology |
|---|---|
| Frontend and Dashboard | Streamlit |
| Programming Language | Python |
| Waste Detection | YOLO11 |
| Energy Forecasting | Random Forest |
| Data Processing | Pandas, NumPy |
| Machine Learning | Scikit-learn |
| Computer Vision | OpenCV, Ultralytics |
| Database | CSV-based emission factors |
| Deployment | Streamlit Community Cloud |
| Version Control | Git and GitHub |

---

## 🏗️ Project Structure

```text
CarbonIQ/
│
├── app.py
│
├── backend/
│   └── main.py
│
├── database/
│   └── emission_factors/
│       └── emission_factors.csv
│
├── frontend/
│   └── index.html
│
├── models/
│   └── vision/
│       └── taco_waste_best.pt
│
├── notebooks/
│   ├── dataset_audit.py
│   ├── dataset_check.py
│   ├── validate_taco.py
│   ├── prepare_taco_yolo.py
│   └── train_taco.py
│
├── src/
│   ├── carbon_engine/
│   │   └── carbon_calculator.py
│   │
│   ├── computer_vision/
│   │   └── waste_detector.py
│   │
│   └── optimisation/
│       └── energy_optimizer.py
│
├── reports/
│
├── requirements.txt
└── README.md
```

---

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/ashvikagowda/CarbonIQ.git
```

### 2. Navigate to the project directory

```bash
cd CarbonIQ
```

### 3. Create a virtual environment

```bash
python -m venv venv
```

Activate it:

**macOS / Linux**

```bash
source venv/bin/activate
```

**Windows**

```bash
venv\Scripts\activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Run the Streamlit application

```bash
streamlit run app.py
```

The application will open in your browser.

---

## 📊 Emission Factor Database

CarbonIQ uses a CSV-based emission-factor database.

| Activity | Emission factor | Unit |
|---|---:|---|
| Electricity | 0.710 | kg CO₂/kWh |
| Petrol car | 0.161 | kg CO₂/km |
| Diesel car | 0.160 | kg CO₂/km |
| Rice | 4.45 | kg CO₂e/kg |
| Vegetables | 0.53 | kg CO₂e/kg |

Electricity uses the CEA CO₂ Baseline Database FY 2024–25. Petrol and diesel factors refer to representative Indian sedans below 2,000 cc. Rice and vegetable factors use global-average food data.

Plastic, paper and organic waste factors are not configured because the treatment method must first be specified.

---

## 📁 Model and Dataset

**Waste Detection Model:** `models/vision/taco_waste_best.pt`

The model was trained using a prepared YOLO-format dataset derived from the TACO waste dataset.

**Energy Forecasting Model:** Random Forest Regressor.

The energy forecasting pipeline can use historical electricity consumption data when a compatible CSV is provided. Otherwise, it generates simulated demonstration data.

---

## 🚀 Deployment

CarbonIQ is configured for deployment through Streamlit Community Cloud.

1. Push the project to GitHub.
2. Open [Streamlit Community Cloud](https://share.streamlit.io/).
3. Connect your GitHub account.
4. Select the `ashvikagowda/CarbonIQ` repository.
5. Select the `main` branch.
6. Set the main file path to `app.py`.
7. Deploy the application.

---

## 🎯 Project Objective

The objective of CarbonIQ is to combine artificial intelligence and environmental analytics in one accessible platform.

By integrating carbon calculation, waste identification and energy forecasting, CarbonIQ aims to encourage informed decisions and support more sustainable practices.

---

## 👩‍💻 Project Information

**Project Name:** CarbonIQ  
**Project Title:** AI-Based Carbon Footprint Optimiser  
**Domain:** Green AI, Machine Learning, Computer Vision and Sustainability  
**Repository:** [GitHub – CarbonIQ](https://github.com/ashvikagowda/CarbonIQ)  
**Application:** [CarbonIQ – Streamlit](https://carboniq-footprint-optimizer.streamlit.app/)

---

*CarbonIQ – Technology with a purpose. 🌱*
