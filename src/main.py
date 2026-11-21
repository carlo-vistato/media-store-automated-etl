from extract import extract_tables
from transform import transform_to_star_schema
from load import load_to_dwh


def run_pipeline():
    print("=== AVVIO PIPELINE ETL ===")

    # 1. Estrae le tabelle grezze da PostgreSQL
    raw_data = extract_tables()

    # 2. Trasforma e crea lo Star Schema (3 Dimensioni + 1 Fact)
    star_schema = transform_to_star_schema(raw_data)

    # 3. Carica tutto nel Data Warehouse (schema dwh) e applica PK/FK
    load_to_dwh(star_schema, "sql_02_dwh_constraints.sql")

    print("=== PIPELINE COMPLETATA ===")


if __name__ == "__main__":
    run_pipeline()