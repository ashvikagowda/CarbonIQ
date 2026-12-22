import csv
from pathlib import Path

# Resolve the project root from this file's location:
# <project>/src/carbon_engine/carbon_calculator.py
ROOT = Path(__file__).resolve().parents[2]
FACTOR_FILE = ROOT / "database" / "emission_factors" / "emission_factors.csv"


def load_emission_factors():
    """Load factors while tolerating legacy CSV schemas and duplicate headers."""
    if not FACTOR_FILE.exists():
        raise FileNotFoundError(f"Emission factor CSV not found: {FACTOR_FILE}")

    factors = {}
    with FACTOR_FILE.open("r", newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)
        if not reader.fieldnames:
            raise ValueError(f"Emission factor CSV is empty: {FACTOR_FILE}")

        for raw_row in reader:
            row = {
                str(key or "").strip().lower(): str(value or "").strip()
                for key, value in raw_row.items()
            }

            # Current schema uses `activity`; older files may also contain a
            # leading `category` column. Prefer the specific activity value.
            activity = (row.get("activity") or row.get("category") or "").strip().lower()
            factor_text = (row.get("emission_factor") or row.get("factor") or "").strip()

            # Ignore blank rows and repeated header rows accidentally pasted
            # into the CSV body (e.g. activity,emission_factor,...).
            if activity in {"", "activity", "category"}:
                continue
            if factor_text.lower() in {"", "emission_factor", "factor"}:
                continue

            try:
                factor = float(factor_text)
            except ValueError:
                # Ignore malformed rows rather than breaking the whole app.
                continue

            unit = row.get("unit", "").strip()
            source = row.get("source", "Not specified").strip() or "Not specified"
            year = row.get("reference_year", row.get("year", "")).strip() or "Not specified"
            gas_basis = row.get("gas_basis", "CO2e").strip() or "CO2e"

            factors[activity] = {
                "factor": factor,
                "unit": unit,
                "source": source,
                "year": year,
                "gas_basis": gas_basis,
            }

    if not factors:
        raise ValueError(
            "No usable emission factors were loaded. Check the CSV header and rows: "
            f"{FACTOR_FILE}"
        )
    return factors


def calculate_emissions(activity, quantity):
    activity_key = str(activity).strip().lower()
    try:
        quantity_value = float(quantity)
    except (TypeError, ValueError):
        raise ValueError("Quantity must be a valid number.")

    if quantity_value <= 0:
        raise ValueError("Quantity must be greater than zero.")

    factors = load_emission_factors()
    if activity_key not in factors:
        return {
            "status": "missing_factor",
            "message": f"No verified emission factor available for {activity_key}.",
            "available_activities": sorted(factors.keys()),
        }

    data = factors[activity_key]
    emissions = quantity_value * data["factor"]
    return {
        "activity": activity_key,
        "quantity": quantity_value,
        "unit": data["unit"],
        "emission_factor": data["factor"],
        "estimated_emissions": round(emissions, 4),
        "emission_unit": f"kg {data['gas_basis']}",
        "source": data["source"],
        "reference_year": data["year"],
    }
