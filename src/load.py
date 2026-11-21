import os
from pathlib import Path
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

# 1. Carica le variabili dal file .env
load_dotenv()

# 2. Crea l'engine
engine = create_engine(
    f"postgresql+psycopg2://{os.getenv('DB_USER')}:{os.getenv('DB_PASSWORD')}@"
    f"{os.getenv('DB_HOST')}:{os.getenv('DB_PORT')}/{os.getenv('DB_NAME')}"
)


def load_to_dwh(star_schema: dict, constraints_sql_path: str):
    """Carica lo Star Schema nello schema 'dwh' su PostgreSQL e applica i vincoli."""
    print("--- [3/3] Caricamento Data Warehouse su PostgreSQL in corso... ---")

    with engine.begin() as conn:
        # 1. Azzera e ricrea lo schema 'dwh' (garantisce idempotenza)
        conn.execute(text("DROP SCHEMA IF EXISTS dwh CASCADE; CREATE SCHEMA dwh;"))

        # 2. Scrive le 4 tabelle su PostgreSQL
        for table_name, df in star_schema.items():
            # Salvataggio su PostgreSQL
            df.to_sql(
                name=table_name,
                con=conn,
                schema="dwh",
                index=False,
                method="multi",
                chunksize=1000,
            )
            print(f"  -> Caricata tabella 'dwh.{table_name}': {len(df)} righe")

        # 3. Esegue lo script SQL per creare PK, FK e Indici
        sql_script = Path(constraints_sql_path).read_text(encoding="utf-8")
        conn.execute(text(sql_script))

    print("Vincoli relazionali (PK/FK) e indici applicati con successo.")