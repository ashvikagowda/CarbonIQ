
from pathlib import Path
import json
import warnings
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
REPORTS = ROOT / "reports"
REPORTS.mkdir(parents=True, exist_ok=True)

DAYS_TO_FORECAST = 30
EMISSION_FACTOR = 0.71  # kg CO2e per kWh

# --------------------------------------------------
# 1. Load historical energy data, if available
# --------------------------------------------------

def load_history():
    candidates = [
        ROOT / "datasets/processed/energy_consumption.csv",
        ROOT / "datasets/raw/energy_consumption.csv",
        ROOT / "datasets/energy_consumption.csv",
        ROOT / "energy_consumption.csv",
        ROOT / "data/energy_consumption.csv"
    ]

    date_names = ["date", "timestamp", "datetime", "day"]
    energy_names = [
        "kwh", "energy_kwh", "consumption_kwh",
        "electricity_kwh", "usage_kwh",
        "energy_consumption_kwh", "consumption"
    ]

    for path in candidates:
        if not path.exists():
            continue

        try:
            df = pd.read_csv(path)
            cols = {c.lower().strip(): c for c in df.columns}

            date_col = next(
                (cols[x] for x in date_names if x in cols), None
            )
            energy_col = next(
                (cols[x] for x in energy_names if x in cols), None
            )

            if not date_col or not energy_col:
                print(f"Skipping unrecognised energy CSV: {path}")
                continue

            dates = pd.to_datetime(df[date_col], errors="coerce")
            energy = pd.to_numeric(df[energy_col], errors="coerce")

            valid = pd.DataFrame({
                "date": dates.dt.normalize(),
                "kwh": energy
            }).dropna()

            valid = valid[valid["kwh"] >= 0]

            if len(valid) < 14:
                continue

            daily = valid.groupby("date")["kwh"].sum().sort_index()
            calendar = pd.date_range(
                daily.index.min(), daily.index.max(), freq="D"
            )
            daily = daily.reindex(calendar).interpolate().ffill().bfill()

            if len(daily) >= 14:
                print(f"Using historical data: {path}")
                return daily.astype(float), "historical_csv"

        except Exception as exc:
            print(f"Could not read {path}: {exc}")

    # --------------------------------------------------
    # 2. Transparent demo data if no usable CSV exists
    # --------------------------------------------------

    print("No suitable historical energy CSV found.")
    print("Generating clearly labelled simulated demonstration data.")

    rng = np.random.default_rng(42)
    dates = pd.date_range(
        end=pd.Timestamp.today().normalize() - pd.Timedelta(days=1),
        periods=120,
        freq="D"
    )

    t = np.arange(len(dates))
    weekly = 15 * np.sin(2 * np.pi * t / 7)
    seasonal = 8 * np.sin(2 * np.pi * t / 30)
    noise = rng.normal(0, 5, len(dates))

    values = np.maximum(
        80, 160 + 0.12 * t + weekly + seasonal + noise
    )

    daily = pd.Series(values, index=dates, name="kwh")

    demo_path = ROOT / "datasets" / "demo"
    demo_path.mkdir(parents=True, exist_ok=True)

    pd.DataFrame({
        "date": dates,
        "kwh": values
    }).to_csv(demo_path / "energy_history_demo.csv", index=False)

    return daily, "simulated_demo"

# --------------------------------------------------
# 3. Train forecasting model
# --------------------------------------------------

def forecast_energy(history, horizon):
    values = history.to_numpy(dtype=float)
    dates = list(history.index)

    X, y = [], []

    for i in range(7, len(values)):
        X.append([
            i,
            dates[i].dayofweek,
            dates[i].month,
            values[i - 1],
            values[i - 7],
            np.mean(values[i - 7:i])
        ])
        y.append(values[i])

    try:
        from sklearn.ensemble import RandomForestRegressor

        model = RandomForestRegressor(
            n_estimators=160,
            min_samples_leaf=2,
            random_state=42,
            n_jobs=1
        )
        model.fit(X, y)
        model_name = "RandomForestRegressor"

        predictions = []
        extended = list(values)
        last_date = dates[-1]

        for step in range(horizon):
            next_date = last_date + pd.Timedelta(days=step + 1)

            features = [[
                len(extended),
                next_date.dayofweek,
                next_date.month,
                extended[-1],
                extended[-7],
                np.mean(extended[-7:])
            ]]

            prediction = float(model.predict(features)[0])
            prediction = max(0, prediction)

            predictions.append(prediction)
            extended.append(prediction)

    except ImportError:
        print("Scikit-learn unavailable. Using moving-average fallback.")

        predictions = []
        extended = list(values)
        trend = np.polyfit(np.arange(len(values)), values, 1)[0]
        last_date = dates[-1]

        for step in range(horizon):
            next_date = last_date + pd.Timedelta(days=step + 1)
            weekday_values = [
                values[i] for i in range(len(values))
                if dates[i].dayofweek == next_date.dayofweek
            ]
            prediction = np.mean(weekday_values[-4:]) + trend * (step + 1)
            prediction = max(0, float(prediction))
            predictions.append(prediction)
            extended.append(prediction)

        model_name = "Weekday-average trend fallback"

    forecast_dates = pd.date_range(
        start=history.index[-1] + pd.Timedelta(days=1),
        periods=horizon,
        freq="D"
    )

    return pd.Series(predictions, index=forecast_dates), model_name

# --------------------------------------------------
# 4. Optimisation scenarios
# --------------------------------------------------

def optimise(forecast):
    scenarios = [
        {
            "scenario": "Baseline",
            "reduction": 0.00,
            "action": "No energy-saving intervention"
        },
        {
            "scenario": "LED Lighting",
            "reduction": 0.08,
            "action": "Replace conventional lighting with LED"
        },
        {
            "scenario": "HVAC Scheduling",
            "reduction": 0.12,
            "action": "Optimise cooling schedules and temperature"
        },
        {
            "scenario": "Standby Power Control",
            "reduction": 0.05,
            "action": "Switch off idle equipment"
        },
        {
            "scenario": "Combined Optimisation",
            "reduction": 0.22,
            "action": "Combine lighting, HVAC and standby controls"
        }
    ]

    baseline = float(forecast.sum())
    rows = []

    for scenario in scenarios:
        reduction = scenario["reduction"]
        saved = baseline * reduction
        optimised = baseline - saved

        rows.append({
            "scenario": scenario["scenario"],
            "assumed_reduction_pct": reduction * 100,
            "baseline_kwh": round(baseline, 2),
            "optimised_kwh": round(optimised, 2),
            "energy_saved_kwh": round(saved, 2),
            "avoided_emissions_kg_co2e": round(
                saved * EMISSION_FACTOR, 2
            ),
            "recommended_action": scenario["action"]
        })

    return pd.DataFrame(rows)

# --------------------------------------------------
# 5. Execute complete pipeline
# --------------------------------------------------

def main():
    history, data_source = load_history()

    forecast, model_name = forecast_energy(
        history, DAYS_TO_FORECAST
    )

    optimisation = optimise(forecast)

    combined = optimisation[
        optimisation["scenario"] == "Combined Optimisation"
    ].iloc[0]

    forecast_df = pd.DataFrame({
        "date": forecast.index,
        "forecast_kwh": forecast.values,
        "forecast_emissions_kg_co2e":
            forecast.values * EMISSION_FACTOR,
        "combined_actions_forecast_kwh":
            forecast.values * (1 - 0.22),
        "combined_actions_emissions_kg_co2e":
            forecast.values * (1 - 0.22) * EMISSION_FACTOR,
        "data_source": data_source
    })

    forecast_path = REPORTS / "energy_forecast.csv"
    optimisation_path = REPORTS / "optimisation_recommendations.csv"
    summary_path = REPORTS / "energy_optimisation_summary.json"

    forecast_df.round(2).to_csv(forecast_path, index=False)
    optimisation.to_csv(optimisation_path, index=False)

    summary = {
        "project": "CarbonIQ",
        "data_source": data_source,
        "model": model_name,
        "historical_days_used": int(len(history)),
        "forecast_horizon_days": DAYS_TO_FORECAST,
        "emission_factor_kg_co2e_per_kwh": EMISSION_FACTOR,
        "baseline_forecast_kwh": round(float(forecast.sum()), 2),
        "baseline_emissions_kg_co2e": round(
            float(forecast.sum() * EMISSION_FACTOR), 2
        ),
        "recommended_scenario": "Combined Optimisation",
        "recommended_energy_saved_kwh": float(
            combined["energy_saved_kwh"]
        ),
        "avoided_emissions_kg_co2e": float(
            combined["avoided_emissions_kg_co2e"]
        ),
        "optimised_energy_kwh": float(combined["optimised_kwh"]),
        "assumptions": [
            "Demo data is simulated when historical data is unavailable.",
            "Optimisation percentages are illustrative assumptions.",
            "Actual savings require validation against real energy usage.",
            "Emission factor is 0.71 kg CO2e per kWh."
        ]
    }

    with open(summary_path, "w") as f:
        json.dump(summary, f, indent=4)

    print("\n========== CARBONIQ RESULTS ==========")
    print("Data source:", data_source)
    print("Forecast model:", model_name)
    print("Historical days:", len(history))
    print("Forecast days:", DAYS_TO_FORECAST)
    print("Baseline energy:", round(float(forecast.sum()), 2), "kWh")
    print("Baseline emissions:",
          round(float(forecast.sum() * EMISSION_FACTOR), 2), "kg CO2e")
    print("Recommended strategy: Combined Optimisation")
    print("Estimated energy saved:",
          combined["energy_saved_kwh"], "kWh")
    print("Estimated avoided emissions:",
          combined["avoided_emissions_kg_co2e"], "kg CO2e")

    print("\n========== GENERATED FILES ==========")
    for path in [forecast_path, optimisation_path, summary_path]:
        print(path, "|", path.stat().st_size, "bytes")

    print("\nForecast preview:")
    print(forecast_df.head().to_string(index=False))

    print("\nOptimisation comparison:")
    print(optimisation.to_string(index=False))

if __name__ == "__main__":
    main()
