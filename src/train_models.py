from pathlib import Path

import joblib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyRegressor
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler


PROJECT_ROOT = Path(__file__).resolve().parents[1]

DATA_PATH = PROJECT_ROOT / "data" / "processed" / "ml_features.csv"
REPORTS_DIR = PROJECT_ROOT / "reports"
MODELS_DIR = PROJECT_ROOT / "models"

TARGET_COLUMN = "next_day_energy_generated_mwh"


def load_data():
    """Load ML-ready dataset."""
    df = pd.read_csv(DATA_PATH)
    df["date"] = pd.to_datetime(df["date"])
    return df


def split_data_by_time(df):
    """
    Time-based train-test split.

    We train on earlier dates and test on later dates.
    This is more realistic than random splitting for forecasting.
    """
    df = df.sort_values("date").copy()

    unique_dates = sorted(df["date"].unique())
    cutoff_index = int(len(unique_dates) * 0.8)
    cutoff_date = unique_dates[cutoff_index]

    train_df = df[df["date"] < cutoff_date].copy()
    test_df = df[df["date"] >= cutoff_date].copy()

    return train_df, test_df, cutoff_date


def prepare_features(train_df, test_df):
    """Separate features and target."""

    drop_columns = [
        "date",
        TARGET_COLUMN,
    ]

    X_train = train_df.drop(columns=drop_columns)
    y_train = train_df[TARGET_COLUMN]

    X_test = test_df.drop(columns=drop_columns)
    y_test = test_df[TARGET_COLUMN]

    categorical_features = [
        "plant_id",
        "plant_type",
        "region",
    ]

    numeric_features = [
        col for col in X_train.columns if col not in categorical_features
    ]

    return X_train, X_test, y_train, y_test, categorical_features, numeric_features


def create_preprocessor(categorical_features, numeric_features):
    """Create preprocessing pipeline for numeric and categorical columns."""

    numeric_transformer = Pipeline(
        steps=[
            ("scaler", StandardScaler())
        ]
    )

    categorical_transformer = Pipeline(
        steps=[
            ("onehot", OneHotEncoder(handle_unknown="ignore", sparse_output=False))
        ]
    )

    preprocessor = ColumnTransformer(
        transformers=[
            ("num", numeric_transformer, numeric_features),
            ("cat", categorical_transformer, categorical_features),
        ]
    )

    return preprocessor


def mean_absolute_percentage_error_safe(y_true, y_pred):
    """Calculate MAPE safely, avoiding division by zero."""
    y_true = np.array(y_true)
    y_pred = np.array(y_pred)

    epsilon = 1e-8
    return np.mean(np.abs((y_true - y_pred) / np.maximum(np.abs(y_true), epsilon))) * 100


def evaluate_model(model_name, model, X_test, y_test):
    """Evaluate one model and return metrics."""
    predictions = model.predict(X_test)

    mae = mean_absolute_error(y_test, predictions)
    rmse = np.sqrt(mean_squared_error(y_test, predictions))
    r2 = r2_score(y_test, predictions)
    mape = mean_absolute_percentage_error_safe(y_test, predictions)

    metrics = {
        "model_name": model_name,
        "MAE": round(mae, 2),
        "RMSE": round(rmse, 2),
        "R2": round(r2, 4),
        "MAPE_percent": round(mape, 2),
    }

    return metrics, predictions


def train_and_evaluate_models(X_train, X_test, y_train, y_test, preprocessor):
    """Train multiple models and compare performance."""

    models = {
        "Dummy Baseline": DummyRegressor(strategy="mean"),
        "Linear Regression": LinearRegression(),
        "Random Forest": RandomForestRegressor(
            n_estimators=200,
            random_state=42,
            max_depth=10,
        ),
        "Gradient Boosting": GradientBoostingRegressor(
            random_state=42,
            n_estimators=200,
            learning_rate=0.05,
            max_depth=3,
        ),
    }

    results = []
    predictions_dict = {}
    trained_models = {}

    for model_name, regressor in models.items():
        print(f"Training model: {model_name}")

        pipeline = Pipeline(
            steps=[
                ("preprocessor", preprocessor),
                ("model", regressor),
            ]
        )

        pipeline.fit(X_train, y_train)

        metrics, predictions = evaluate_model(
            model_name=model_name,
            model=pipeline,
            X_test=X_test,
            y_test=y_test,
        )

        results.append(metrics)
        predictions_dict[model_name] = predictions
        trained_models[model_name] = pipeline

        print(metrics)

    results_df = pd.DataFrame(results)
    results_df = results_df.sort_values("RMSE", ascending=True)

    best_model_name = results_df.iloc[0]["model_name"]
    best_model = trained_models[best_model_name]
    best_predictions = predictions_dict[best_model_name]

    return results_df, best_model_name, best_model, best_predictions


def save_outputs(results_df, best_model_name, best_model, test_df, y_test, best_predictions):
    """Save metrics, predictions, model file, plots and markdown report."""

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    MODELS_DIR.mkdir(parents=True, exist_ok=True)

    metrics_path = REPORTS_DIR / "model_benchmark_results.csv"
    results_df.to_csv(metrics_path, index=False)

    predictions_df = test_df[["date", "plant_id", "plant_type", "region"]].copy()
    predictions_df["actual_next_day_energy_generated_mwh"] = y_test.values
    predictions_df["predicted_next_day_energy_generated_mwh"] = best_predictions
    predictions_df["prediction_error_mwh"] = (
        predictions_df["actual_next_day_energy_generated_mwh"]
        - predictions_df["predicted_next_day_energy_generated_mwh"]
    )

    predictions_path = REPORTS_DIR / "model_predictions.csv"
    predictions_df.to_csv(predictions_path, index=False)

    model_path = MODELS_DIR / "best_model.pkl"
    joblib.dump(best_model, model_path)

    create_plots(results_df, predictions_df)

    report_path = REPORTS_DIR / "model_benchmark_report.md"
    create_markdown_report(
        results_df=results_df,
        best_model_name=best_model_name,
        metrics_path=metrics_path,
        predictions_path=predictions_path,
        model_path=model_path,
        report_path=report_path,
    )

    print("\nFiles created:")
    print(metrics_path)
    print(predictions_path)
    print(model_path)
    print(report_path)


def create_plots(results_df, predictions_df):
    """Create simple visual plots for model evaluation."""

    plt.figure(figsize=(8, 5))
    plt.bar(results_df["model_name"], results_df["RMSE"])
    plt.title("Model Comparison by RMSE")
    plt.xlabel("Model")
    plt.ylabel("RMSE")
    plt.xticks(rotation=25, ha="right")
    plt.tight_layout()
    plt.savefig(REPORTS_DIR / "model_comparison_rmse.png")
    plt.close()

    plt.figure(figsize=(7, 7))
    plt.scatter(
        predictions_df["actual_next_day_energy_generated_mwh"],
        predictions_df["predicted_next_day_energy_generated_mwh"],
        alpha=0.7,
    )
    min_value = min(
        predictions_df["actual_next_day_energy_generated_mwh"].min(),
        predictions_df["predicted_next_day_energy_generated_mwh"].min(),
    )
    max_value = max(
        predictions_df["actual_next_day_energy_generated_mwh"].max(),
        predictions_df["predicted_next_day_energy_generated_mwh"].max(),
    )
    plt.plot([min_value, max_value], [min_value, max_value])
    plt.title("Actual vs Predicted Next-Day Energy Generation")
    plt.xlabel("Actual MWh")
    plt.ylabel("Predicted MWh")
    plt.tight_layout()
    plt.savefig(REPORTS_DIR / "actual_vs_predicted.png")
    plt.close()


def create_markdown_report(
    results_df,
    best_model_name,
    metrics_path,
    predictions_path,
    model_path,
    report_path,
):
    """Create a markdown model report."""

    report = []

    report.append("# OpsPulse AI - ML Model Benchmark Report\n")
    report.append(
        "This report compares multiple machine learning models for predicting next-day energy generation.\n"
    )

    report.append("## Prediction Target\n")
    report.append("`next_day_energy_generated_mwh`\n")

    report.append("## Models Compared\n")
    for model_name in results_df["model_name"]:
        report.append(f"- {model_name}")

    report.append("\n## Model Performance\n")
    report.append(results_df.to_markdown(index=False))

    report.append("\n\n## Best Model\n")
    report.append(f"The best model based on lowest RMSE is: **{best_model_name}**.\n")

    report.append("\n## Output Files\n")
    report.append(f"- Model metrics: `{metrics_path.relative_to(PROJECT_ROOT)}`")
    report.append(f"- Predictions: `{predictions_path.relative_to(PROJECT_ROOT)}`")
    report.append(f"- Saved model: `{model_path.relative_to(PROJECT_ROOT)}`")
    report.append("- RMSE comparison plot: `reports/model_comparison_rmse.png`")
    report.append("- Actual vs predicted plot: `reports/actual_vs_predicted.png`")

    report.append("\n\n## Interpretation\n")
    report.append(
        "The benchmark compares a simple baseline model against linear and tree-based regression models. "
        "The best model can be used in the next project phase for an API prototype and dashboard integration."
    )

    with open(report_path, "w", encoding="utf-8") as file:
        file.write("\n".join(report))


def main():
    print("Loading ML dataset...")
    df = load_data()

    print(f"Dataset rows: {len(df)}")
    print(f"Dataset columns: {len(df.columns)}")

    print("Creating time-based train-test split...")
    train_df, test_df, cutoff_date = split_data_by_time(df)

    print(f"Training rows: {len(train_df)}")
    print(f"Test rows: {len(test_df)}")
    print(f"Cutoff date: {cutoff_date}")

    print("Preparing features...")
    X_train, X_test, y_train, y_test, categorical_features, numeric_features = prepare_features(
        train_df=train_df,
        test_df=test_df,
    )

    print("Categorical features:", categorical_features)
    print("Numeric features:", numeric_features)

    print("Creating preprocessing pipeline...")
    preprocessor = create_preprocessor(
        categorical_features=categorical_features,
        numeric_features=numeric_features,
    )

    print("\nTraining and benchmarking models...")
    results_df, best_model_name, best_model, best_predictions = train_and_evaluate_models(
        X_train=X_train,
        X_test=X_test,
        y_train=y_train,
        y_test=y_test,
        preprocessor=preprocessor,
    )

    print("\nFinal model benchmark results:")
    print(results_df)

    print(f"\nBest model: {best_model_name}")

    save_outputs(
        results_df=results_df,
        best_model_name=best_model_name,
        best_model=best_model,
        test_df=test_df,
        y_test=y_test,
        best_predictions=best_predictions,
    )

    print("\nML model benchmarking completed successfully.")


if __name__ == "__main__":
    main()