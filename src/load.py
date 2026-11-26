from pathlib import Path
from sqlalchemy import text
from sqlalchemy.dialects.postgresql import insert
from src.extract import engine


def inserisci_nuovi(tabella, conn, colonne, righe):
    """Inserisce solo i record nuovi ignorando le Primary Key già presenti."""
    dati = [dict(zip(colonne, r)) for r in righe]
    conn.execute(insert(tabella.table).values(dati).on_conflict_do_nothing())


def carica_nel_dwh(star_schema: dict, percorso_sql_vincoli: str):
    """Carica lo Star Schema nel dwh."""
    print(" [3/3] Caricamento Data Warehouse su PostgreSQL in corso...")

    if not star_schema:
        print(" Nessun nuovo dato da caricare.")
        return

    with engine.begin() as conn:
        dwh_esiste = conn.execute(text("SELECT to_regclass('dwh.fact_invoice_line')")).scalar()

        # 1. Se è il primo avvio, crea prima schema, tabelle e vincoli (PK/FK)
        if not dwh_esiste:
            sql_script = Path(percorso_sql_vincoli).read_text(encoding="utf-8")
            conn.execute(text(sql_script))
            print("  -> Schema 'dwh', tabelle e vincoli (PK/FK) creati.")

        # 2. Carica tutte le tabelle rispettando l'ordine (prima dimensioni, poi fact)
        for table_name, df in star_schema.items():
            df.to_sql(
                name=table_name,
                con=conn,
                schema="dwh",
                if_exists="append",
                index=False,
                method=inserisci_nuovi,
            )
            print(f"  -> Caricata 'dwh.{table_name}' ({len(df)} righe)")