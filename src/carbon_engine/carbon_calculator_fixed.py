import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FACTOR_FILE = ROOT / "database" / "emission_factors" / "emission_factors.csv"


def load_emission_factors():
    if not FACTOR_FILE.exists():
        raise FileNotFoundError(f"CSV not found: {FACTOR_FILE}")

    factors = {}

    with open(FACTOR_FILE, "r", encoding="utf-8-sig") as file:
        content = file.read()

    first_line = next(
        (line for line in content.splitlines() if line.strip()), ""
    )

    # Automatically detect comma-separated or tab-separated CSV files.
    delimiter = (
        "\t" if first_line.count("\t") > first_line.count(",")
        else ","
    )

    reader = csv.DictReader(content.splitlines(), delimiter=delimiter)

    if not reader.fieldnames:
        raise ValueError("Emission factor CSV has no header.")

    for raw_row in reader:
        row = {
            str(k or "").strip().lower():
            str(v or "").strip()
            for k, v in raw_row.items()
        }

        activity = (
            row.get("activity") or row.get("category") or ""
        ).strip().lower()

        value = row.get("emission_factor", "").strip()

        # Ignore duplicate headers and empty factors.
        if activity in ("", "activity", "category"):
            continue

        if not value or value.lower() == "emission_factor":
            continue

        try:
            factor = float(value)
        except ValueError:
            continue

        factors[activity] = {
            "factor": factor,
            "unit": row.get("unit", ""),
            "source": row.get("source", "Not specified"),
            "year": row.get("reference_year", "Not specified"),
            "gas_basis": row.get("gas_basis", "CO2e") or "CO2e"
        }

    if not factors:
        raise ValueError(
            f"No emission factors loaded. Detected delimiter: {repr(delimiter)}"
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
            "message": f"No verified emission factor available for {activity}.",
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
