from pathlib import Path

import duckdb


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATABASE_PATH = PROJECT_ROOT / "data" / "warehouse" / "opspulse.duckdb"
SQL_DIR = PROJECT_ROOT / "sql"
REPORTS_DIR = PROJECT_ROOT / "reports"


QUERY_FILES = [
    "monthly_kpis.sql",
    "plant_performance.sql",
    "cost_analysis.sql",
    "high_risk_plants.sql",
]


def run_query(connection, query_file):
    query_path = SQL_DIR / query_file

    with open(query_path, "r", encoding="utf-8") as file:
        query = file.read()

    result = connection.execute(query).fetchdf()
    return result


def main():
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    connection = duckdb.connect(str(DATABASE_PATH))

    for query_file in QUERY_FILES:
        print(f"\nRunning query: {query_file}")

        result = run_query(connection, query_file)

        output_name = query_file.replace(".sql", ".csv")
        output_path = REPORTS_DIR / output_name

        result.to_csv(output_path, index=False)

        print(f"Rows returned: {len(result)}")
        print(f"Saved result to: {output_path}")

    connection.close()

    print("\nAll SQL queries executed successfully.")


if __name__ == "__main__":
    main()