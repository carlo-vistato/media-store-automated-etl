
-- 1. DATA PROFILING SORGENTE
-- Esplorazione totali, valori mancanti


-- CUSTOMER
SELECT
    COUNT(*) AS totali,
    COUNT(*) - COUNT(company) AS mancanti_company,
    COUNT(*) - COUNT(state) AS mancanti_state,
    COUNT(*) - COUNT(postal_code) AS mancanti_postal_code
FROM customer;

-- INVOICE
SELECT
    COUNT(*) AS totali,
    COUNT(*) - COUNT(customer_id) AS mancanti_customer_id,
    COUNT(*) - COUNT(invoice_date) AS mancanti_invoice_date,
    COUNT(*) - COUNT(total) AS mancanti_total
FROM invoice;

-- INVOICE_LINE
SELECT
    COUNT(*) AS totali,
    COUNT(*) - COUNT(invoice_id) AS mancanti_invoice_id,
    COUNT(*) - COUNT(track_id) AS mancanti_track_id,
    COUNT(*) - COUNT(unit_price) AS mancanti_unit_price,
    COUNT(*) - COUNT(quantity) AS mancanti_quantity
FROM invoice_line;

-- TRACK
SELECT
    COUNT(*) AS totali,
    COUNT(*) - COUNT(name) AS mancanti_name,
    COUNT(*) - COUNT(album_id) AS mancanti_album_id,
    COUNT(*) - COUNT(media_type_id) AS mancanti_media_type_id,
    COUNT(*) - COUNT(genre_id) AS mancanti_genre_id,
    COUNT(*) - COUNT(composer) AS mancanti_composer,
    COUNT(*) - COUNT(milliseconds) AS mancanti_milliseconds
FROM track;

-- ALBUM, ARTIST, GENRE, MEDIA_TYPE
SELECT
    COUNT(*) AS totali,
    COUNT(*) - COUNT(title) AS mancanti_title,
    COUNT(*) - COUNT(artist_id) AS mancanti_artist_id
FROM album;

SELECT
    COUNT(*) AS totali,
    COUNT(*) - COUNT(name) AS mancanti_name
FROM artist;

SELECT
    COUNT(*) AS totali,
    COUNT(*) - COUNT(name) AS mancanti_name
FROM genre;

SELECT
    COUNT(*) AS totali,
    COUNT(*) - COUNT(name) AS mancanti_name
FROM media_type;