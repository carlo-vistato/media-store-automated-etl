import pandas as pd
import numpy as np

def transform_to_star_schema(raw_data):
    """Trasforma le tabelle normalizzate dell'OLTP Chinook nello Star Schema analitico."""
    print("--- [2/3] Modellazione dimensionale e trasformazione in corso... ---")

    # A. DIM_CUSTOMER
    df_customer = raw_data["customer"].copy()
    clean_company = df_customer["company"].str.strip().replace("", np.nan)
    
    df_customer["customer_name"] = df_customer["first_name"] + " " + df_customer["last_name"]
    df_customer["customer_type"] = np.where(clean_company.notna(), "Azienda", "Privato")
    df_customer["state"] = df_customer["state"].fillna("N/D")
    df_customer["customer_key"] = range(1, len(df_customer) + 1)
    
    dim_customer = df_customer[[
        "customer_key", "customer_id", "customer_name", "first_name", "last_name",
        "company", "customer_type", "city", "state", "country", "postal_code", "email"
    ]]

    # B. DIM_TRACK (Denormalizzazione del catalogo musicale) // con how left => zero data loss
    dim_track = (
        raw_data["track"].rename(columns={"name": "track_name"})
        .merge(raw_data["album"][["album_id", "artist_id", "title"]].rename(columns={"title": "album_title"}), on="album_id", how="left")
        .merge(raw_data["artist"][["artist_id", "name"]].rename(columns={"name": "artist_name"}), on="artist_id", how="left")
        .merge(raw_data["genre"][["genre_id", "name"]].rename(columns={"name": "genre_name"}), on="genre_id", how="left")
        .merge(raw_data["media_type"][["media_type_id", "name"]].rename(columns={"name": "media_type_name"}), on="media_type_id", how="left")
    )
    dim_track["duration_minutes"] = (dim_track["milliseconds"] / 60000.0).round(2)
    dim_track["composer"] = dim_track["composer"].fillna("Sconosciuto")
    dim_track["track_key"] = range(1, len(dim_track) + 1)
    
    dim_track = dim_track[[
        "track_key", "track_id", "track_name", "composer", "duration_minutes",
        "album_title", "artist_name", "genre_name", "media_type_name"
    ]]

    # C. DIM_DATE (Generazione calendario continuo)
    date_range = pd.date_range(start="2005-01-01", end="2030-12-31", freq="D")
    dim_date = pd.DataFrame({"full_date": date_range})
    dim_date["date_key"] = dim_date["full_date"].dt.strftime("%Y%m%d").astype(int)
    dim_date["year"] = dim_date["full_date"].dt.year
    dim_date["quarter"] = dim_date["full_date"].dt.quarter
    dim_date["quarter_name"] = "Q" + dim_date["quarter"].astype(str)
    dim_date["month"] = dim_date["full_date"].dt.month
    dim_date["month_name"] = dim_date["full_date"].dt.month_name()
    dim_date["is_weekend"] = dim_date["full_date"].dt.dayofweek.isin([5, 6])

    # D. FACT_INVOICE_LINE (Fatture e righe fuse al centro dello schema)
    fact = raw_data["invoice_line"].merge(raw_data["invoice"][["invoice_id", "customer_id", "invoice_date"]], on="invoice_id", how="inner")
    fact["date_key"] = pd.to_datetime(fact["invoice_date"]).dt.strftime("%Y%m%d").astype(int)
    fact = fact.merge(dim_customer[["customer_id", "customer_key"]], on="customer_id", how="inner")
    fact = fact.merge(dim_track[["track_id", "track_key"]], on="track_id", how="inner")
    fact["total_amount"] = (fact["unit_price"] * fact["quantity"]).round(2)
    
    fact_invoice_line = fact[[
        "invoice_line_id", "invoice_id", "date_key", "customer_key",
        "track_key", "unit_price", "quantity", "total_amount"
    ]]

    # Controlli di riconciliazione (Zero Data Loss)
    assert len(raw_data["invoice_line"]) == len(fact_invoice_line), "Errore: record persi durante i merge della Fact!"
    incasso_originale = (raw_data["invoice_line"]["unit_price"] * raw_data["invoice_line"]["quantity"]).sum().round(2)
    target_rev = fact_invoice_line["total_amount"].sum().round(2)
    assert incasso_originale == target_rev, f"Discrepanza riconciliazione fatturato: {incasso_originale} vs {target_rev}"

    return {
        "dim_date": dim_date,
        "dim_customer": dim_customer,
        "dim_track": dim_track,
        "fact_invoice_line": fact_invoice_line
    }