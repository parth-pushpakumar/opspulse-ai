from pathlib import Path
from datetime import datetime, timedelta

import numpy as np
import pandas as pd


np.random.seed(42)

PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"
PROCESSED_DATA_DIR = PROJECT_ROOT / "data" / "processed"


def create_folders():
    RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)
    PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)


def generate_date_range(start_date="2025-01-01", days=180):
    start = datetime.strptime(start_date, "%Y-%m-%d")
    return [start + timedelta(days=i) for i in range(days)]


def generate_plant_metadata():
    plants = pd.DataFrame({
        "plant_id": ["PLANT_A", "PLANT_B", "PLANT_C", "PLANT_D", "PLANT_E"],
        "plant_name": [
            "North Wind Park",
            "South Solar Farm",
            "Central Gas Unit",
            "East Hydro Station",
            "West Hybrid Plant"
        ],
        "region": ["North", "South", "Central", "East", "West"],
        "plant_type": ["Wind", "Solar", "Gas", "Hydro", "Hybrid"],
        "capacity_mw": [120, 95, 150, 80, 110],
        "commission_year": [2017, 2019, 2015, 2012, 2021]
    })

    plants.to_csv(RAW_DATA_DIR / "plant_metadata.csv", index=False)
    return plants


def generate_operations_data(plants, dates):
    records = []

    for date in dates:
        for _, plant in plants.iterrows():
            capacity = plant["capacity_mw"]
            plant_type = plant["plant_type"]

            temperature = np.random.normal(12, 8)
            wind_speed = max(0, np.random.normal(6, 3))
            humidity = np.random.uniform(40, 90)

            if plant_type == "Solar":
                generation_factor = np.random.uniform(0.25, 0.75)
            elif plant_type == "Wind":
                generation_factor = np.random.uniform(0.30, 0.85)
            elif plant_type == "Hydro":
                generation_factor = np.random.uniform(0.45, 0.90)
            elif plant_type == "Gas":
                generation_factor = np.random.uniform(0.50, 0.95)
            else:
                generation_factor = np.random.uniform(0.35, 0.85)

            energy_generated_mwh = capacity * 24 * generation_factor
            energy_consumed_mwh = energy_generated_mwh * np.random.uniform(0.03, 0.08)

            downtime_hours = np.random.choice(
                [0, 1, 2, 3, 5],
                p=[0.75, 0.10, 0.07, 0.05, 0.03]
            )

            efficiency_percent = np.random.uniform(78, 97) - downtime_hours * 1.5

            records.append({
                "date": date.strftime("%Y-%m-%d"),
                "plant_id": plant["plant_id"],
                "energy_generated_mwh": round(energy_generated_mwh, 2),
                "energy_consumed_mwh": round(energy_consumed_mwh, 2),
                "downtime_hours": downtime_hours,
                "efficiency_percent": round(max(efficiency_percent, 50), 2),
                "temperature_c": round(temperature, 2),
                "wind_speed_ms": round(wind_speed, 2),
                "humidity_percent": round(humidity, 2)
            })

    operations = pd.DataFrame(records)
    operations.to_csv(RAW_DATA_DIR / "operations_data.csv", index=False)
    return operations


def generate_sap_finance_export(plants, dates):
    cost_types = [
        "Maintenance",
        "Fuel",
        "Labor",
        "Spare Parts",
        "Inspection",
        "External Service"
    ]

    vendors = [
        "Vendor_Alpha",
        "Vendor_Beta",
        "Vendor_Gamma",
        "Vendor_Delta"
    ]

    records = []

    for date in dates:
        for _, plant in plants.iterrows():
            number_of_costs = np.random.randint(1, 4)

            for _ in range(number_of_costs):
                cost_type = np.random.choice(cost_types)

                if cost_type == "Fuel" and plant["plant_type"] == "Gas":
                    amount = np.random.uniform(1500, 6000)
                elif cost_type == "Fuel":
                    amount = np.random.uniform(50, 500)
                elif cost_type == "Maintenance":
                    amount = np.random.uniform(500, 3500)
                elif cost_type == "External Service":
                    amount = np.random.uniform(1000, 7000)
                else:
                    amount = np.random.uniform(100, 2500)

                records.append({
                    "posting_date": date.strftime("%Y-%m-%d"),
                    "cost_center": f"CC_{plant['plant_id'][-1]}001",
                    "plant_id": plant["plant_id"],
                    "gl_account": np.random.choice(["610000", "620000", "630000", "640000"]),
                    "vendor": np.random.choice(vendors),
                    "cost_type": cost_type,
                    "amount_eur": round(amount, 2),
                    "currency": "EUR"
                })

    finance = pd.DataFrame(records)
    finance.to_csv(RAW_DATA_DIR / "sap_finance_export.csv", index=False)
    return finance


def generate_market_price_data(dates):
    records = []

    for date in dates:
        weekday = date.weekday()
        base_price = 80 if weekday < 5 else 65
        market_price = np.random.normal(base_price, 12)

        records.append({
            "date": date.strftime("%Y-%m-%d"),
            "market_price_eur_mwh": round(max(market_price, 10), 2)
        })

    market = pd.DataFrame(records)
    market.to_csv(RAW_DATA_DIR / "market_price_data.csv", index=False)
    return market


def main():
    create_folders()

    dates = generate_date_range(start_date="2025-01-01", days=180)

    plants = generate_plant_metadata()
    operations = generate_operations_data(plants, dates)
    finance = generate_sap_finance_export(plants, dates)
    market = generate_market_price_data(dates)

    print("Synthetic datasets generated successfully.")
    print(f"Plant metadata rows: {len(plants)}")
    print(f"Operations rows: {len(operations)}")
    print(f"SAP finance rows: {len(finance)}")
    print(f"Market price rows: {len(market)}")

    print("\nFiles created:")
    print("data/raw/plant_metadata.csv")
    print("data/raw/operations_data.csv")
    print("data/raw/sap_finance_export.csv")
    print("data/raw/market_price_data.csv")


if __name__ == "__main__":
    main()