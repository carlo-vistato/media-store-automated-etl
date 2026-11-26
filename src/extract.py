from sqlalchemy import text
import pandas as pd
from src.db import engine


def leggi_ultimo_id_fattura():
    """Legge l'ultimo invoice_id salvato nel Data Warehouse (0 se la tabella non esiste o è vuota)."""
    with engine.connect() as conn:
        # esiste la tabella dei fatti?
        esiste = conn.execute(text("SELECT to_regclass('dwh.fact_invoice_line')")).scalar()
        if not esiste:
            return 0

        ultimo_id = conn.execute(text("SELECT MAX(invoice_id) FROM dwh.fact_invoice_line")).scalar()

    if ultimo_id is None:
        return 0
    return ultimo_id


def estrai_tabelle():
    """Estrae solo le nuove fatture e le tabelle anagrafiche dal database sorgente."""
    print("[1/3] Estrazione dati sorgente in corso...")

    ultimo_id = leggi_ultimo_id_fattura()
    print(f"  -> Ultimo invoice_id nel DWH: {ultimo_id}")

    query_fatture = text("SELECT * FROM invoice WHERE invoice_id > :ultimo_id")
    query_righe_fatture = text("SELECT * FROM invoice_line WHERE invoice_id > :ultimo_id")

    dati_grezzi = {
        # Scarica le nuove fatture
        "invoice": pd.read_sql(query_fatture, engine, params={"ultimo_id": ultimo_id}),
        # solo le nuove righe di dettaglio (invoice_line, le singole canzoni comprate) appartenenti a quelle stesse fatture
        "invoice_line": pd.read_sql(query_righe_fatture, engine, params={"ultimo_id": ultimo_id}),

        "customer": pd.read_sql("SELECT * FROM customer", engine),
        "track": pd.read_sql("SELECT * FROM track", engine),
        "album": pd.read_sql("SELECT * FROM album", engine),
        "artist": pd.read_sql("SELECT * FROM artist", engine),
        "genre": pd.read_sql("SELECT * FROM genre", engine),
        "media_type": pd.read_sql("SELECT * FROM media_type", engine),
    }

    print(f"  -> Nuove fatture trovate: {len(dati_grezzi['invoice'])}")
    return dati_grezzi