from pathlib import Path

import duckdb


PROJECT_ROOT = Path(__file__).resolve().parents[1]
PROCESSED_DATA_DIR = PROJECT_ROOT / "data" / "processed"
WAREHOUSE_DIR = PROJECT_ROOT / "data" / "warehouse"

DATABASE_PATH = WAREHOUSE_DIR / "opspulse.duckdb"


def create_database():
    WAREHOUSE_DIR.mkdir(parents=True, exist_ok=True)

    connection = duckdb.connect(str(DATABASE_PATH))

    master_path = PROCESSED_DATA_DIR / "master_operations_dataset.csv"
    ml_features_path = PROCESSED_DATA_DIR / "ml_features.csv"
    finance_cost_type_path = PROCESSED_DATA_DIR / "finance_cost_type_table.csv"

    connection.execute("DROP TABLE IF EXISTS master_operations")
    connection.execute("DROP TABLE IF EXISTS ml_features")
    connection.execute("DROP TABLE IF EXISTS finance_cost_type")

    connection.execute(
        f"""
        CREATE TABLE master_operations AS
        SELECT *
        FROM read_csv_auto('{master_path.as_posix()}')
        """
    )

    connection.execute(
        f"""
        CREATE TABLE ml_features AS
        SELECT *
        FROM read_csv_auto('{ml_features_path.as_posix()}')
        """
    )

    connection.execute(
        f"""
        CREATE TABLE finance_cost_type AS
        SELECT *
        FROM read_csv_auto('{finance_cost_type_path.as_posix()}')
        """
    )

    return connection


def check_tables(connection):
    tables = connection.execute("SHOW TABLES").fetchdf()
    print("\nTables created:")
    print(tables)

    print("\nmaster_operations rows:")
    print(connection.execute("SELECT COUNT(*) AS rows FROM master_operations").fetchdf())

    print("\nml_features rows:")
    print(connection.execute("SELECT COUNT(*) AS rows FROM ml_features").fetchdf())

    print("\nfinance_cost_type rows:")
    print(connection.execute("SELECT COUNT(*) AS rows FROM finance_cost_type").fetchdf())


def main():
    print("Creating DuckDB analytics database...")

    connection = create_database()
    check_tables(connection)

    connection.close()

    print("\nDatabase created successfully.")
    print(f"Database saved at: {DATABASE_PATH}")


if __name__ == "__main__":
    main()