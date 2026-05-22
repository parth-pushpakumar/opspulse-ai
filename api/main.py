from pathlib import Path
from typing import Optional

import joblib
import pandas as pd
from fastapi import FastAPI
from pydantic import BaseModel, Field


PROJECT_ROOT = Path(__file__).resolve().parents[1]
MODEL_PATH = PROJECT_ROOT / "models" / "best_model.pkl"

app = FastAPI(
    title="OpsPulse AI Prediction API",
    description="API prototype for predicting next-day energy generation using the best trained ML model.",
    version="1.0.0",
)


class PredictionInput(BaseModel):
    date: str = Field(..., example="2025-06-01")

    plant_id: str = Field(..., example="PLANT_A")
    plant_type: str = Field(..., example="Wind")
    region: str = Field(..., example="North")
    capacity_mw: float = Field(..., example=120)

    temperature_c: float = Field(..., example=14.5)
    wind_speed_ms: float = Field(..., example=7.2)
    humidity_percent: float = Field(..., example=65.0)
    market_price_eur_mwh: float = Field(..., example=82.5)

    downtime_hours: float = Field(..., example=1)
    efficiency_percent: float = Field(..., example=88.5)
    total_operating_cost_eur: float = Field(..., example=3500)

    current_energy_generated_mwh: float = Field(
        ...,
        example=1800,
        description="Used only to calculate cost_per_mwh."
    )

    previous_day_energy_generated_mwh: float = Field(..., example=1750)
    previous_day_efficiency_percent: float = Field(..., example=87.0)

    cost_per_mwh: Optional[float] = Field(
        default=None,
        example=1.94,
        description="Optional. If not provided, it is calculated automatically."
    )


def load_model():
    if not MODEL_PATH.exists():
        raise FileNotFoundError(f"Model file not found at: {MODEL_PATH}")

    return joblib.load(MODEL_PATH)


model = load_model()


def prepare_input_dataframe(input_data: PredictionInput) -> pd.DataFrame:
    date_value = pd.to_datetime(input_data.date)

    if input_data.cost_per_mwh is None:
        cost_per_mwh = (
            input_data.total_operating_cost_eur
            / input_data.current_energy_generated_mwh
        )
    else:
        cost_per_mwh = input_data.cost_per_mwh

    input_dict = {
        "plant_id": input_data.plant_id,
        "plant_type": input_data.plant_type,
        "region": input_data.region,
        "capacity_mw": input_data.capacity_mw,
        "temperature_c": input_data.temperature_c,
        "wind_speed_ms": input_data.wind_speed_ms,
        "humidity_percent": input_data.humidity_percent,
        "market_price_eur_mwh": input_data.market_price_eur_mwh,
        "downtime_hours": input_data.downtime_hours,
        "efficiency_percent": input_data.efficiency_percent,
        "total_operating_cost_eur": input_data.total_operating_cost_eur,
        "cost_per_mwh": cost_per_mwh,
        "day_of_week": date_value.dayofweek,
        "is_weekend": 1 if date_value.dayofweek >= 5 else 0,
        "previous_day_energy_generated_mwh": input_data.previous_day_energy_generated_mwh,
        "previous_day_efficiency_percent": input_data.previous_day_efficiency_percent,
    }

    return pd.DataFrame([input_dict])


@app.get("/")
def root():
    return {
        "message": "OpsPulse AI Prediction API is running.",
        "model_path": str(MODEL_PATH),
        "available_endpoints": [
            "/predict",
            "/model-info",
            "/docs"
        ],
    }


@app.get("/model-info")
def model_info():
    return {
        "project": "OpsPulse AI",
        "model_file": "best_model.pkl",
        "prediction_target": "next_day_energy_generated_mwh",
        "model_type": "Saved scikit-learn pipeline",
        "input_format": "JSON",
    }


@app.post("/predict")
def predict_next_day_energy(input_data: PredictionInput):
    input_df = prepare_input_dataframe(input_data)

    prediction = model.predict(input_df)[0]

    return {
        "plant_id": input_data.plant_id,
        "plant_type": input_data.plant_type,
        "region": input_data.region,
        "prediction_target": "next_day_energy_generated_mwh",
        "predicted_next_day_energy_generated_mwh": round(float(prediction), 2),
        "calculated_cost_per_mwh": round(float(input_df["cost_per_mwh"].iloc[0]), 2),
        "message": "Prediction generated successfully.",
    }