-- Mart: sintesi nazionale gare PNRR (riga singola, per KPI)
--
-- Include tutte le righe clean, anche quelle senza data di pubblicazione CIG.
-- Tabella a riga singola: la PK tecnica è `n_gare` (come negli altri mart
-- `mart_sintesi` del repo).
SELECT
    COUNT(*) AS n_gare,
    COUNT(DISTINCT cig) AS n_cig,
    COUNT(DISTINCT cup) AS n_cup,
    ROUND(COALESCE(SUM(importo_complessivo_gara), 0)) AS tot_importo_complessivo,
    ROUND(COALESCE(SUM(importo_aggiudicazione), 0)) AS tot_importo_aggiudicazione,
    ROUND(
        COALESCE(SUM(importo_aggiudicazione), 0)
        / NULLIF(SUM(importo_complessivo_gara), 0) * 100,
        2
    ) AS pct_aggiudicazione,
    MIN(data_pubblicazione_cig) AS min_data_pubblicazione,
    MAX(data_pubblicazione_cig) AS max_data_pubblicazione
FROM clean_input
