# OpsPulse AI - ML Model Benchmark Report

This report compares multiple machine learning models for predicting next-day energy generation.

## Prediction Target

`next_day_energy_generated_mwh`

## Models Compared

- Random Forest
- Linear Regression
- Gradient Boosting
- Dummy Baseline

## Model Performance

| model_name        |    MAE |   RMSE |      R2 |   MAPE_percent |
|:------------------|-------:|-------:|--------:|---------------:|
| Random Forest     | 321.55 | 390.39 |  0.6334 |          21.52 |
| Linear Regression | 337.32 | 395.04 |  0.6246 |          22.55 |
| Gradient Boosting | 337.42 | 404.8  |  0.6058 |          22.88 |
| Dummy Baseline    | 496.56 | 645.83 | -0.0033 |          33.29 |


## Best Model

The best model based on lowest RMSE is: **Random Forest**.


## Output Files

- Model metrics: `reports\model_benchmark_results.csv`
- Predictions: `reports\model_predictions.csv`
- Saved model: `models\best_model.pkl`
- RMSE comparison plot: `reports/model_comparison_rmse.png`
- Actual vs predicted plot: `reports/actual_vs_predicted.png`


## Interpretation

The benchmark compares a simple baseline model against linear and tree-based regression models. The best model can be used in the next project phase for an API prototype and dashboard integration.