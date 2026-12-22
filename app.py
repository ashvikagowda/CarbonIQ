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
