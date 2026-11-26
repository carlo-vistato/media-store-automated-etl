import pandas as pd
import numpy as np


def trasforma_in_star_schema(dati_grezzi):
    """Trasforma le tabelle OLTP nello Star Schema analitico."""
    print(" [2/3] Modellazione e trasformazione in corso.. ")

    # Uscita se non ci sono nuovi dati
    if dati_grezzi["invoice_line"].empty:
        print("Nessuna nuova vendita da trasformare")
        return {}

    # A. DIM_CUSTOMER
    df_clienti = dati_grezzi["customer"].copy()
    azienda_pulita = df_clienti["company"].str.strip().replace("", np.nan)

    df_clienti["customer_key"] = range(1, len(df_clienti) + 1)
    df_clienti["customer_name"] = df_clienti["first_name"] + " " + df_clienti["last_name"]
    df_clienti["customer_type"] = np.where(azienda_pulita.notna(), "Azienda", "Privato")
    df_clienti["state"] = df_clienti["state"].fillna("N/D")
    df_clienti["country"] = df_clienti["country"].fillna("N/D")

    dim_customer = df_clienti[[
        "customer_key", "customer_id", "customer_name", "first_name", "last_name",
        "company", "customer_type", "city", "state", "country", "postal_code", "email"
    ]]

    # B. DIM_TRACK (left join => zero data loss)
    dim_track = (
        dati_grezzi["track"].rename(columns={"name": "track_name"})
        .merge(dati_grezzi["album"][["album_id", "artist_id", "title"]].rename(columns={"title": "album_title"}), on="album_id", how="left")
        .merge(dati_grezzi["artist"][["artist_id", "name"]].rename(columns={"name": "artist_name"}), on="artist_id", how="left")
        .merge(dati_grezzi["genre"][["genre_id", "name"]].rename(columns={"name": "genre_name"}), on="genre_id", how="left")
        .merge(dati_grezzi["media_type"][["media_type_id", "name"]].rename(columns={"name": "media_type_name"}), on="media_type_id", how="left")
    )
    dim_track["duration_minutes"] = (dim_track["milliseconds"] / 60000.0).round(2)
    dim_track["composer"] = dim_track["composer"].fillna("Sconosciuto")
    dim_track["track_key"] = range(1, len(dim_track) + 1)

    dim_track = dim_track[[
        "track_key", "track_id", "track_name", "composer", "duration_minutes",
        "album_title", "artist_name", "genre_name", "media_type_name"
    ]]

    # C. DIM_DATE (Calendario continuo 2005-2030)
    intervallo_date = pd.date_range(start="2005-01-01", end="2030-12-31", freq="D")
    dim_date = pd.DataFrame({"full_date": intervallo_date})
    dim_date["date_key"] = dim_date["full_date"].dt.strftime("%Y%m%d").astype(int)
    dim_date["year"] = dim_date["full_date"].dt.year
    dim_date["quarter"] = dim_date["full_date"].dt.quarter
    dim_date["quarter_name"] = "Q" + dim_date["quarter"].astype(str)
    dim_date["month"] = dim_date["full_date"].dt.month
    dim_date["month_name"] = dim_date["full_date"].dt.month_name()
    dim_date["is_weekend"] = dim_date["full_date"].dt.dayofweek.isin([5, 6])

    # D. FACT_INVOICE_LINE (Tabella dei fatti al centro dello schema)
    fatti = dati_grezzi["invoice_line"].merge(
        dati_grezzi["invoice"][["invoice_id", "customer_id", "invoice_date"]],
        on="invoice_id",
        how="inner"
    )
    fatti["date_key"] = pd.to_datetime(fatti["invoice_date"]).dt.strftime("%Y%m%d").astype(int)
    fatti = fatti.merge(dim_customer[["customer_id", "customer_key"]], on="customer_id", how="inner")
    fatti = fatti.merge(dim_track[["track_id", "track_key"]], on="track_id", how="inner")
    fatti["total_amount"] = (fatti["unit_price"] * fatti["quantity"]).round(2)

    fact_invoice_line = fatti[[
        "invoice_line_id", "invoice_id", "date_key", "customer_key",
        "track_key", "unit_price", "quantity", "total_amount"
    ]]

    # Controlli riconciliazione
    assert len(dati_grezzi["invoice_line"]) == len(fact_invoice_line), "Errore: righe perse nella Fact!"
    incasso_originale = (dati_grezzi["invoice_line"]["unit_price"] * dati_grezzi["invoice_line"]["quantity"]).sum().round(2)
    incasso_dwh = fact_invoice_line["total_amount"].sum().round(2)
    assert incasso_originale == incasso_dwh, f"Errore riconciliazione: {incasso_originale} != {incasso_dwh}"

    return {
        "dim_date": dim_date,
        "dim_customer": dim_customer,
        "dim_track": dim_track,
        "fact_invoice_line": fact_invoice_line,
    }