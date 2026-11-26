from src.extract import estrai_tabelle
from src.transform import trasforma_in_star_schema
from src.load import carica_nel_dwh


def run_pipeline():
    print("=== AVVIO PIPELINE ETL ===")

    try:
        # 1. Estrae solo le nuove fatture e le anagrafiche da PostgreSQL
        dati_grezzi = estrai_tabelle()

        # 2. Trasforma e crea lo Star Schema (3 Dimensioni + 1 Fact)
        star_schema = trasforma_in_star_schema(dati_grezzi)

        # 3. Carica nel Data Warehouse (inizializza al primo avvio, poi aggiorna in modo idempotente)
        carica_nel_dwh(star_schema, "sql_02_dwh_ddl_constraints.sql")

        print("=== PIPELINE COMPLETATA ===")

    except Exception as e:
        print(f"\n[ERRORE PIPELINE]: {e}")
        raise


if __name__ == "__main__":
    run_pipeline()