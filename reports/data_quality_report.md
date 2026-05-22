# OpsPulse AI - Data Quality Report

This report summarizes the structure and quality of the raw datasets used in the project.

# Plant Metadata

**File:** `plant_metadata.csv`

**Rows:** 5

**Columns:** 6


## Column Names

- plant_id
- plant_name
- region
- plant_type
- capacity_mw
- commission_year


## Missing Values

No missing values found.


## Duplicate Rows

Duplicate rows found: 0


## Data Types

|                 | 0     |
|:----------------|:------|
| plant_id        | str   |
| plant_name      | str   |
| region          | str   |
| plant_type      | str   |
| capacity_mw     | int64 |
| commission_year | int64 |


## First 5 Rows

| plant_id   | plant_name         | region   | plant_type   |   capacity_mw |   commission_year |
|:-----------|:-------------------|:---------|:-------------|--------------:|------------------:|
| PLANT_A    | North Wind Park    | North    | Wind         |           120 |              2017 |
| PLANT_B    | South Solar Farm   | South    | Solar        |            95 |              2019 |
| PLANT_C    | Central Gas Unit   | Central  | Gas          |           150 |              2015 |
| PLANT_D    | East Hydro Station | East     | Hydro        |            80 |              2012 |
| PLANT_E    | West Hybrid Plant  | West     | Hybrid       |           110 |              2021 |


---

# Operations Data

**File:** `operations_data.csv`

**Rows:** 900

**Columns:** 9


## Column Names

- date
- plant_id
- energy_generated_mwh
- energy_consumed_mwh
- downtime_hours
- efficiency_percent
- temperature_c
- wind_speed_ms
- humidity_percent


## Missing Values

No missing values found.


## Duplicate Rows

Duplicate rows found: 0


## Data Types

|                      | 0       |
|:---------------------|:--------|
| date                 | str     |
| plant_id             | str     |
| energy_generated_mwh | float64 |
| energy_consumed_mwh  | float64 |
| downtime_hours       | int64   |
| efficiency_percent   | float64 |
| temperature_c        | float64 |
| wind_speed_ms        | float64 |
| humidity_percent     | float64 |


## First 5 Rows

| date       | plant_id   |   energy_generated_mwh |   energy_consumed_mwh |   downtime_hours |   efficiency_percent |   temperature_c |   wind_speed_ms |   humidity_percent |
|:-----------|:-----------|-----------------------:|----------------------:|-----------------:|---------------------:|----------------:|----------------:|-------------------:|
| 2025-01-01 | PLANT_A    |                1812.28 |                 68.51 |                0 |                79.1  |           15.97 |            5.59 |              76.6  |
| 2025-01-01 | PLANT_B    |                 593.47 |                 46.58 |                1 |                80.53 |           14.23 |            9.03 |              75.4  |
| 2025-01-01 | PLANT_C    |                2650.11 |                136.74 |                0 |                89.63 |            8.29 |            4.6  |              55.21 |
| 2025-01-01 | PLANT_D    |                1258.04 |                 87.13 |                0 |                87.77 |            8.58 |            3.77 |              58.32 |
| 2025-01-01 | PLANT_E    |                1149.09 |                 38.21 |                3 |                91.85 |            7.64 |            6.33 |              70.38 |


---

# SAP Finance Export

**File:** `sap_finance_export.csv`

**Rows:** 1787

**Columns:** 8


## Column Names

- posting_date
- cost_center
- plant_id
- gl_account
- vendor
- cost_type
- amount_eur
- currency


## Missing Values

No missing values found.


## Duplicate Rows

Duplicate rows found: 0


## Data Types

|              | 0       |
|:-------------|:--------|
| posting_date | str     |
| cost_center  | str     |
| plant_id     | str     |
| gl_account   | int64   |
| vendor       | str     |
| cost_type    | str     |
| amount_eur   | float64 |
| currency     | str     |


## First 5 Rows

| posting_date   | cost_center   | plant_id   |   gl_account | vendor       | cost_type        |   amount_eur | currency   |
|:---------------|:--------------|:-----------|-------------:|:-------------|:-----------------|-------------:|:-----------|
| 2025-01-01     | CC_A001       | PLANT_A    |       640000 | Vendor_Beta  | Spare Parts      |       758.59 | EUR        |
| 2025-01-01     | CC_B001       | PLANT_B    |       620000 | Vendor_Delta | Maintenance      |      3323.64 | EUR        |
| 2025-01-01     | CC_B001       | PLANT_B    |       610000 | Vendor_Beta  | Maintenance      |      2151.64 | EUR        |
| 2025-01-01     | CC_B001       | PLANT_B    |       610000 | Vendor_Alpha | External Service |      1749.74 | EUR        |
| 2025-01-01     | CC_C001       | PLANT_C    |       630000 | Vendor_Delta | Maintenance      |      1263.99 | EUR        |


---

# Market Price Data

**File:** `market_price_data.csv`

**Rows:** 180

**Columns:** 2


## Column Names

- date
- market_price_eur_mwh


## Missing Values

No missing values found.


## Duplicate Rows

Duplicate rows found: 0


## Data Types

|                      | 0       |
|:---------------------|:--------|
| date                 | str     |
| market_price_eur_mwh | float64 |


## First 5 Rows

| date       |   market_price_eur_mwh |
|:-----------|-----------------------:|
| 2025-01-01 |                  84.86 |
| 2025-01-02 |                  69.85 |
| 2025-01-03 |                  60.68 |
| 2025-01-04 |                  74.04 |
| 2025-01-05 |                  52.02 |


---
