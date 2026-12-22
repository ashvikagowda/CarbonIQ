import streamlit as st
import pandas as pd
import csv
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

FACTOR_FILE = (
    ROOT / "database" / "emission_factors" / "emission_factors.csv"
)

# ==================================================
# PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="CarbonIQ | Greener Living",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==================================================
# EMISSION FACTOR LOADER - ROBUST CSV PARSING
# ==================================================

def load_emission_factors():

    if not FACTOR_FILE.exists():
        raise FileNotFoundError(
            f"Emission factor file not found: {FACTOR_FILE}"
        )

    raw = FACTOR_FILE.read_text(encoding="utf-8-sig")

    lines = [line for line in raw.splitlines() if line.strip()]

    if not lines:
        raise ValueError("Emission factor CSV is empty.")

    first_line = lines[0]

    delimiters = [",", "\t", ";", "|"]

    delimiter = max(
        delimiters,
        key=lambda d: first_line.count(d)
    )

    if first_line.count(delimiter) == 0:
        raise ValueError(
            "Cannot identify CSV delimiter. "
            "Expected comma or tab-separated data."
        )

    rows = list(csv.reader(lines, delimiter=delimiter))

    headers = [
        str(value).strip().lower()
        for value in rows[0]
    ]

    # Support current and older database formats.
    activity_column = (
        headers.index("activity")
        if "activity" in headers
        else headers.index("category")
        if "category" in headers
        else None
    )

    factor_column = (
        headers.index("emission_factor")
        if "emission_factor" in headers
        else headers.index("factor")
        if "factor" in headers
        else None
    )

    if activity_column is None or factor_column is None:
        raise ValueError(
            f"Incorrect CSV header: {headers}"
        )

    factors = {}

    for row in rows[1:]:

        row = row + [""] * (len(headers) - len(row))

        activity = row[activity_column].strip().lower()
        factor_text = row[factor_column].strip()

        # Ignore accidentally repeated headers.
        if activity in ("", "activity", "category"):
            continue

        if factor_text.lower() in (
            "", "emission_factor", "factor"
        ):
            continue

        try:
            factor = float(factor_text)
        except ValueError:
            continue

        if factor <= 0:
            continue

        record = dict(zip(headers, row))

        factors[activity] = {
            "factor": factor,
            "unit": record.get("unit", "").strip(),
            "source": record.get("source", "").strip(),
            "year": record.get(
                "reference_year", "Not specified"
            ).strip(),
            "gas_basis": record.get(
                "gas_basis", "CO2e"
            ).strip() or "CO2e"
        }

    if not factors:
        raise ValueError(
            "No usable emission factors loaded. "
            f"Detected delimiter: {repr(delimiter)}. "
            f"Headers: {headers}"
        )

    return factors


def calculate_emissions(activity, quantity):

    activity = str(activity).strip().lower()
    quantity = float(quantity)

    if quantity <= 0:
        raise ValueError("Quantity must be greater than zero.")

    factors = load_emission_factors()

    if activity not in factors:
        return {
            "status": "missing_factor",
            "message": (
                f"No verified emission factor available for {activity}."
            ),
            "available_activities": sorted(factors.keys())
        }

    data = factors[activity]

    return {
        "activity": activity,
        "quantity": quantity,
        "unit": data["unit"],
        "emission_factor": data["factor"],
        "estimated_emissions": round(
            quantity * data["factor"], 4
        ),
        "emission_unit": f'kg {data["gas_basis"]}',
        "source": data["source"],
        "reference_year": data["year"]
    }


# ==================================================
# CUSTOM DESIGN
# ==================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Playfair+Display:wght@500;600;700&display=swap');

.stApp {
    background: #F7F7F0;
    color: #294435;
    font-family: 'DM Sans', sans-serif;
}

[data-testid="stSidebar"] {
    background: #EAEFE4;
}

.brand {
    font-family: 'Playfair Display', serif;
    font-size: 32px;
    font-weight: 700;
    color: #315C40;
}

.hero {
    background: linear-gradient(120deg,#E4EBDD,#F0F0E5);
    padding: 35px;
    border-radius: 22px;
    border: 1px solid #DCE5D5;
    margin-bottom: 25px;
}

.hero small {
    letter-spacing: 2px;
    color: #68836B;
    font-weight: 700;
}

.hero h1 {
    font-family: 'Playfair Display', serif;
    font-size: 40px;
    color: #294A35;
}

.hero p {
    color: #647665;
}

[data-testid="stMetric"] {
    background: #FFFEFA;
    border: 1px solid #E4E8DD;
    padding: 18px;
    border-radius: 15px;
}

.stButton > button {
    background: #456F50;
    color: white;
    border-radius: 10px;
    border: none;
    padding: 11px 18px;
    font-weight: 600;
}

.stButton > button:hover {
    background: #31583D;
    color: white;
}

.panel {
    background: #FFFEFA;
    border: 1px solid #E4E8DD;
    padding: 22px;
    border-radius: 17px;
}

h1, h2, h3 {
    font-family: 'Playfair Display', serif;
}



/* ==================================================
   CARBONIQ GLOBAL TEXT CONTRAST FIX
   Light sage/ivory surfaces + dark readable text
   ================================================== */
:root {
    color-scheme: light !important;
    --text-color: #294435 !important;
    --primary-color: #456F50 !important;
    --background-color: #F7F7F0 !important;
    --secondary-background-color: #EAEFE4 !important;
}

html, body,
[data-testid="stAppViewContainer"],
[data-testid="stHeader"],
[data-testid="stMain"],
.stApp,
.stAppViewContainer {
    background-color: #F7F7F0 !important;
    color: #294435 !important;
}

/* Make ordinary content readable regardless of Streamlit theme */
.stApp,
.stApp p,
.stApp span,
.stApp label,
.stApp li,
.stApp small,
.stApp strong,
.stApp em,
.stApp blockquote,
.stApp [data-testid="stMarkdownContainer"],
.stApp [data-testid="stMarkdownContainer"] *,
.stApp [data-testid="stCaptionContainer"],
.stApp [data-testid="stCaptionContainer"] *,
.stApp [data-testid="stWidgetLabel"],
.stApp [data-testid="stWidgetLabel"] *,
.stApp [data-testid="stMarkdown"] {
    color: #294435 !important;
}

/* Headings */
.stApp h1, .stApp h2, .stApp h3,
.stApp h4, .stApp h5, .stApp h6 {
    color: #294A35 !important;
}

/* Sidebar: pale sage background, dark green text */
[data-testid="stSidebar"],
[data-testid="stSidebar"] > div,
[data-testid="stSidebarContent"] {
    background-color: #EAEFE4 !important;
    color: #294435 !important;
}
[data-testid="stSidebar"] *,
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] span,
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] small,
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] * {
    color: #294435 !important;
}

/* Sidebar navigation radio items */
[data-testid="stSidebar"] [role="radiogroup"] label,
[data-testid="stSidebar"] [role="radiogroup"] label * {
    color: #294435 !important;
}
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {
    background-color: #DCE8D9 !important;
}

/* Inputs and dropdowns */
.stApp input,
.stApp textarea,
.stApp select,
.stApp [data-baseweb="select"] *,
.stApp [data-baseweb="input"] *,
.stApp [data-baseweb="textarea"] *,
.stApp [data-testid="stNumberInput"] *,
.stApp [data-testid="stTextInput"] *,
.stApp [data-testid="stSelectbox"] *,
.stApp [data-testid="stMultiSelect"] * {
    color: #294435 !important;
    -webkit-text-fill-color: #294435 !important;
}
.stApp input::placeholder,
.stApp textarea::placeholder {
    color: #788879 !important;
    -webkit-text-fill-color: #788879 !important;
    opacity: 1 !important;
}

/* Dropdown menus / popovers */
[data-baseweb="popover"],
[data-baseweb="popover"] *,
[data-baseweb="menu"],
[data-baseweb="menu"] *,
[role="listbox"],
[role="listbox"] *,
[role="option"] {
    background-color: #FFFEFA !important;
    color: #294435 !important;
}

/* Tabs */
.stApp [data-testid="stTabs"] button,
.stApp [data-testid="stTabs"] button *,
.stApp [role="tab"],
.stApp [role="tab"] * {
    color: #456F50 !important;
}
.stApp [aria-selected="true"][role="tab"] {
    background-color: #E4EBDD !important;
    color: #294435 !important;
}

/* Metrics and data tables */
[data-testid="stMetric"],
[data-testid="stMetric"] *,
[data-testid="stDataFrame"],
[data-testid="stDataFrame"] *,
[data-testid="stTable"],
[data-testid="stTable"] * {
    color: #294435 !important;
}
[data-testid="stMetric"] {
    background-color: #FFFEFA !important;
}

/* Expanders, alerts, uploader and status messages */
[data-testid="stExpander"],
[data-testid="stExpander"] *,
[data-testid="stAlert"],
[data-testid="stAlert"] *,
[data-testid="stFileUploader"],
[data-testid="stFileUploader"] *,
[data-testid="stStatusWidget"],
[data-testid="stStatusWidget"] * {
    color: #294435 !important;
}

/* Buttons intentionally retain white text on forest-green fill */
.stApp .stButton > button,
.stApp .stButton > button *,
.stApp button[kind="primary"],
.stApp button[kind="primary"] * {
    background-color: #456F50 !important;
    color: #FFFFFF !important;
    -webkit-text-fill-color: #FFFFFF !important;
    border-color: #456F50 !important;
}
.stApp .stButton > button:hover,
.stApp button[kind="primary"]:hover {
    background-color: #31583D !important;
    border-color: #31583D !important;
}

/* Links */
.stApp a, .stApp a * {
    color: #356B45 !important;
}
/* ===== CARBONIQ: FORCE READABLE LIGHT UI ===== */

:root, body {
    color-scheme: light !important;
}

.stApp,
[data-testid="stAppViewContainer"],
[data-testid="stMain"] {
    background: #F7F7F0 !important;
    color: #294435 !important;
}

/* Dropdown background and selected text */
[data-testid="stSelectbox"] [data-baseweb="select"] > div {
    background: #FFFEFA !important;
    border: 1px solid #D9E2D5 !important;
    color: #294435 !important;
}

[data-testid="stSelectbox"] [data-baseweb="select"] * {
    color: #294435 !important;
    -webkit-text-fill-color: #294435 !important;
}

/* Dropdown options */
[data-baseweb="popover"],
[data-baseweb="menu"],
[role="listbox"] {
    background: #FFFEFA !important;
}

[role="option"],
[role="option"] * {
    color: #294435 !important;
    background: #FFFEFA !important;
}

/* Number input */
[data-testid="stNumberInput"] [data-baseweb="input"],
[data-testid="stNumberInput"] input {
    background: #FFFEFA !important;
    color: #294435 !important;
    -webkit-text-fill-color: #294435 !important;
    border-color: #D9E2D5 !important;
}

/* Plus and minus controls */
[data-testid="stNumberInput"] button {
    background: #E8EFE4 !important;
    color: #315C40 !important;
}

/* Success and information notifications */
[data-testid="stAlert"] {
    background: #E8F1E5 !important;
    border: 1px solid #C9DCC5 !important;
    color: #294435 !important;
}

[data-testid="stAlert"] * {
    color: #294435 !important;
}

/* All widget labels */
[data-testid="stWidgetLabel"],
[data-testid="stWidgetLabel"] *,
label,
label * {
    color: #294435 !important;
}

/* Sidebar navigation */
[data-testid="stSidebar"],
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] span,
[data-testid="stSidebar"] label {
    color: #294435 !important;
}

/* Main action buttons: white text on dark green */
.stButton > button {
    background: #456F50 !important;
    color: #FFFFFF !important;
    border: none !important;
}

.stButton > button:hover {
    background: #31583D !important;
    color: #FFFFFF !important;
}

</style>
""", unsafe_allow_html=True)


# ==================================================
# SIDEBAR
# ==================================================

with st.sidebar:

    st.markdown(
        '<div class="brand">🌿 carboniq.</div>',
        unsafe_allow_html=True
    )

    st.caption("A LIGHTER FOOTPRINT")

    page = st.radio(
        "NAVIGATION",
        [
            "Overview",
            "Carbon Calculator",
            "Waste Intelligence",
            "Energy Optimisation"
        ]
    )

    st.divider()

    st.markdown("🌱 **Technology with a purpose**")
    st.caption("AI-powered sustainability intelligence.")


# ==================================================
# OVERVIEW
# ==================================================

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

    c1.metric("Carbon Engine", "Active")
    c2.metric("AI Waste Detection", "YOLO11")
    c3.metric("Energy Intelligence", "Random Forest")

    a, b, c = st.columns(3)

    with a:
        st.markdown("### 🌍 Carbon footprint")
        st.write("Calculate emissions from everyday activities.")

    with b:
        st.markdown("### ♻️ Waste intelligence")
        st.write("Identify waste using your trained AI model.")

    with c:
        st.markdown("### ⚡ Energy optimisation")
        st.write("Forecast consumption and compare savings.")

    st.info("Choose a tool from the sidebar to get started.")


# ==================================================
# CARBON CALCULATOR
# ==================================================

elif page == "Carbon Calculator":

    st.markdown("""
    <div class="hero">
    <small>MEASURE YOUR IMPACT</small>
    <h1>Every footprint tells a story.</h1>
    <p>Calculate estimated emissions from everyday activities.</p>
    </div>
    """, unsafe_allow_html=True)

    try:
        available_factors = load_emission_factors()

        st.success(
            f"{len(available_factors)} emission factors loaded successfully."
        )

        # Useful debugging information without crashing the page.
        with st.expander("Emission database status"):
            st.write("Database:", str(FACTOR_FILE))
            st.write(
                "Loaded activities:",
                sorted(available_factors.keys())
            )

    except Exception as error:

        st.error(f"Emission database error: {error}")
        st.stop()

    with st.container(border=True):

        activity = st.selectbox(
            "Choose activity",
            [
                "electricity",
                "petrol_car",
                "diesel_car",
                "rice",
                "vegetables",
                "plastic",
                "paper",
                "organic"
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
            "Quantity",
            min_value=0.01,
            value=100.0,
            step=1.0
        )

        if st.button(
            "Calculate my footprint 🌱",
            use_container_width=True
        ):

            try:

                result = calculate_emissions(
                    activity,
                    quantity
                )

                if result.get("status") == "missing_factor":

                    st.warning(result["message"])

                    st.caption(
                        "Available activities: "
                        + ", ".join(
                            result["available_activities"]
                        )
                    )

                else:

                    st.success("Calculation completed!")

                    st.metric(
                        "Estimated emissions",
                        f'{result["estimated_emissions"]:,.2f} '
                        f'{result["emission_unit"]}'
                    )

                    col1, col2 = st.columns(2)

                    col1.metric(
                        "Emission factor",
                        result["emission_factor"]
                    )

                    col2.metric(
                        "Reference year",
                        result["reference_year"]
                    )

                    st.caption(
                        f'Source: {result["source"]}'
                    )

                    with st.expander("Calculation details"):
                        st.json(result)

            except Exception as error:
                st.error(f"Calculation failed: {error}")


# ==================================================
# AI WASTE DETECTION
# ==================================================

elif page == "Waste Intelligence":

    st.markdown("""
    <div class="hero">
    <small>AI-POWERED COMPUTER VISION</small>
    <h1>Waste, recognised.</h1>
    <p>Identify waste materials using your trained YOLO model.</p>
    </div>
    """, unsafe_allow_html=True)

    uploaded = st.file_uploader(
        "Upload a waste image",
        type=["jpg", "jpeg", "png", "webp"]
    )

    if uploaded:

        st.image(
            uploaded,
            caption="Selected waste image",
            use_container_width=True
        )

        if st.button(
            "Analyse image ✨",
            use_container_width=True
        ):

            try:

                from src.computer_vision.waste_detector import detect_waste

                suffix = Path(uploaded.name).suffix.lower()

                with tempfile.NamedTemporaryFile(
                    suffix=suffix,
                    delete=False
                ) as temp:

                    temp.write(uploaded.getvalue())
                    image_path = temp.name

                try:

                    with st.spinner("AI is analysing your image..."):

                        detections = detect_waste(image_path)

                finally:
                    Path(image_path).unlink(missing_ok=True)

                if detections:

                    st.success(
                        f"{len(detections)} object(s) detected."
                    )

                    st.dataframe(
                        pd.DataFrame(detections),
                        use_container_width=True
                    )

                else:

                    st.info("No waste detected. Try another image.")

            except Exception as error:
                st.error(f"Waste detection failed: {error}")


# ==================================================
# ENERGY FORECASTING AND OPTIMISATION
# ==================================================

elif page == "Energy Optimisation":

    st.markdown("""
    <div class="hero">
    <small>INTELLIGENT ENERGY MANAGEMENT</small>
    <h1>Use energy wisely.</h1>
    <p>Forecast energy consumption and discover optimisation opportunities.</p>
    </div>
    """, unsafe_allow_html=True)

    script = ROOT / "src" / "optimisation" / "energy_optimizer.py"

    if st.button(
        "Generate 30-day forecast ⚡",
        use_container_width=True
    ):

        if not script.exists():

            st.error("Energy optimisation script not found.")

        else:

            try:

                with st.spinner("Generating energy forecast..."):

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

                    st.success("Energy analysis completed!")

            except Exception as error:
                st.error(f"Forecast failed: {error}")

    summary_path = ROOT / "reports" / "energy_optimisation_summary.json"
    forecast_path = ROOT / "reports" / "energy_forecast.csv"
    scenarios_path = ROOT / "reports" / "optimisation_recommendations.csv"

    if (
        summary_path.exists()
        and forecast_path.exists()
        and scenarios_path.exists()
    ):

        with open(summary_path) as file:
            summary = json.load(file)

        forecast = pd.read_csv(forecast_path)
        scenarios = pd.read_csv(scenarios_path)

        if summary["data_source"] == "simulated_demo":

            st.warning(
                "These results use simulated demonstration data. "
                "Savings are illustrative assumptions, not measured results."
            )

        a, b, c = st.columns(3)

        a.metric(
            "Baseline energy",
            f'{summary["baseline_forecast_kwh"]:,.2f} kWh'
        )

        b.metric(
            "Potential energy savings",
            f'{summary["recommended_energy_saved_kwh"]:,.2f} kWh'
        )

        c.metric(
            "Potential avoided emissions",
            f'{summary["avoided_emissions_kg_co2e"]:,.2f} kg CO₂e'
        )

        st.subheader("30-day energy forecast")

        forecast["date"] = pd.to_datetime(forecast["date"])

        st.line_chart(
            forecast.set_index("date")[["forecast_kwh"]]
        )

        st.subheader("Optimisation scenario comparison")

        st.bar_chart(
            scenarios.set_index("scenario")[["energy_saved_kwh"]]
        )

        st.dataframe(
            scenarios,
            use_container_width=True
        )

        st.caption(
            f'Model: {summary["model"]} | '
            f'Data: {summary["data_source"]}'
        )


# ==================================================
# FOOTER
# ==================================================

st.divider()

st.markdown("""
<center style="color:#879386;font-size:12px">
CARBONIQ · TECHNOLOGY WITH A PURPOSE 🌿<br>
AI-Based Carbon Footprint Optimisation Platform
</center>
""", unsafe_allow_html=True)
