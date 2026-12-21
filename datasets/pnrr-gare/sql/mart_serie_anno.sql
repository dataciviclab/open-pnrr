-- Mart: gare PNRR per anno di pubblicazione del CIG (serie)
--
-- Grano: anno. Solo righe con `data_pubblicazione_cig` valorizzata: 12.641
-- righe del clean corrente non hanno la data e restano nel totale di
-- `mart_sintesi`, ma non in una serie temporale. Anni pre-2018 sono molto radi (pochi record
-- sparsi); la pagina DE filtra dal 2018, il mart mantiene il perimetro clean.
SELECT
    EXTRACT(YEAR FROM data_pubblicazione_cig)::INTEGER AS anno,
    COUNT(*) AS n_gare,
    COUNT(DISTINCT cig) AS n_cig,
    COUNT(DISTINCT cup) AS n_cup,
    ROUND(COALESCE(SUM(importo_complessivo_gara), 0)) AS tot_importo_complessivo,
    ROUND(COALESCE(SUM(importo_aggiudicazione), 0)) AS tot_importo_aggiudicazione,
    ROUND(
        COALESCE(SUM(importo_aggiudicazione), 0)
        / NULLIF(SUM(importo_complessivo_gara), 0) * 100,
        2
    ) AS pct_aggiudicazione
FROM clean_input
WHERE data_pubblicazione_cig IS NOT NULL
GROUP BY 1
ORDER BY 1
