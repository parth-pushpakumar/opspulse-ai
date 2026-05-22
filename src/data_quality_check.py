from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"
REPORTS_DIR = PROJECT_ROOT / "reports"


DATASETS = {
    "Plant Metadata": "plant_metadata.csv",
    "Operations Data": "operations_data.csv",
    "SAP Finance Export": "sap_finance_export.csv",
    "Market Price Data": "market_price_data.csv",
}


def summarize_dataset(name, file_path):
    df = pd.read_csv(file_path)

    summary = []
    summary.append(f"# {name}\n")
    summary.append(f"**File:** `{file_path.name}`\n")
    summary.append(f"**Rows:** {df.shape[0]}\n")
    summary.append(f"**Columns:** {df.shape[1]}\n")

    summary.append("\n## Column Names\n")
    for col in df.columns:
        summary.append(f"- {col}")

    summary.append("\n\n## Missing Values\n")
    missing = df.isna().sum()
    if missing.sum() == 0:
        summary.append("No missing values found.\n")
    else:
        for col, count in missing.items():
            if count > 0:
                summary.append(f"- {col}: {count}")

    duplicate_count = df.duplicated().sum()
    summary.append("\n## Duplicate Rows\n")
    summary.append(f"Duplicate rows found: {duplicate_count}\n")

    summary.append("\n## Data Types\n")
    summary.append(df.dtypes.astype(str).to_markdown())

    summary.append("\n\n## First 5 Rows\n")
    summary.append(df.head().to_markdown(index=False))

    summary.append("\n\n---\n")

    return "\n".join(summary)


def main():
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    full_report = []
    full_report.append("# OpsPulse AI - Data Quality Report\n")
    full_report.append(
        "This report summarizes the structure and quality of the raw datasets used in the project.\n"
    )

    for dataset_name, filename in DATASETS.items():
        file_path = RAW_DATA_DIR / filename

        if not file_path.exists():
            full_report.append(f"\n# {dataset_name}\n")
            full_report.append(f"File not found: `{filename}`\n")
            continue

        report_section = summarize_dataset(dataset_name, file_path)
        full_report.append(report_section)

    output_path = REPORTS_DIR / "data_quality_report.md"

    with open(output_path, "w", encoding="utf-8") as file:
        file.write("\n".join(full_report))

    print("Data quality report generated successfully.")
    print(f"Report saved at: {output_path}")


if __name__ == "__main__":
    main()
    