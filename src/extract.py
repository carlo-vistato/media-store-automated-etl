import os
from dotenv import load_dotenv
from sqlalchemy import create_engine
import pandas as pd

# 1. Carica le variabili dall'ambiente / file .env
load_dotenv()

# 2. Crea l'engine
engine = create_engine(
    f"postgresql+psycopg2://{os.getenv('DB_USER')}:{os.getenv('DB_PASSWORD')}@"
    f"{os.getenv('DB_HOST')}:{os.getenv('DB_PORT')}/{os.getenv('DB_NAME')}"
)

def extract_tables():
    """Estrae le tabelle grezze dal database OLTP e le restituisce in un dizionario."""
    print("--- [1/3] Estrazione dati sorgente in corso... ---")
    
    raw_data = {
        "customer": pd.read_sql("SELECT * FROM customer", engine),
        "invoice": pd.read_sql("SELECT * FROM invoice", engine),
        "invoice_line": pd.read_sql("SELECT * FROM invoice_line", engine),
        "track": pd.read_sql("SELECT * FROM track", engine),
        "album": pd.read_sql("SELECT * FROM album", engine),
        "artist": pd.read_sql("SELECT * FROM artist", engine),
        "genre": pd.read_sql("SELECT * FROM genre", engine),
        "media_type": pd.read_sql("SELECT * FROM media_type", engine)
    }
    return raw_data