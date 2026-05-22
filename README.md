# OpsPulse AI

OpsPulse AI is an end-to-end Business Intelligence and Machine Learning project for operations analytics. The project simulates a realistic company scenario where operational plant data, SAP-like financial data, market price data, and plant metadata are combined to generate business KPIs, SQL reports, machine learning forecasts, and an API-based prediction prototype.

## Project Objective

The goal of this project is to demonstrate a complete analytics workflow, starting from raw multi-source data and ending with business reports, machine learning model benchmarking, and a FastAPI prediction endpoint.

The project answers questions such as:

- Which plant is performing best?
- Which plant has high operating cost?
- What is the cost per MWh?
- Which plants have high downtime or low efficiency?
- Can we predict next-day energy generation?
- Which machine learning model performs best?

## Tech Stack

- Python
- Pandas
- NumPy
- DuckDB
- SQL
- scikit-learn
- Matplotlib
- FastAPI
- Uvicorn
- Joblib
- Power BI planned
- Git/GitHub planned

## Project Structure

```text
opspulse-ai/
│
├── api/
│   ├── __init__.py
│   └── main.py
│
├── data/
│   ├── raw/
│   ├── processed/
│   └── warehouse/
│
├── models/
│   └── best_model.pkl
│
├── powerbi/
│
├── reports/
│
├── sql/
│   ├── monthly_kpis.sql
│   ├── plant_performance.sql
│   ├── cost_analysis.sql
│   └── high_risk_plants.sql
│
├── src/
│   ├── data_generator.py
│   ├── data_quality_check.py
│   ├── data_cleaning.py
│   ├── database.py
│   ├── run_sql_queries.py
│   ├── train_models.py
│   └── test_setup.py
│
├── tests/
├── requirements.txt
├── .gitignore
└── README.md
```

## Project Pipeline

```text
Synthetic raw data
        ↓
Data quality check
        ↓
Data cleaning and KPI engineering
        ↓
Processed datasets
        ↓
DuckDB analytics database
        ↓
SQL reports
        ↓
Machine learning model benchmarking
        ↓
Best model saved
        ↓
FastAPI prediction API
```

## Data Sources

This project uses synthetic but realistic business-style datasets. The data was generated using Python because real enterprise data such as SAP finance exports, plant operations data, and internal cost records are usually confidential.

The generated datasets are:

| Dataset | Description |
|---|---|
| `plant_metadata.csv` | Plant name, type, region, capacity, and commissioning year |
| `operations_data.csv` | Daily energy generation, energy consumption, downtime, efficiency, and weather-related data |
| `sap_finance_export.csv` | SAP-like financial export with cost centers, vendors, GL accounts, cost types, and amounts |
| `market_price_data.csv` | Daily market electricity price data |

## Data Quality Check

A data quality report is generated using:

```bash
python src/data_quality_check.py
```

The report checks:

- row counts
- column counts
- missing values
- duplicate rows
- data types
- sample records

Output:

```text
reports/data_quality_report.md
```

## Data Cleaning and KPI Engineering

The data cleaning script merges all raw datasets and creates business KPIs.

Run:

```bash
python src/data_cleaning.py
```

Processed outputs:

```text
data/processed/master_operations_dataset.csv
data/processed/ml_features.csv
data/processed/finance_cost_type_table.csv
data/processed/powerbi_dashboard_dataset.csv
```

Important KPIs created:

| KPI | Meaning |
|---|---|
| `gross_revenue_eur` | Revenue before subtracting operating cost |
| `net_revenue_eur` | Revenue after subtracting operating cost |
| `cost_per_mwh` | Operating cost per unit of energy generated |
| `energy_loss_mwh` | Difference between energy generated and consumed |
| `utilization_percent` | Percentage of available plant capacity used |
| `efficiency_status` | High, medium, or low efficiency category |
| `cost_status` | Normal cost or high cost category |
| `is_high_downtime` | Flag for plants with high downtime |

## DuckDB Analytics Database

The processed datasets are loaded into a local DuckDB database.

Run:

```bash
python src/database.py
```

Database output:

```text
data/warehouse/opspulse.duckdb
```

Tables created:

```text
master_operations
ml_features
finance_cost_type
```

## SQL Reports

The project includes SQL queries for business reporting.

SQL files:

```text
sql/monthly_kpis.sql
sql/plant_performance.sql
sql/cost_analysis.sql
sql/high_risk_plants.sql
```

Run all SQL reports:

```bash
python src/run_sql_queries.py
```

Generated reports:

| Report | Purpose |
|---|---|
| `monthly_kpis.csv` | Monthly KPI summary by region and plant type |
| `plant_performance.csv` | Plant-level performance comparison |
| `cost_analysis.csv` | Cost breakdown by plant and cost type |
| `high_risk_plants.csv` | Risk classification based on cost, efficiency, and downtime |

## Machine Learning Benchmarking

The ML task is to predict:

```text
next_day_energy_generated_mwh
```

The models compared are:

- Dummy Baseline
- Linear Regression
- Random Forest
- Gradient Boosting

Run:

```bash
python src/train_models.py
```

Best model:

```text
Random Forest
```

Model results:

| Model | MAE | RMSE | R² | MAPE |
|---|---:|---:|---:|---:|
| Random Forest | 321.55 | 390.39 | 0.6334 | 21.52% |
| Linear Regression | 337.32 | 395.04 | 0.6246 | 22.55% |
| Gradient Boosting | 337.42 | 404.80 | 0.6058 | 22.88% |
| Dummy Baseline | 496.56 | 645.83 | -0.0033 | 33.29% |

Outputs:

```text
reports/model_benchmark_results.csv
reports/model_predictions.csv
reports/model_benchmark_report.md
reports/model_comparison_rmse.png
reports/actual_vs_predicted.png
models/best_model.pkl
```

## FastAPI Prediction API

The saved Random Forest model is exposed through a FastAPI prediction endpoint.

Run:

```bash
python -m uvicorn api.main:app --reload
```

Open:

```text
http://127.0.0.1:8000/docs
```

Main endpoint:

```text
POST /predict
```

Example input:

```json
{
  "date": "2025-06-01",
  "plant_id": "PLANT_A",
  "plant_type": "Wind",
  "region": "North",
  "capacity_mw": 120,
  "temperature_c": 14.5,
  "wind_speed_ms": 7.2,
  "humidity_percent": 65,
  "market_price_eur_mwh": 82.5,
  "downtime_hours": 1,
  "efficiency_percent": 88.5,
  "total_operating_cost_eur": 3500,
  "current_energy_generated_mwh": 1800,
  "previous_day_energy_generated_mwh": 1750,
  "previous_day_efficiency_percent": 87,
  "cost_per_mwh": null
}
```

Example output:

```json
{
  "plant_id": "PLANT_A",
  "plant_type": "Wind",
  "region": "North",
  "prediction_target": "next_day_energy_generated_mwh",
  "predicted_next_day_energy_generated_mwh": 1509.24,
  "calculated_cost_per_mwh": 1.94,
  "message": "Prediction generated successfully."
}
```

## Power BI Dashboard

An interactive Power BI dashboard was created to visualize operational KPIs, plant performance, financial cost analysis, machine learning forecasting results, and risk monitoring.

Dashboard pages:

1. Executive Overview
2. Plant Performance
3. Financial Cost Analysis
4. ML Forecasting Performance
5. Risk Monitoring

### Executive Overview

![Executive Overview](powerbi/screenshots/01_executive_overview.png)

### Plant Performance

![Plant Performance](powerbi/screenshots/02_plant_performance.png)

### Financial Cost Analysis

![Financial Cost Analysis](powerbi/screenshots/03_financial_cost_analysis.png)

### ML Forecasting Performance

![ML Forecasting Performance](powerbi/screenshots/04_ml_forecasting_performance.png)

### Risk Monitoring

![Risk Monitoring](powerbi/screenshots/05_risk_monitoring.png)

## Current Status

Completed:

- Project setup
- Conda environment setup
- Synthetic data generation
- Data quality report
- Data cleaning and KPI engineering
- DuckDB analytics database
- SQL reporting layer
- ML model benchmarking
- Best model saved
- FastAPI prediction API
- Project cleanup
- Power BI dashboard
- Dashboard screenshots
- `requirements.txt`
- `.gitignore`

Pending:

- GitHub upload
- AI assistant extension
- n8n workflow automation extension
- Cloud/AWS/Azure extension

## Future Improvements

Planned extensions:

- Build an interactive Power BI dashboard
- Add a context-aware AI assistant
- Add memory-based user preferences
- Add recommendation engine for high-risk plants
- Add n8n workflow automation
- Add RAG-style business question answering
- Add AWS or Azure deployment architecture
- Add unit tests and CI/CD pipeline