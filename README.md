# Media Store: Automated ETL

![ETL automatizzato del Media Store](https://github.com/carlo-vistato/media-store-automated-etl/actions/workflows/etl_schedule.yml/badge.svg)

Il progetto sviluppato consiste in una pipeline ETL in **Python**, **SQL** e **PostgreSQL (Neon Cloud)** allo scopo di trasformare un database transazionale normalizzato (dataset Chinook, store digitale multimediale) in un **Data Warehouse dimensionale (`dwh`)** incrementale e pronto per il reporting su **Power BI**.

* **Watermark Pattern:** interroga il massimo `invoice_id` già caricato nella `fact_invoice_line` ed estrae dalla sorgente solo i nuovi record.
- **Deduplicazione:** gestisce i conflitti tramite vincoli univoci
- **Zero Data Loss (`assert`):** verifica prima del commit la quadratura tra righe estratte e caricate e tra fatturato sorgente e destinazione.
- **Automazione & Resilienza:** esecuzione schedulata continua o cloud tramite **GitHub Actions** (`.github/`).

## Modellazione (`dwh`)

- **`fact_invoice_line`:** fact table collegata alle dimensioni.
- **`dim_customer`:** anagrafica clienti, area geografica e segmentazione business (`Privato` vs `Azienda`).
- **`dim_track`:** catalogo denormalizzato con brano, album, artista e genere musicale.
- **`dim_date`:** dimensione temporale per analisi anno per anno e confronto tra periodi.

![Star Schema DWH](images/dwh-schema.png)

## Architettura SQL
Tre script SQL strutturati secondo le fasi reali di un Data Warehouse:

1. **`sql_01_data_profiling.sql`**
   esegue controlli diagnostici sulle tabelle sorgente OLTP prima della trasformazione per verificare cardinalità, eventuali record orfani, duplicati e distribuzione dei valori `NULL`.
2. **`sql_02_dwh_ddl_constraints.sql`**
   formalizza la struttura relazionale dello schema `dwh` applicando `PRIMARY KEY` sulle dimensioni e sulla fact table e `FOREIGN KEY` per garantire l'integrità referenziale dello Star Schema.
3. **`sql_03_business_kpi_analysis.sql`**
   interroga il DWH per estrarre metriche decisionali (fatturato per Paese e genere musicale, confronto B2B vs B2C, top artisti e trend temporali).

## Power BI Analytics
Lo schema `dwh` alimenta una dashboard interattiva in **Power BI** costruita sulle relazioni dello Star Schema.

### Vista Generale (KPI)
Monitoraggio complessivo di fatturato totale, trend annuale e ripartizione per segmento cliente, Paese e genere musicale.

![Power BI Dashboard Overview](images/powerbi_dashboard_overview.png)

### Analisi Segmento Corporate (Filtering)
Filtrando dinamicamente il segmento **`Azienda`**, tutti i grafici si aggiornano.

![Power BI Corporate Filter](images/powerbi_dashboard_corporate_filter.png)

### Struttura repository ###
```text
media-store-automated-etl/
├── .github/                          # Workflow per esecuzione automatica su GitHub Actions
├── images/
│   ├── dwh-schema.png
│   ├── powerbi_dashboard_overview.png
│   └── powerbi_dashboard_corporate_filter.png
├── src/
│   ├── db.py                         # Connessione PostgreSQL
│   ├── extract.py                    # Estrazione incrementale
│   ├── transform.py                  # Pulizia, Star Schema e riconciliazione
│   ├── load.py                       # Caricamento idempotente
│   ├── main.py                       # Orchestratore principale della pipeline
│   └── scheduler.py                  # Schedulatore esecuzione periodica
├── sql_01_data_profiling.sql         # Controlli preliminari di qualità dati
├── sql_02_dwh_ddl_constraints.sql    # Vincoli PK, FK
├── sql_03_business_kpi_analysis.sql  # Query di business
└── requirements.txt                  # Dipendenze Python
```

## Avvio Rapido
1. Clonare il repository e installare le dipendenze:
   ```bash
   cd media-store-automated-etl
   pip install -r requirements.txt
   ```
2. Creare un file `.env` nella root del progetto con i parametri di connessione PostgreSQL (`DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_SSLMODE`).
3. Eseguire la pipeline:
   ```bash
   python -m src.main
   ```