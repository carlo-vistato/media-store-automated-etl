import os  # Serve per leggere le variabili d'ambiente del sistema
from dotenv import load_dotenv  # Serve per caricare i dati dal file .env
from sqlalchemy import create_engine  # Serve per creare il motore di connessione al database

# Legge il file .env e carica le credenziali in memoria
load_dotenv()

# Recupera ogni singolo parametro salvato nel file .env
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT")
DB_NAME = os.getenv("DB_NAME")
DB_SSLMODE = os.getenv("DB_SSLMODE", "prefer")  # 'prefer' in locale, 'require' su Neon/GitHub

# Unisce tutti i parametri in un'unica stringa di connessione per PostgreSQL
DATABASE_URL = f"postgresql+psycopg2://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}?sslmode={DB_SSLMODE}"

# Crea l'oggetto 'engine' che verrà importato da extract.py e load.py per parlare con il DB
engine = create_engine(DATABASE_URL)