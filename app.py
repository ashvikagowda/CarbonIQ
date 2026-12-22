
import streamlit as st
import pandas as pd
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

st.set_page_config(
    page_title="CarbonIQ | Greener Living",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------------- DESIGN SYSTEM ----------------

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Playfair+Display:wght@500;600;700&display=swap');

.stApp {
    background: #F7F7F0;
    color: #294435;
    font-family: 'DM Sans', sans-serif;
}



from src.carbon_engine import carbon_calculator as cc

import importlib
importlib.reload(cc)

st.write("CSV PATH:", str(cc.FACTOR_FILE))
st.write("CSV EXISTS:", cc.FACTOR_FILE.exists())
st.write("LOADED ACTIVITIES:", sorted(cc.load_emission_factors().keys()))

[data-testid="stSidebar"] {
    background: #EAEFE4;
    border-right: 1px solid #DDE5D8;
}

[data-testid="stSidebar"] * {
    color: #34523D;
}

.brand {
    font-family: 'Playfair Display', serif;
    font-size: 32px;
    font-weight: 700;
    color: #315C40;
    padding: 14px 0 2px;
}

.brand span { color: #A3B98A; }

.tagline {
    color: #788878;
    font-size: 12px;
    letter-spacing: 1.5px;
    margin-bottom: 28px;
}

.hero {
    background: linear-gradient(120deg, #E4EBDD, #F0F0E5);
    padding: 35px;
    border-radius: 22px;
    border: 1px solid #DCE5D5;
    margin: 8px 0 26px;
}

.hero small {
    letter-spacing: 2px;
    color: #68836B;
    font-weight: 700;
}

.hero h1 {
    font-family: 'Playfair Display', serif;
    font-size: 42px;
    color: #294A35;
    line-height: 1.2;
    margin: 12px 0;
}

.hero p {
    color: #647665;
    font-size: 15px;
}

h1, h2, h3 {
    font-family: 'Playfair Display', serif !important;
    color: #294A35 !important;
}

[data-testid="stMetric"] {
    background: #FFFEFA;
    border: 1px solid #E4E8DD;
    padding: 19px;
    border-radius: 16px;
}

[data-testid="stMetricLabel"] {
    color: #768477;
}

[data-testid="stMetricValue"] {
    color: #426A4D;
    font-weight: 700;
}

.stButton > button {
    background: #456F50;
    color: white;
    border-radius: 11px;
    border: none;
    padding: 11px 20px;
    font-weight: 600;
    transition: 0.2s;
}

.stButton > button:hover {
    background: #31583D;
    color: white;
    border: none;
}

.stTextInput input, .stNumberInput input,
.stSelectbox div[data-baseweb="select"] {
    background: #FFFEFA;
    border-radius: 9px;
}

.panel {
    background: #FFFEFA;
    border: 1px solid #E4E8DD;
    padding: 23px;
    border-radius: 17px;
    margin: 8px 0 18px;
}

.panel-label {
    color: #7A9278;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 1.5px;
}

.panel-title {
    font-family: 'Playfair Display', serif;
    font-size: 23px;
    color: #34543D;
    margin: 5px 0;
}

div[data-testid="stTabs"] button[aria-selected="true"] {
    color: #416C4B;
}

footer {
    color: #879386;
    text-align: center;
    padding: 25px 0;
    font-size: 12px;
}

hr { border-color: #E2E8DC; }
</style>
""", unsafe_allow_html=True)


# ---------------- SIDEBAR ----------------

with st.sidebar:
    st.markdown(
        '<div class="brand">🌿 carboniq<span>.</span></div>',
        unsafe_allow_html=True
    )
    st.markdown(
        '<div class="tagline">A LIGHTER FOOTPRINT</div>',
        unsafe_allow_html=True
    )

    page = st.radio(
        "NAVIGATION",
        [
            "Overview",
            "Carbon Calculator",
            "Waste Intelligence",
            "Energy Optimisation"
        ],
        label_visibility="collapsed"
    )

    st.divider()
    st.markdown("🌱 **Technology with a purpose**")
    st.caption("AI-powered sustainability intelligence.")
    st.caption("CarbonIQ · 2026")


# ---------------- OVERVIEW ----------------

if page == "Overview":

    st.markdown("""
    <div class="hero">
      <small>WELCOME TO A GREENER TOMORROW</small>
      <h1>Small changes.<br>A lighter footprint.</h1>
      <p>Measure your impact, discover waste and make smarter energy decisions.</p>
    </div>
    """, unsafe_allow_html=True)

    st.subheader("Your sustainability studio")

    c1, c2, c3 = st.columns(3)

    c1.metric("Carbon Engine", "Active", "Emission calculator")
    c2.metric("AI Waste Detection", "YOLO11", "Trained model")
    c3.metric("Energy Intelligence", "Ready", "Random Forest")

    st.markdown("### Explore your tools")

    left, middle, right = st.columns(3)

    with left:
        st.markdown("""
        <div class="panel">
        <div class="panel-label">01 · MEASURE</div>
        <div class="panel-title">🌍 Carbon footprint</div>
        Calculate emissions from electricity, travel and waste.
        </div>
        """, unsafe_allow_html=True)

    with middle:
        st.markdown("""
        <div class="panel">
        <div class="panel-label">02 · IDENTIFY</div>
        <div class="panel-title">♻️ Waste intelligence</div>
        Identify waste materials using your trained AI model.
        </div>
        """, unsafe_allow_html=True)

    with right:
        st.markdown("""
        <div class="panel">
        <div class="panel-label">03 · IMPROVE</div>
        <div class="panel-title">⚡ Energy optimisation</div>
        Forecast electricity consumption and explore savings.
        </div>
        """, unsafe_allow_html=True)

    reports = ROOT / "reports" / "energy_optimisation_summary.json"

    if reports.exists():
        with open(reports) as f:
            summary = json.load(f)

        st.markdown("### Latest energy insights")
        a, b, c = st.columns(3)
        a.metric(
            "Forecast consumption",
            f'{summary["baseline_forecast_kwh"]:,.2f} kWh'
        )
        b.metric(
            "Potential savings",
            f'{summary["recommended_energy_saved_kwh"]:,.2f} kWh'
        )
        c.metric(
            "Potential avoided emissions",
            f'{summary["avoided_emissions_kg_co2e"]:,.2f} kg CO₂e'
        )

        if summary["data_source"] == "simulated_demo":
            st.info("Latest energy insights use simulated demonstration data.")

    st.info("Choose a module from the sidebar to begin.")


# ---------------- CARBON CALCULATOR ----------------

elif page == "Carbon Calculator":

    st.markdown("""
    <div class="hero">
      <small>MEASURE YOUR IMPACT</small>
      <h1>Every footprint tells a story.</h1>
      <p>Estimate the emissions associated with everyday activities.</p>
    </div>
    """, unsafe_allow_html=True)

    from src.carbon_engine.carbon_calculator import calculate_emissions

    with st.container(border=True):
        st.subheader("🌍 Carbon calculator")

        activity = st.selectbox(
            "Choose an activity",
            [
                "electricity", "petrol_car", "diesel_car",
                "rice", "vegetables", "plastic", "paper", "organic"
            ],
            format_func=lambda x: {
                "electricity": "Electricity (kWh)",
                "petrol_car": "Petrol car (km)",
                "diesel_car": "Diesel car (km)",
                "rice": "Rice (kg)",
                "vegetables": "Vegetables (kg)",
                "plastic": "Plastic waste (kg)",
                "paper": "Paper waste (kg)",
                "organic": "Organic waste (kg)"
            }[x]
        )

        quantity = st.number_input(
            "Enter quantity",
            min_value=0.01,
            value=100.0,
            step=1.0
        )
# TEMPORARY CSV DIAGNOSTICS
import csv
from pathlib import Path

p = Path(__file__).resolve().parent / "database/emission_factors/emission_factors.csv"

st.write("CSV EXISTS:", p.exists())

raw = p.read_text(encoding="utf-8-sig")
lines = raw.splitlines()

st.write("FILE SIZE:", len(raw))
st.write("FIRST LINE:", repr(lines[0] if lines else ""))

for delimiter in [",", "\t", ";"]:
    reader = csv.DictReader(lines, delimiter=delimiter)
    st.write(
        "DELIMITER:", repr(delimiter),
        "COLUMNS:", reader.fieldnames,
        "FIRST DATA ROW:", next(reader, None)
    )
        if st.button("Calculate my footprint 🌱", use_container_width=True):
            
            result = calculate_emissions(activity, quantity)

            if result.get("status") == "missing_factor":
                st.warning(result["message"])

            elif "estimated_emissions" in result:
                st.success("Your carbon calculation is ready.")

                st.metric(
                    "Estimated emissions",
                    f'{result["estimated_emissions"]:,.2f} {result["emission_unit"]}'
                )

                col1, col2 = st.columns(2)
                col1.metric("Emission factor", result["emission_factor"])
                col2.metric("Reference year", result["reference_year"])

                st.caption(f'Source: {result["source"]}')
                with st.expander("View calculation details"):
                    st.json(result)
            else:
                st.error(str(result))


# ---------------- WASTE DETECTION ----------------

elif page == "Waste Intelligence":

    st.markdown("""
    <div class="hero">
      <small>AI-POWERED COMPUTER VISION</small>
      <h1>Waste, recognised.</h1>
      <p>Upload an image and let your trained YOLO model identify waste.</p>
    </div>
    """, unsafe_allow_html=True)

    uploaded = st.file_uploader(
        "Upload a waste photograph",
        type=["jpg", "jpeg", "png", "webp"]
    )

    if uploaded:
        st.image(
            uploaded,
            caption="Your selected image",
            use_container_width=True
        )

        if st.button("Analyse image ✨", use_container_width=True):
            try:
                from src.computer_vision.waste_detector import detect_waste

                suffix = Path(uploaded.name).suffix.lower()

                with tempfile.NamedTemporaryFile(
                    suffix=suffix, delete=False
                ) as temp:
                    temp.write(uploaded.getvalue())
                    image_path = temp.name

                try:
                    with st.spinner("AI is analysing your image..."):
                        detections = detect_waste(image_path)
                finally:
                    Path(image_path).unlink(missing_ok=True)

                st.markdown("### Detection results")

                if detections:
                    st.success(f"{len(detections)} object(s) detected.")

                    df = pd.DataFrame(detections)
                    st.dataframe(df, use_container_width=True)

                    best = max(detections, key=lambda x: x["confidence"])
                    st.metric("Most confident detection", best["waste_type"])
                    st.metric("Confidence", f'{best["confidence"] * 100:.1f}%')
                else:
                    st.info("No waste detected. Try another image.")

            except Exception as e:
                st.error(f"Waste detection error: {e}")


# ---------------- ENERGY OPTIMISATION ----------------

elif page == "Energy Optimisation":

    st.markdown("""
    <div class="hero">
      <small>INTELLIGENT ENERGY MANAGEMENT</small>
      <h1>Use energy wisely.</h1>
      <p>Forecast energy consumption and compare potential optimisation strategies.</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("### Your energy outlook")

    if st.button("Generate 30-day forecast ⚡", use_container_width=True):

        script = ROOT / "src" / "optimisation" / "energy_optimizer.py"

        try:
            with st.spinner("Forecasting energy and evaluating scenarios..."):
                result = subprocess.run(
                    [sys.executable, str(script)],
                    cwd=str(ROOT),
                    capture_output=True,
                    text=True,
                    timeout=180
                )

            if result.returncode != 0:
                st.error(result.stderr[-3000:])
            else:
                st.success("Energy analysis generated successfully.")

        except Exception as e:
            st.error(f"Forecast error: {e}")

    summary_path = ROOT / "reports" / "energy_optimisation_summary.json"
    forecast_path = ROOT / "reports" / "energy_forecast.csv"
    scenarios_path = ROOT / "reports" / "optimisation_recommendations.csv"

    if summary_path.exists() and forecast_path.exists() and scenarios_path.exists():

        with open(summary_path) as f:
            summary = json.load(f)

        forecast = pd.read_csv(forecast_path)
        scenarios = pd.read_csv(scenarios_path)

        if summary["data_source"] == "simulated_demo":
            st.warning(
                "This demonstration uses simulated energy data. "
                "Savings percentages are illustrative assumptions, not measured results."
            )

        a, b, c = st.columns(3)

        a.metric(
            "Baseline energy",
            f'{summary["baseline_forecast_kwh"]:,.2f} kWh'
        )

        b.metric(
            "Potential savings",
            f'{summary["recommended_energy_saved_kwh"]:,.2f} kWh'
        )

        c.metric(
            "Avoided emissions",
            f'{summary["avoided_emissions_kg_co2e"]:,.2f} kg CO₂e'
        )

        st.markdown("### 📈 30-day consumption forecast")

        forecast["date"] = pd.to_datetime(forecast["date"])
        forecast_chart = forecast.set_index("date")[["forecast_kwh"]]
        st.line_chart(forecast_chart)

        st.markdown("### 🌿 Compare optimisation strategies")

        st.bar_chart(
            scenarios.set_index("scenario")[["energy_saved_kwh"]]
        )

        st.dataframe(scenarios, use_container_width=True)

        st.caption(
            f'Model: {summary["model"]} · '
            f'Source: {summary["data_source"]}'
        )


# ---------------- FOOTER ----------------

st.markdown("---")
st.markdown(
    "<center style='color:#879386;font-size:12px'>"
    "CARBONIQ · TECHNOLOGY WITH A PURPOSE 🌿<br>"
    "AI-Based Carbon Footprint Optimisation Platform"
    "</center>",
    unsafe_allow_html=True
)
