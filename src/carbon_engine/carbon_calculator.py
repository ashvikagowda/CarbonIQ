import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FACTOR_FILE = ROOT / "database/emission_factors/emission_factors.csv"


def load_emission_factors():
    factors = {}

    with open(FACTOR_FILE, newline="") as file:
        for row in csv.DictReader(file):
            value = row["emission_factor"].strip()

            if value:
                factors[row["activity"]] = {
                    "factor": float(value),
                    "unit": row["unit"],
                    "source": row["source"],
                    "year": row["reference_year"],
                    "gas_basis": row.get("gas_basis", "CO2e")
                }

    return factors


def calculate_emissions(activity, quantity):
    factors = load_emission_factors()

    if activity not in factors:
        return {
            "status": "missing_factor",
            "message": f"No verified emission factor available for {activity}."
        }

    data = factors[activity]
    emissions = quantity * data["factor"]

    return {
        "activity": activity,
        "quantity": quantity,
        "unit": data["unit"],
        "emission_factor": data["factor"],
        "estimated_emissions": round(emissions, 4),
        "emission_unit": f'kg {data["gas_basis"]}',
        "source": data["source"],
        "reference_year": data["year"]
    }
