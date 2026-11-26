-- 3. BUSINESS ANALYSIS SUL DATA WAREHOUSE --

-- 01. Fatturato anno per anno per Genere Musicale
SELECT
    COALESCE(t.genre_name, 'Sconosciuto') AS genere_musicale,
    d.year AS anno,
    SUM(f.quantity) AS unita_vendute,
    SUM(f.total_amount) AS fatturato_totale
FROM dwh.fact_invoice_line f
JOIN dwh.dim_track t ON f.track_key = t.track_key
JOIN dwh.dim_date d ON f.date_key = d.date_key
GROUP BY COALESCE(t.genre_name, 'Sconosciuto'), d.year
ORDER BY genere_musicale, anno;

-- 02. Vendite per Paese e Quota Percentuale sul Fatturato Totale
SELECT
    c.country AS paese,
    COUNT(DISTINCT c.customer_key) AS clienti_attivi,
    COUNT(DISTINCT f.invoice_id) AS ordini_totali,
    SUM(f.total_amount) AS fatturato_totale,
    SUM(f.total_amount) * 100.0 / (SELECT SUM(total_amount) FROM dwh.fact_invoice_line)AS quota_fatturato_pct
FROM dwh.fact_invoice_line f
JOIN dwh.dim_customer c ON f.customer_key = c.customer_key
GROUP BY c.country
ORDER BY fatturato_totale DESC;

--03. Top 10 Clienti per Fatturato
SELECT
    c.customer_name AS cliente,
    c.customer_type AS tipologia_cliente,
    c.country AS paese,
    COUNT(DISTINCT f.invoice_id) AS ordini_totali,
    SUM(f.quantity) AS unita_acquistate,
    ROUND(SUM(f.total_amount)::numeric, 2) AS spesa_totale
FROM dwh.fact_invoice_line f
JOIN dwh.dim_customer c ON f.customer_key = c.customer_key
GROUP BY c.customer_key, c.customer_name, c.customer_type, c.country
ORDER BY spesa_totale DESC
LIMIT 10;