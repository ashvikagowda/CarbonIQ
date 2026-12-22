import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FACTOR_FILE = ROOT / "database/emission_factors/emission_factors.csv"


def load_emission_factors():
    factors = {}

    with open(FACTOR_FILE, newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)

        for row in reader:
            activity = (row.get("activity") or "").strip()
            value = (row.get("emission_factor") or "").strip()

            # Ignore blank rows and accidentally repeated CSV headers
            if activity.lower() == "activity":
                continue

            if not activity or not value:
                continue

            try:
                factor = float(value)
            except ValueError:
                raise ValueError(
                    f"Invalid emission factor for {activity}: {value!r}. "
                    f"Check CSV line {reader.line_num}."
                )

            factors[activity] = {
                "factor": factor,
                "unit": row["unit"].strip(),
                "source": row["source"].strip(),
                "year": row["reference_year"].strip(),
                "gas_basis": (row.get("gas_basis") or "CO2e").strip()
            }

    return factors


def calculate_emissions(activity, quantity):
    factors = load_emission_factors()

    if activity not in factors:
        return {
            "status": "missing_factor",
            "message": (
                f"No verified emission factor available for {activity}."
            )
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
