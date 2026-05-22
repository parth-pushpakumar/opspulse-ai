from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"
PROCESSED_DATA_DIR = PROJECT_ROOT / "data" / "processed"


def load_raw_data():
    """Load all raw CSV files."""
    plant_metadata = pd.read_csv(RAW_DATA_DIR / "plant_metadata.csv")
    operations = pd.read_csv(RAW_DATA_DIR / "operations_data.csv")
    finance = pd.read_csv(RAW_DATA_DIR / "sap_finance_export.csv")
    market = pd.read_csv(RAW_DATA_DIR / "market_price_data.csv")

    return plant_metadata, operations, finance, market


def clean_date_columns(operations, finance, market):
    """Convert date columns from text format to proper datetime format."""
    operations["date"] = pd.to_datetime(operations["date"])
    finance["posting_date"] = pd.to_datetime(finance["posting_date"])
    market["date"] = pd.to_datetime(market["date"])

    return operations, finance, market


def create_daily_finance_table(finance):
    """Aggregate SAP-like finance data to daily plant-level cost."""
    finance_daily = (
        finance
        .groupby(["posting_date", "plant_id"], as_index=False)
        .agg(
            total_operating_cost_eur=("amount_eur", "sum"),
            number_of_cost_entries=("amount_eur", "count"),
            average_cost_entry_eur=("amount_eur", "mean"),
        )
    )

    finance_daily = finance_daily.rename(columns={"posting_date": "date"})

    return finance_daily


def create_cost_type_table(finance):
    """Create finance table by date, plant and cost type for Power BI."""
    cost_type_table = (
        finance
        .groupby(["posting_date", "plant_id", "cost_type"], as_index=False)
        .agg(total_cost_eur=("amount_eur", "sum"))
    )

    cost_type_table = cost_type_table.rename(columns={"posting_date": "date"})

    return cost_type_table


def create_master_dataset(plant_metadata, operations, finance_daily, market):
    """Merge operations, plant metadata, finance and market price data."""
    master = operations.merge(
        plant_metadata,
        on="plant_id",
        how="left"
    )

    master = master.merge(
        finance_daily,
        on=["date", "plant_id"],
        how="left"
    )

    master = master.merge(
        market,
        on="date",
        how="left"
    )

    master["total_operating_cost_eur"] = master["total_operating_cost_eur"].fillna(0)
    master["number_of_cost_entries"] = master["number_of_cost_entries"].fillna(0)
    master["average_cost_entry_eur"] = master["average_cost_entry_eur"].fillna(0)

    return master


def add_business_kpis(master):
    """Create business KPI columns."""
    master["gross_revenue_eur"] = (
        master["energy_generated_mwh"] * master["market_price_eur_mwh"]
    )

    master["net_revenue_eur"] = (
        master["gross_revenue_eur"] - master["total_operating_cost_eur"]
    )

    master["cost_per_mwh"] = (
        master["total_operating_cost_eur"] / master["energy_generated_mwh"]
    )

    master["energy_loss_mwh"] = (
        master["energy_generated_mwh"] - master["energy_consumed_mwh"]
    )

    master["utilization_percent"] = (
        master["energy_generated_mwh"] / (master["capacity_mw"] * 24) * 100
    )

    master["is_high_downtime"] = master["downtime_hours"].apply(
        lambda x: 1 if x >= 3 else 0
    )

    master["efficiency_status"] = master["efficiency_percent"].apply(
        lambda x: "High" if x >= 90 else "Medium" if x >= 80 else "Low"
    )

    master["cost_status"] = master["cost_per_mwh"].apply(
        lambda x: "High Cost" if x >= 2.0 else "Normal Cost"
    )

    return master


def add_time_features(master):
    """Add calendar-based features useful for BI and ML."""
    master["year"] = master["date"].dt.year
    master["month"] = master["date"].dt.month
    master["month_name"] = master["date"].dt.month_name()
    master["day"] = master["date"].dt.day
    master["day_of_week"] = master["date"].dt.dayofweek
    master["day_name"] = master["date"].dt.day_name()
    master["is_weekend"] = master["day_of_week"].apply(lambda x: 1 if x >= 5 else 0)

    return master


def create_ml_features(master):
    """
    Create ML-ready dataset.

    Target:
    next_day_energy_generated_mwh
    """
    ml_data = master.sort_values(["plant_id", "date"]).copy()

    ml_data["previous_day_energy_generated_mwh"] = (
        ml_data
        .groupby("plant_id")["energy_generated_mwh"]
        .shift(1)
    )

    ml_data["previous_day_efficiency_percent"] = (
        ml_data
        .groupby("plant_id")["efficiency_percent"]
        .shift(1)
    )

    ml_data["next_day_energy_generated_mwh"] = (
        ml_data
        .groupby("plant_id")["energy_generated_mwh"]
        .shift(-1)
    )

    ml_data = ml_data.dropna(
        subset=[
            "previous_day_energy_generated_mwh",
            "previous_day_efficiency_percent",
            "next_day_energy_generated_mwh",
        ]
    )

    selected_columns = [
        "date",
        "plant_id",
        "plant_type",
        "region",
        "capacity_mw",
        "temperature_c",
        "wind_speed_ms",
        "humidity_percent",
        "market_price_eur_mwh",
        "downtime_hours",
        "efficiency_percent",
        "total_operating_cost_eur",
        "cost_per_mwh",
        "day_of_week",
        "is_weekend",
        "previous_day_energy_generated_mwh",
        "previous_day_efficiency_percent",
        "next_day_energy_generated_mwh",
    ]

    return ml_data[selected_columns]


def save_processed_data(master, ml_features, cost_type_table):
    """Save processed datasets."""
    PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)

    master.to_csv(PROCESSED_DATA_DIR / "master_operations_dataset.csv", index=False)
    ml_features.to_csv(PROCESSED_DATA_DIR / "ml_features.csv", index=False)
    cost_type_table.to_csv(PROCESSED_DATA_DIR / "finance_cost_type_table.csv", index=False)

    master.to_csv(PROCESSED_DATA_DIR / "powerbi_dashboard_dataset.csv", index=False)


def main():
    print("Loading raw data...")
    plant_metadata, operations, finance, market = load_raw_data()

    print("Cleaning date columns...")
    operations, finance, market = clean_date_columns(operations, finance, market)

    print("Creating daily finance table...")
    finance_daily = create_daily_finance_table(finance)

    print("Creating cost type table...")
    cost_type_table = create_cost_type_table(finance)

    print("Creating master dataset...")
    master = create_master_dataset(
        plant_metadata=plant_metadata,
        operations=operations,
        finance_daily=finance_daily,
        market=market,
    )

    print("Adding business KPIs...")
    master = add_business_kpis(master)

    print("Adding time features...")
    master = add_time_features(master)

    print("Creating ML feature dataset...")
    ml_features = create_ml_features(master)

    print("Saving processed data...")
    save_processed_data(master, ml_features, cost_type_table)

    print("\nData cleaning completed successfully.")
    print(f"Master dataset rows: {len(master)}")
    print(f"ML feature rows: {len(ml_features)}")
    print(f"Cost type table rows: {len(cost_type_table)}")

    print("\nFiles created:")
    print("data/processed/master_operations_dataset.csv")
    print("data/processed/ml_features.csv")
    print("data/processed/finance_cost_type_table.csv")
    print("data/processed/powerbi_dashboard_dataset.csv")


if __name__ == "__main__":
    main()